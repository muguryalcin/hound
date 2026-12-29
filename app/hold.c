// What Blood can't do itself: fork, the terminal of a new session, and signals that wake a poll.
#define _GNU_SOURCE
#define _DARWIN_C_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>
#ifdef __APPLE__
#define FILE_CLOCK CLOCK_REALTIME
#include <libproc.h>
#include <sys/resource.h>
#include <util.h>
#else
// It ticks only every few milliseconds.
#define FILE_CLOCK CLOCK_REALTIME_COARSE
#include <pty.h>
#endif

static int heard[2];

// A pipe that stays ours, and whose reader never waits.
static int tube(int *ends) {
    if (pipe(ends)) return -1;
    fcntl(ends[0], F_SETFD, FD_CLOEXEC);
    fcntl(ends[1], F_SETFD, FD_CLOEXEC);
    return fcntl(ends[0], F_SETFL, O_NONBLOCK);
}

// Whether files that we and our children read keep the time of their last access. Linux has no such thing,
// then this isn't 0.
int hold_quiet(int on) {
#ifdef __APPLE__
    return setiopolicy_np(IOPOL_TYPE_VFS_ATIME_UPDATES, IOPOL_SCOPE_PROCESS, on ? IOPOL_ATIME_UPDATES_OFF : IOPOL_ATIME_UPDATES_DEFAULT);
#else
    (void)on;
    return -1;
#endif
}

// The same for the files that this thread reads, also while the process isn't quiet.
void hold_quiet_here(void) {
#ifdef __APPLE__
    setiopolicy_np(IOPOL_TYPE_VFS_ATIME_UPDATES, IOPOL_SCOPE_THREAD, IOPOL_ATIME_UPDATES_OFF);
#endif
}

// Takes back what is behind this length. Under a file size limit macOS looks at the old position, even
// when it appends, and refuses all that follows.
void hold_cut(int file, uint64_t length) {
    (void)!ftruncate(file, (off_t)length);
    lseek(file, (off_t)length, SEEK_SET);
}

static void hear(int number) {
    int before = errno;
    unsigned char byte = (unsigned char)number;
    (void)!write(heard[1], &byte, 1);
    errno = before;
}

// Where the numbers of these signals can be read from now on. A write they interrupt returns.
int hold_hear(const uint8_t *numbers, size_t count) {
    if (tube(heard)) return -1;
    struct sigaction action = {.sa_handler = hear};
    for (size_t i = 0; i < count; i++) sigaction(numbers[i], &action, NULL);
    return heard[0];
}

// Words with a zero byte at the end of each become a list. NULL if there are none.
static char **list(char *words, size_t size) {
    size_t count = 0;
    for (size_t i = 0; i < size; i++) count += !words[i];
    char **all = count ? calloc(count + 1, sizeof *all) : NULL;
    for (size_t i = 0; all && i < count; words += strlen(words) + 1) all[i++] = words;
    return all;
}

// Becomes this command.
void hold_run(char *words, size_t size) {
    signal(SIGHUP, SIG_DFL);
    signal(SIGPIPE, SIG_DFL);
    signal(SIGTTOU, SIG_DFL);
    char **argv = list(words, size);
    if (!argv) _exit(127);
    execvp(argv[0], argv);
    int code = errno == ENOENT ? 127 : 126;
    dprintf(2, "hound: %s: %s\n", argv[0], strerror(errno));
    _exit(code);
}

// Starts a program that nobody finds among the caller's children. Claude Code also stops
// children that only left the session, so there is a second fork.
int hold_leave(char *words, size_t size, int bell) {
    pid_t first = fork();
    if (first == 0) {
        setsid();
        if (fork()) _exit(0);
        setsid();
        fcntl(bell, F_SETFD, 0);
        hold_run(words, size);
    }
    while (first > 0 && waitpid(first, NULL, 0) < 0 && errno == EINTR) {}
    return first;
}

// Takes the folder and the variables of a caller that isn't our parent.
int hold_sit(char *dir, size_t length, char *vars, size_t size) {
    extern char **environ;
    static char *none[1];
    char *kept = malloc(size + 1);
    (void)length;
    if (!kept) return -1;
    environ = list(memcpy(kept, vars, size), size);
    if (!environ) environ = none;
    // Two channels, or output and error output would be taken for the same one.
    int nothing = open("/dev/null", O_RDWR);
    dup2(nothing, 0);
    dup2(nothing, 1);
    close(nothing);
    // The server reads without a trace. This program must not.
    hold_quiet(0);
    // The shell that started the server took these away.
    signal(SIGINT, SIG_DFL);
    signal(SIGQUIT, SIG_DFL);
    return chdir(dir);
}

