/* heartbeat (Linux version): prints a tick every second and echoes stdin lines.
 * Uses Linux-only APIs on purpose, so qnxport has something to find. */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <stdint.h>
#include <sys/epoll.h>
#include <sys/timerfd.h>
#include <sys/prctl.h>

static int cpu_count(void) {
    FILE *f = fopen("/proc/cpuinfo", "r");
    char line[256];
    int n = 0;
    if (!f) return -1;
    while (fgets(line, sizeof line, f))
        if (strncmp(line, "processor", 9) == 0) n++;
    fclose(f);
    return n;
}

int main(void) {
    prctl(PR_SET_NAME, "heartbeat");
    printf("heartbeat on %d CPU(s)\n", cpu_count());

    int tfd = timerfd_create(CLOCK_MONOTONIC, 0);
    struct itimerspec its = {{1, 0}, {1, 0}};
    timerfd_settime(tfd, 0, &its, NULL);

    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = EPOLLIN};
    ev.data.fd = tfd;  epoll_ctl(ep, EPOLL_CTL_ADD, tfd, &ev);
    ev.data.fd = 0;    epoll_ctl(ep, EPOLL_CTL_ADD, 0, &ev);

    for (unsigned tick = 1; tick <= 5;) {
        struct epoll_event out[2];
        int n = epoll_wait(ep, out, 2, -1);
        for (int i = 0; i < n; i++) {
            if (out[i].data.fd == tfd) {
                uint64_t exp;
                if (read(tfd, &exp, sizeof exp) != sizeof exp) continue;
                printf("tick %u\n", tick++);
            } else {
                char buf[128];
                ssize_t r = read(0, buf, sizeof buf - 1);
                if (r > 0) { buf[r] = 0; printf("echo: %s", buf); }
            }
        }
        fflush(stdout);
    }
    return 0;
}
