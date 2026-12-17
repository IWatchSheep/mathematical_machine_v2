"""Lexical paths, ordinary files, and filesystem identity.

Engineering decisions in design/REQUIREMENTS.md §6 and design/PSEUDOCODE.md §4.
A backslash is rejected. A short name is not resolved. Links are not followed.
"""

import os
import stat

STREAM_CAP = 1048576
CLEANUP_MS = 5000
MAX_PATH = 200
MAX_SEGMENTS = 40
MAX_SEGMENT = 80

_RESERVED = frozenset({
    "con", "prn", "aux", "nul",
    "com1", "com2", "com3", "com4", "com5", "com6", "com7", "com8", "com9",
    "lpt1", "lpt2", "lpt3", "lpt4", "lpt5", "lpt6", "lpt7", "lpt8", "lpt9",
})

UNKNOWN = object()
ORDINARY = "ordinary"
DIRECTORY = "directory"
ABSENT = "absent"


class PathError(Exception):
    """A path rule failed. The message is the finding kind."""

    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind


def _fold(text):
    chars = []
    for char in text:
        code = ord(char)
        if 65 <= code <= 90:
            chars.append(chr(code + 32))
        else:
            chars.append(char)
    return "".join(chars)


def _same_segment(left, right):
    if os.name == "nt":
        return _fold(left) == _fold(right)
    return left == right


def segment_ok(segment):
    """One path segment. The same rule for relative and absolute paths."""

    if type(segment) is not str or segment == "" or segment == "." or segment == "..":
        return False
    if len(segment) > MAX_SEGMENT:
        return False
    if segment.endswith(".") or segment.endswith(" "):
        return False
    if "\\" in segment or ":" in segment or "~" in segment:
        return False
    stem = segment.split(".", 1)[0]
    if _fold(stem) in _RESERVED:
        return False
    return True


def _limit(path, segments):
    if type(path) is not str or path == "" or len(path) > MAX_PATH:
        return False
    if len(segments) > MAX_SEGMENTS:
        return False
    return True


def lexical_relative(path):
    """Return the segments, or None when the relative path is refused."""

    if type(path) is not str or path == "":
        return None
    if "\\" in path or path.startswith("/") or path.startswith("~"):
        return None
    if len(path) >= 2 and path[1] == ":":
        return None
    if path.startswith("//"):
        return None
    segments = path.split("/")
    if not _limit(path, segments):
        return None
    for segment in segments:
        if not segment_ok(segment):
            return None
    return tuple(segments)


def lexical_absolute(path):
    """Return the caller's spelling when it is absolute, or None.

    The spelling is not rewritten. ``\\`` is a refusal, not a slash.
    """

    if type(path) is not str or path == "" or "\\" in path:
        return None
    if path.startswith("//") or path.startswith("/?" ) or path.startswith("/."):
        return None
    if os.name == "nt":
        if len(path) < 3 or not path[0].isascii() or not path[0].isalpha():
            return None
        if path[1] != ":" or path[2] != "/":
            return None
        rest = path[3:]
    else:
        if not path.startswith("/"):
            return None
        rest = path[1:]
    if rest == "":
        segments = ()
    else:
        segments = tuple(rest.split("/"))
    if not _limit(path, segments):
        return None
    for segment in segments:
        if not segment_ok(segment):
            return None
    return path


def parent_path(path):
    """Parent of a normalized absolute path. The drive root stays ``C:/``."""

    if type(path) is not str or "/" not in path:
        return None
    head, _, _tail = path.rpartition("/")
    if head == "":
        return "/"
    if len(head) == 2 and head[1] == ":":
        return head + "/"
    return head


def _segments(path):
    parsed = lexical_absolute(path)
    if parsed is None:
        return None
    if os.name == "nt":
        rest = parsed[3:]
    else:
        rest = parsed[1:]
    if rest == "":
        return ()
    return tuple(rest.split("/"))


def same_identity(left, right):
    """Lexical identity. Windows folds ASCII case. Linux does not."""

    left_segments = _segments(left)
    right_segments = _segments(right)
    if left_segments is None or right_segments is None:
        return False
    if os.name == "nt":
        if _fold(left[:2]) != _fold(right[:2]):
            return False
    if len(left_segments) != len(right_segments):
        return False
    for one, two in zip(left_segments, right_segments):
        if not _same_segment(one, two):
            return False
    return True


def inside_root(path, root):
    """Strict segment containment. A root does not contain itself."""

    path_segments = _segments(path)
    root_segments = _segments(root)
    if path_segments is None or root_segments is None:
        return False
    if len(root_segments) < 1:
        return False
    if len(path_segments) <= len(root_segments):
        return False
    if os.name == "nt" and _fold(path[:2]) != _fold(root[:2]):
        return False
    for one, two in zip(path_segments, root_segments):
        if not _same_segment(one, two):
            return False
    return True