// Starts the program on the caller's channels, which are our own 0, 1 and 2, and lets go of them.
// from: where its output, its error output and its terminal can be read, and our hold on the terminal.
int hold_start(char *words, size_t size, int32_t *from) {
    int in = 0, out[2] = {-1, -1}, err[2] = {-1, -1}, tty = isatty(1) ? 1 : isatty(2) ? 2 : 0;
    struct stat a, b;
    int same = !fstat(1, &a) && !fstat(2, &b) && a.st_dev == b.st_dev && a.st_ino == b.st_ino;
    for (int i = 0; i < 4; i++) from[i] = -1;
    signal(SIGHUP, SIG_IGN);
    signal(SIGPIPE, SIG_IGN);
    signal(SIGTTOU, SIG_IGN);
    if (tty) {
        struct termios mode;
        struct winsize window = {0};
        tcgetattr(tty, &mode);
        ioctl(tty, TIOCGWINSZ, &window);
        if (openpty(&from[2], &from[3], NULL, &mode, &window)) return -1;
        for (int i = 2; i < 4; i++) fcntl(from[i], F_SETFD, FD_CLOEXEC);
        fcntl(from[2], F_SETFL, O_NONBLOCK);
        // We lead the session, not the program: when a leader ends, macOS cuts the terminal for
        // everybody in it, and drops output that nobody has read yet.
        ioctl(from[3], TIOCSCTTY, 0);
        if (isatty(0) && isatty(1)) in = from[3];
    }
    if (isatty(1)) out[1] = from[3];
    else if (tube(out)) return -1;
    if (isatty(2)) err[1] = from[3];
    else if (same) err[1] = out[1];
    else if (tube(err)) return -1;
    from[0] = out[0];
    from[1] = err[0];
    pid_t pid = fork();
    if (pid == 0) {
        setpgid(0, 0);
        if (tty) tcsetpgrp(from[3], getpid());
        dup2(in, 0);
        dup2(out[1], 1);
        dup2(err[1], 2);
        hold_run(words, size);
    }
    setpgid(pid, pid);
    if (out[0] >= 0) close(out[1]);
    if (err[0] >= 0) close(err[1]);
    int nothing = open("/dev/null", O_RDWR);
    for (int i = 0; i < 3; i++) dup2(nothing, i);
    close(nothing);
    return pid;
}

// -1 while it runs, then its code, or 256 and the signal. Nobody could wake a program that
// ctrl-z stopped, so it goes on at once.
int hold_ended(int pid) {
    int status;
    if (waitpid(pid, &status, WNOHANG | WUNTRACED) != pid) return -1;
    if (WIFSTOPPED(status)) {
        if (WSTOPSIG(status) == SIGTSTP) kill(-pid, SIGCONT);
        return -1;
    }
    return WIFSIGNALED(status) ? 256 + WTERMSIG(status) : WEXITSTATUS(status);
}

// Waits until a new file gets a later millisecond than now, or what somebody makes next could look like ours. Not for
// long, because somebody can set the clock back.
void hold_past_now(void) {
    struct timespec now, file, nap = {.tv_nsec = 200000};
    clock_gettime(CLOCK_REALTIME, &now);
    for (int i = 0; i < 100; i++, nanosleep(&nap, NULL)) {
        clock_gettime(FILE_CLOCK, &file);
        if (file.tv_sec * 1000LL + file.tv_nsec / 1000000 > now.tv_sec * 1000LL + now.tv_nsec / 1000000) return;
    }
}

// Whether we are the last one on our terminal. On macOS its end of file can stay away.
int hold_alone(int terminal) {
#ifdef __APPLE__
    struct stat at;
    int who[64];
    if (stat(ptsname(terminal), &at)) return 1;
    int count = proc_listpids(PROC_TTY_ONLY, (uint32_t)at.st_rdev, who, sizeof who) / (int)sizeof *who;
    for (int i = 0; i < count; i++)
        if (who[i] && who[i] != getpid()) return 0;
    return 1;
#else
    (void)terminal;
    return 0;
#endif
}
