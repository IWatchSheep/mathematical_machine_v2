/* Test child for INFRA-02. Not a packaged executable.
   The command is the first argument. The body file is MMV2_BODY.
   A marker file is MMV2_MARKER. A grandchild pid file is MMV2_PIDFILE.
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#include <signal.h>
#endif

static void mark(void) {
    const char *path = getenv("MMV2_MARKER");
    FILE *handle;
    if (path == NULL || path[0] == '\0') {
        return;
    }
    handle = fopen(path, "wb");
    if (handle != NULL) {
        fputs("1", handle);
        fclose(handle);
    }
}

static int write_body(const char *output) {
    const char *path = getenv("MMV2_BODY");
    FILE *input;
    FILE *out;
    char buffer[8192];
    size_t count;
    if (output == NULL || path == NULL) {
        return 9;
    }
    input = fopen(path, "rb");
    if (input == NULL) {
        return 9;
    }
    out = fopen(output, "wb");
    if (out == NULL) {
        fclose(input);
        return 9;
    }
    while ((count = fread(buffer, 1, sizeof buffer, input)) > 0) {
        if (fwrite(buffer, 1, count, out) != count) {
            fclose(input);
            fclose(out);
            return 9;
        }
    }
    fclose(input);
    if (fclose(out) != 0) {
        return 9;
    }
    return 0;
}

static const char *flag_value(int argc, char **argv, const char *flag) {
    int index;
    for (index = 2; index < argc - 1; index += 1) {
        if (strcmp(argv[index], flag) == 0) {
            return argv[index + 1];
        }
    }
    return NULL;
}

static void flood(void) {
    char block[4096];
    size_t left = 1048576u + 65536u;
    memset(block, 'A', sizeof block);
    while (left > 0) {
        size_t count = left > sizeof block ? sizeof block : left;
        fwrite(block, 1, count, stdout);
        fwrite(block, 1, count, stderr);
        left -= count;
    }
    fflush(stdout);
    fflush(stderr);
}

int main(int argc, char **argv) {
    const char *command = argc > 1 ? argv[1] : "";
    const char *output = flag_value(argc, argv, "--output");
    const char *input = flag_value(argc, argv, "--input");
    mark();
    if (strcmp(command, "ok") == 0) {
        return write_body(output);
    }
    if (strcmp(command, "err") == 0) {
        return write_body(output) == 0 ? 2 : 9;
    }
    if (strcmp(command, "errmiss") == 0) {
        return 2;
    }
    if (strcmp(command, "intern") == 0) {
        return 1;
    }
    if (strcmp(command, "internfile") == 0) {
        return write_body(output) == 0 ? 1 : 9;
    }
    if (strcmp(command, "nine") == 0) {
        return 9;
    }
    if (strcmp(command, "missing") == 0) {
        return 0;
    }
    if (strcmp(command, "junk") == 0) {
        FILE *out = output == NULL ? NULL : fopen(output, "wb");
        if (out == NULL) {
            return 9;
        }
        fputs("not-json", out);
        fclose(out);
        return 0;
    }
    if (strcmp(command, "hang") == 0) {
#ifdef _WIN32
        Sleep(120000);
#else
        sleep(120);
#endif
        return 0;
    }
    if (strcmp(command, "flood") == 0) {
        flood();
        return write_body(output);
    }
    if (strcmp(command, "mutate") == 0) {
        FILE *handle = input == NULL ? NULL : fopen(input, "wb");
        if (handle == NULL) {
            return 9;
        }
        fputs("x", handle);
        fclose(handle);
        return write_body(output);
    }
    if (strcmp(command, "remove") == 0) {
        if (input == NULL || remove(input) != 0) {
            return 9;
        }
        return write_body(output);
    }
    if (strcmp(command, "spawn") == 0) {
        const char *pidfile = getenv("MMV2_PIDFILE");
#ifdef _WIN32
        STARTUPINFOA startup;
        PROCESS_INFORMATION info;
        char line[1200];
        memset(&startup, 0, sizeof startup);
        startup.cb = sizeof startup;
        snprintf(line, sizeof line, "\"%s\" hang --input x --output y", argv[0]);
        if (!CreateProcessA(argv[0], line, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &info)) {
            return 9;
        }
        if (pidfile != NULL) {
            FILE *handle = fopen(pidfile, "wb");
            if (handle != NULL) {
                fprintf(handle, "%lu", (unsigned long) info.dwProcessId);
                fclose(handle);
            }
        }
        CloseHandle(info.hThread);
        CloseHandle(info.hProcess);
#else
        pid_t child = fork();
        if (child < 0) {
            return 9;
        }
        if (child == 0) {
            execl(argv[0], argv[0], "hang", "--input", "x", "--output", "y", (char *) NULL);
            _exit(127);
        }
        if (pidfile != NULL) {
            FILE *handle = fopen(pidfile, "wb");
            if (handle != NULL) {
                fprintf(handle, "%d", (int) child);
                fclose(handle);
            }
        }
#endif
        return write_body(output);
    }
    if (strcmp(command, "hardout") == 0) {
        const char *path = getenv("MMV2_BODY");
        if (path == NULL || output == NULL) {
            return 9;
        }
#ifdef _WIN32
        if (!CreateHardLinkA(output, path, NULL)) {
            return 9;
        }
#else
        if (link(path, output) != 0) {
            return 9;
        }
#endif
        return 0;
    }
    if (strcmp(command, "sig") == 0) {
#ifndef _WIN32
        raise(SIGTERM);
#endif
        return 0;
    }
    return 9;
}
