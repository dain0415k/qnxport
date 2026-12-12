/* heartbeat (QNX 8.0 port): same behaviour as examples/linux/heartbeat.c,
 * written with POSIX calls plus the QNX system page. Build with:
 *   python -m qnxport build examples/qnx/heartbeat.c */
#define _GNU_SOURCE   /* pthread_setname_np on a Linux host; harmless on QNX */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <time.h>
#include <poll.h>
#include <pthread.h>
#ifdef __QNX__
#include <sys/syspage.h>
#endif

static int cpu_count(void) {
#ifdef __QNX__
    return _syspage_ptr->num_cpu;          /* QNX: read the system page */
#else
    return (int)sysconf(_SC_NPROCESSORS_ONLN);
#endif
}

static long long now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

int main(void) {
    pthread_setname_np(pthread_self(), "heartbeat");
    printf("heartbeat on %d CPU(s)\n", cpu_count());

    long long next = now_ms() + 1000;
    struct pollfd pfd = {.fd = 0, .events = POLLIN};

    for (unsigned tick = 1; tick <= 5;) {
        long long wait = next - now_ms();
        int n = poll(&pfd, 1, wait > 0 ? (int)wait : 0);
        if (n > 0 && (pfd.revents & POLLIN)) {
            char buf[128];
            ssize_t r = read(0, buf, sizeof buf - 1);
            if (r > 0) { buf[r] = 0; printf("echo: %s", buf); }
            else pfd.fd = -1;                   /* stdin closed: keep ticking */
        }
        if (now_ms() >= next) {
            printf("tick %u\n", tick++);
            next += 1000;
        }
        fflush(stdout);
    }
    return 0;
}