def directory_allowed(directory, roots):
    """A manifest parent may be a root or may lie strictly inside one."""

    for root in roots:
        if same_identity(directory, root) or inside_root(directory, root):
            return True
    return False


def join_relative(directory, relative):
    """Append a relative path that has already passed the segment rules."""

    segments = lexical_relative(relative)
    if segments is None or lexical_absolute(directory) is None:
        return None
    return directory + "/" + "/".join(segments)


def _is_reparse(st):
    attrs = getattr(st, "st_file_attributes", 0) or 0
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return bool(attrs & flag)


def inspect_stat(st):
    """Classify an lstat result. Directory link counts are not hard links."""

    if _is_reparse(st) or stat.S_ISLNK(st.st_mode):
        return "link-entry"
    if stat.S_ISREG(st.st_mode):
        if st.st_nlink > 1:
            return "hard-link"
        return ORDINARY
    if stat.S_ISDIR(st.st_mode):
        return DIRECTORY
    if (
        stat.S_ISFIFO(st.st_mode)
        or stat.S_ISSOCK(st.st_mode)
        or stat.S_ISCHR(st.st_mode)
        or stat.S_ISBLK(st.st_mode)
    ):
        return "special-file"
    return "link-entry"


def inspect_path(path):
    try:
        st = os.lstat(path)
    except OSError:
        return "link-entry"
    return inspect_stat(st)


def walk_ancestors(path):
    """Root-down. A link or a non-directory ancestor is unsafe-path."""

    if lexical_absolute(path) is None:
        return "unsafe-path"
    current = parent_path(path)
    chain = []
    while current is not None:
        chain.append(current)
        if current == "/" or (len(current) == 3 and current[1] == ":"):
            break
        nxt = parent_path(current)
        if nxt is None or nxt == current:
            break
        current = nxt
    for ancestor in reversed(chain):
        if not os.path.lexists(ancestor):
            return "unsafe-path"
        if inspect_path(ancestor) != DIRECTORY:
            return "unsafe-path"
    return None


def open_ordinary(path):
    """The check before open, exec, and replace. This function does not open."""

    if lexical_absolute(path) is None:
        return "unsafe-path"
    ancestor = walk_ancestors(path)
    if ancestor is not None:
        return ancestor
    if not os.path.lexists(path):
        return ABSENT
    kind = inspect_path(path)
    if kind == DIRECTORY:
        return "unsafe-path"
    if kind != ORDINARY:
        return kind
    return ORDINARY


def file_identity(path):
    """None when absent, UNKNOWN for a link or a failed query, else a tuple."""

    if lexical_absolute(path) is None:
        return UNKNOWN
    if not os.path.lexists(path):
        return None
    if inspect_path(path) == "link-entry":
        return UNKNOWN
    return _query_identity(path)


def _query_identity(path):
    if os.name == "nt":
        return _windows_identity(path)
    try:
        st = os.lstat(path)
    except OSError:
        return UNKNOWN
    if stat.S_ISLNK(st.st_mode) or _is_reparse(st):
        return UNKNOWN
    return ("posix", st.st_dev, st.st_ino)


def _windows_identity(path):
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandle.argtypes = [
        wintypes.HANDLE, ctypes.c_void_p,
    ]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    handle = kernel32.CreateFileW(
        path, 0x80000000, 0x7, None, 3, 0x00200000 | 0x02000000, None,
    )
    invalid = wintypes.HANDLE(-1).value
    if not handle or handle == invalid:
        return UNKNOWN

    class _Info(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        ]

    info = _Info()
    try:
        ok = kernel32.GetFileInformationByHandle(
            handle, ctypes.byref(info),
        )
        if not ok:
            return UNKNOWN
        if info.dwFileAttributes & 0x400:
            return UNKNOWN
        return (
            "windows",
            int(info.dwVolumeSerialNumber),
            int(info.nFileIndexHigh),
            int(info.nFileIndexLow),
        )
    finally:
        kernel32.CloseHandle(handle)


def read_ordinary(path, limit):
    """Read after the ordinary-file check. A second check runs immediately before open."""

    kind = open_ordinary(path)
    if kind != ORDINARY:
        return kind, None
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    try:
        fd = os.open(path, flags)
    except OSError:
        return "filesystem", None
    try:
        chunks = []
        total = 0
        while total <= limit:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
            total += len(block)
        return ORDINARY, b"".join(chunks)
    except OSError:
        return "filesystem", None
    finally:
        os.close(fd)


def create_exclusive(path, data):
    """Create a new file without following a link. The bytes are what was written."""

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    try:
        fd = os.open(path, flags, 0o644)
    except FileExistsError:
        return "stale-output"
    except OSError:
        return "filesystem"
    try:
        view = memoryview(data)
        while view:
            wrote = os.write(fd, view)
            if wrote <= 0:
                return "filesystem"
            view = view[wrote:]
    except OSError:
        return "filesystem"
    finally:
        os.close(fd)
    return None
