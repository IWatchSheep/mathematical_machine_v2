"""One child process, without a shell.

Linux asks the standard library to put the child in a new process group
before exec, so no Python runs between fork and exec. Windows assigns a
suspended process to a kill-on-close job before the primary thread runs.
Streams are drained while the wait runs. A descendant that leaves the
group, or breaks away from the job, is outside this control.
"""

import os
import subprocess
import threading
import time

from machine_runner.paths import CLEANUP_MS, STREAM_CAP


class Outcome:
    """What the process layer observed. It is not a sealed result."""

    __slots__ = (
        "start_failed", "timed_out", "signaled", "exit_code",
        "cleanup_incomplete", "stdout_truncated", "stderr_truncated",
    )

    def __init__(self, start_failed, timed_out, signaled, exit_code,
                 cleanup_incomplete, stdout_truncated, stderr_truncated):
        self.start_failed = start_failed
        self.timed_out = timed_out
        self.signaled = signaled
        self.exit_code = exit_code
        self.cleanup_incomplete = cleanup_incomplete
        self.stdout_truncated = stdout_truncated
        self.stderr_truncated = stderr_truncated


def _failed():
    return Outcome(True, False, False, None, False, False, False)


class _Drain:
    __slots__ = ("truncated",)

    def __init__(self):
        self.truncated = False


def _drain(fd, sink):
    kept = 0
    try:
        while True:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            if kept >= STREAM_CAP:
                sink.truncated = True
                continue
            room = STREAM_CAP - kept
            if len(chunk) > room:
                sink.truncated = True
                kept = STREAM_CAP
            else:
                kept += len(chunk)
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def _join(threads, seconds):
    incomplete = False
    for thread in threads:
        thread.join(seconds)
        if thread.is_alive():
            incomplete = True
    return incomplete


def run_process(executable, argv, work_directory, timeout_ms):
    """Run argv with the parent environment. timeout_ms bounds the wait."""

    if os.name == "nt":
        return _run_windows(executable, argv, work_directory, timeout_ms)
    if os.name == "posix":
        return _run_posix(executable, argv, work_directory, timeout_ms)
    return _failed()


def _run_posix(executable, argv, work_directory, timeout_ms):
    """Launch through subprocess so setpgid happens before exec, in C.

    ``process_group=0`` is setpgid(0, 0). The parent's setpgid closes the
    same race the design names. An exec or setpgid failure is raised here
    and is start-failed, not an artifact exit code. Collectors start before
    the child is released onto the pipes.
    """

    import signal

    try:
        out_r, out_w = os.pipe()
        err_r, err_w = os.pipe()
    except OSError:
        return _failed()
    os.set_inheritable(out_r, False)
    os.set_inheritable(err_r, False)
    os.set_inheritable(out_w, True)
    os.set_inheritable(err_w, True)
    stdout_sink = _Drain()
    stderr_sink = _Drain()
    threads = (
        threading.Thread(target=_drain, args=(out_r, stdout_sink), daemon=True),
        threading.Thread(target=_drain, args=(err_r, stderr_sink), daemon=True),
    )
    for thread in threads:
        thread.start()
    try:
        proc = subprocess.Popen(
            argv,
            executable=executable,
            cwd=work_directory,
            stdin=subprocess.DEVNULL,
            stdout=out_w,
            stderr=err_w,
            process_group=0,
        )
    except OSError:
        os.close(out_w)
        os.close(err_w)
        _join(threads, CLEANUP_MS / 1000)
        return _failed()
    os.close(out_w)
    os.close(err_w)
    try:
        os.setpgid(proc.pid, proc.pid)
    except OSError:
        pass
    deadline = time.monotonic() + (timeout_ms / 1000)
    pid = proc.pid
    status = None
    while True:
        try:
            waited, sts = os.waitpid(pid, os.WNOHANG)
        except ChildProcessError:
            waited, sts = 0, 0
        if waited == pid:
            status = sts
            break
        if time.monotonic() >= deadline:
            break
        time.sleep(0.005)

    def remember(wait_status):
        if wait_status is None:
            if proc.returncode is None:
                proc.returncode = -signal.SIGKILL
            return
        if os.WIFEXITED(wait_status):
            proc.returncode = int(os.WEXITSTATUS(wait_status))
        elif os.WIFSIGNALED(wait_status):
            proc.returncode = -int(os.WTERMSIG(wait_status))

    def finish(start_failed, timed_out, signaled, exit_code):
        remember(status)
        incomplete = _posix_cleanup(pid) or _join(threads, CLEANUP_MS / 1000)
        return Outcome(
            start_failed, timed_out, signaled, exit_code, incomplete,
            stdout_sink.truncated, stderr_sink.truncated,
        )

    if status is None:
        try:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            _waited, status = os.waitpid(pid, 0)
        except ChildProcessError:
            status = None
        return finish(False, True, False, None)
    if os.WIFSIGNALED(status):
        return finish(False, False, True, None)
    if os.WIFEXITED(status):
        return finish(False, False, False, int(os.WEXITSTATUS(status)))
    return finish(False, False, True, None)


def _group_absent(pgid):
    """True when the group has no live member and no zombie.

    None means the operating system did not answer. A zombie still
    belongs to the group, so a signal of 0 still finds it.
    """

    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return True
    except OSError:
        return None
    return False


def _posix_cleanup(pid):
    """Signal the group and confirm that it is empty.

    waitpid can reap only this process's children. ChildProcessError
    means there is nothing here to reap. It does not mean a grandchild
    has terminated, and it does not mean a zombie has been reaped.
    """

    import signal

    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    end = time.monotonic() + (CLEANUP_MS / 1000)
    while True:
        try:
            os.waitpid(-pid, os.WNOHANG)
        except ChildProcessError:
            pass
        except OSError:
            return True
        absent = _group_absent(pid)
        if absent is True:
            return False
        if absent is None or time.monotonic() >= end:
            return True
        time.sleep(0.01)


def _run_windows(executable, argv, work_directory, timeout_ms):
    import ctypes
    import msvcrt
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.SetInformationJobObject.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
    ]
    kernel32.SetInformationJobObject.restype = wintypes.BOOL
    kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel32.AssignProcessToJobObject.restype = wintypes.BOOL
    kernel32.ResumeThread.argtypes = [wintypes.HANDLE]
    kernel32.ResumeThread.restype = wintypes.DWORD
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.TerminateProcess.restype = wintypes.BOOL
    kernel32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.TerminateJobObject.restype = wintypes.BOOL
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.GetExitCodeProcess.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD),
    ]
    kernel32.GetExitCodeProcess.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.QueryInformationJobObject.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
        ctypes.c_void_p,
    ]
    kernel32.QueryInformationJobObject.restype = wintypes.BOOL
    kernel32.SetHandleInformation.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD,
    ]
    kernel32.SetHandleInformation.restype = wintypes.BOOL

    class _Startup(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("lpReserved", wintypes.LPWSTR),
            ("lpDesktop", wintypes.LPWSTR),
            ("lpTitle", wintypes.LPWSTR),
            ("dwX", wintypes.DWORD),
            ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD),
            ("dwYSize", wintypes.DWORD),
            ("dwXCountChars", wintypes.DWORD),
            ("dwYCountChars", wintypes.DWORD),
            ("dwFillAttribute", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD),
            ("cbReserved2", wintypes.WORD),
            ("lpReserved2", ctypes.c_void_p),
            ("hStdInput", wintypes.HANDLE),
            ("hStdOutput", wintypes.HANDLE),
            ("hStdError", wintypes.HANDLE),
        ]

    class _Process(ctypes.Structure):
        _fields_ = [
            ("hProcess", wintypes.HANDLE),
            ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD),
            ("dwThreadId", wintypes.DWORD),
        ]

    class _Basic(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_longlong),
            ("PerJobUserTimeLimit", ctypes.c_longlong),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class _Io(ctypes.Structure):
        _fields_ = [
            ("ReadOperationCount", ctypes.c_ulonglong),
            ("WriteOperationCount", ctypes.c_ulonglong),
            ("OtherOperationCount", ctypes.c_ulonglong),
            ("ReadTransferCount", ctypes.c_ulonglong),
            ("WriteTransferCount", ctypes.c_ulonglong),
            ("OtherTransferCount", ctypes.c_ulonglong),
        ]

    class _Extended(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", _Basic),
            ("IoInfo", _Io),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    class _Accounting(ctypes.Structure):
        _fields_ = [
            ("TotalUserTime", ctypes.c_longlong),
            ("TotalKernelTime", ctypes.c_longlong),
            ("ThisPeriodTotalUserTime", ctypes.c_longlong),
            ("ThisPeriodTotalKernelTime", ctypes.c_longlong),
            ("TotalPageFaultCount", wintypes.DWORD),
            ("TotalProcesses", wintypes.DWORD),
            ("ActiveProcesses", wintypes.DWORD),
            ("TotalTerminatedProcesses", wintypes.DWORD),
        ]

    kernel32.CreateProcessW.argtypes = [
        wintypes.LPCWSTR, wintypes.LPWSTR, ctypes.c_void_p, ctypes.c_void_p,
        wintypes.BOOL, wintypes.DWORD, ctypes.c_void_p, wintypes.LPCWSTR,
        ctypes.POINTER(_Startup), ctypes.POINTER(_Process),
    ]
    kernel32.CreateProcessW.restype = wintypes.BOOL

    def inherit(fd, enabled):
        handle = msvcrt.get_osfhandle(fd)
        flag = 1 if enabled else 0
        if not kernel32.SetHandleInformation(handle, 1, flag):
            raise OSError("handle inheritance")
        return handle

    try:
        out_r, out_w = os.pipe()
        err_r, err_w = os.pipe()
        stdin_fd = os.open(os.devnull, os.O_RDONLY)
    except OSError:
        return _failed()
    job = None
    process = None
    thread = None
    try:
        inherit(out_r, False)
        inherit(err_r, False)
        out_wh = inherit(out_w, True)
        err_wh = inherit(err_w, True)
        in_h = inherit(stdin_fd, True)
        job = kernel32.CreateJobObjectW(None, None)
        if not job:
            return _failed()
        limits = _Extended()
        limits.BasicLimitInformation.LimitFlags = 0x2000
        if not kernel32.SetInformationJobObject(
            job, 9, ctypes.byref(limits), ctypes.sizeof(limits),
        ):
            return _failed()
        startup = _Startup()
        startup.cb = ctypes.sizeof(_Startup)
        startup.dwFlags = 0x100
        startup.hStdInput = in_h
        startup.hStdOutput = out_wh
        startup.hStdError = err_wh
        info = _Process()
        command = ctypes.create_unicode_buffer(subprocess.list2cmdline(argv))
        created = kernel32.CreateProcessW(
            executable, command, None, None, True, 0x4, None,
            work_directory, ctypes.byref(startup), ctypes.byref(info),
        )
        os.close(out_w)
        os.close(err_w)
        os.close(stdin_fd)
        out_w = err_w = stdin_fd = -1
        if not created:
            os.close(out_r)
            os.close(err_r)
            return _failed()
        process = info.hProcess
        thread = info.hThread
        if not kernel32.AssignProcessToJobObject(job, process):
            kernel32.TerminateProcess(process, 1)
            os.close(out_r)
            os.close(err_r)
            return _failed()
        stdout_sink = _Drain()
        stderr_sink = _Drain()
        threads = (
            threading.Thread(target=_drain, args=(out_r, stdout_sink), daemon=True),
            threading.Thread(target=_drain, args=(err_r, stderr_sink), daemon=True),
        )
        for item in threads:
            item.start()
        resumed = kernel32.ResumeThread(thread)
        if resumed == 0xFFFFFFFF:
            kernel32.TerminateJobObject(job, 1)
            incomplete = _join(threads, CLEANUP_MS / 1000)
            return Outcome(True, False, False, None, incomplete, False, False)

        def account_incomplete():
            end = time.monotonic() + (CLEANUP_MS / 1000)
            while True:
                info_block = _Accounting()
                ok = kernel32.QueryInformationJobObject(
                    job, 1, ctypes.byref(info_block),
                    ctypes.sizeof(info_block), None,
                )
                if not ok:
                    return True
                if int(info_block.ActiveProcesses) == 0:
                    return False
                if time.monotonic() >= end:
                    return True
                time.sleep(0.01)

        waited = kernel32.WaitForSingleObject(process, int(timeout_ms))
        if waited == 0x102:
            kernel32.TerminateJobObject(job, 1)
            incomplete = account_incomplete() or _join(threads, CLEANUP_MS / 1000)
            return Outcome(
                False, True, False, None, incomplete,
                stdout_sink.truncated, stderr_sink.truncated,
            )
        if waited != 0:
            kernel32.TerminateJobObject(job, 1)
            incomplete = account_incomplete() or _join(threads, CLEANUP_MS / 1000)
            return Outcome(True, False, False, None, incomplete, False, False)
        code = wintypes.DWORD()
        if not kernel32.GetExitCodeProcess(process, ctypes.byref(code)):
            kernel32.TerminateJobObject(job, 1)
            _join(threads, CLEANUP_MS / 1000)
            return _failed()
        kernel32.TerminateJobObject(job, 1)
        incomplete = account_incomplete() or _join(threads, CLEANUP_MS / 1000)
        return Outcome(
            False, False, False, int(code.value), incomplete,
            stdout_sink.truncated, stderr_sink.truncated,
        )
    except OSError:
        return _failed()
    finally:
        if job:
            kernel32.TerminateJobObject(job, 1)
            kernel32.CloseHandle(job)
        if thread:
            kernel32.CloseHandle(thread)
        if process:
            kernel32.CloseHandle(process)
        for fd in (out_w, err_w, stdin_fd):
            if fd is not None and fd >= 0:
                try:
                    os.close(fd)
                except OSError:
                    pass
