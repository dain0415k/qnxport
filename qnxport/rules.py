"""Portability rules: Linux-specific constructs and what to use on QNX 8.0 instead.

severity:
  error   - does not exist on QNX; the file will not build or will misbehave
  warning - Linux-specific behaviour; check before relying on it
  info    - portable, but worth a QNX-native look
"""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    severity: str
    pattern: "re.Pattern"
    title: str
    advice: str


def _r(id, severity, regex, title, advice):
    return Rule(id, severity, re.compile(regex), title, advice)


RULES = [
    _r("QP001", "error", r"#\s*include\s*<sys/epoll\.h>",
       "epoll is Linux-only",
       "Use poll()/select() for portable code, or ionotify() with pulses for a QNX-native event loop."),
    _r("QP002", "error", r"\bepoll_(create1?|ctl|wait|pwait)\s*\(",
       "epoll call",
       "Replace the epoll loop with poll() over the same descriptors (see examples/qnx/heartbeat.c)."),
    _r("QP003", "error", r"#\s*include\s*<sys/timerfd\.h>|\btimerfd_(create|settime|gettime)\s*\(",
       "timerfd is Linux-only",
       "Use a poll() timeout driven by clock_gettime(CLOCK_MONOTONIC), or timer_create() with a SIGEV_PULSE event on QNX."),
    _r("QP004", "error", r"#\s*include\s*<sys/(eventfd|signalfd)\.h>|\b(eventfd|signalfd)\s*\(",
       "eventfd/signalfd are Linux-only",
       "Use a pipe() for wake-ups, or QNX pulses (MsgSendPulse) on a channel."),
    _r("QP005", "error", r"#\s*include\s*<sys/prctl\.h>|\bprctl\s*\(",
       "prctl() is Linux-only",
       "To name a thread use pthread_setname_np(); for other options look for the QNX ThreadCtl()/procmgr equivalent."),
    _r("QP006", "error", r"\bsched_setaffinity\s*\(|\bpthread_setaffinity_np\s*\(",
       "Linux CPU-affinity API",
       "On QNX set a thread's runmask with ThreadCtl(_NTO_TCTL_RUNMASK, ...)."),
    _r("QP007", "error", r"\"/proc/(cpuinfo|meminfo|stat|loadavg|self/status|self/maps|self/stat)\"",
       "Linux /proc text file",
       "QNX's /proc has a different layout. Read the system page (<sys/syspage.h>, e.g. _syspage_ptr->num_cpu) or use sysconf()."),
    _r("QP008", "error", r"#\s*include\s*<sys/syscall\.h>|\bsyscall\s*\(\s*SYS_",
       "raw Linux syscall numbers",
       "Call the libc function instead; QNX is a microkernel and has no Linux syscall table."),
    _r("QP009", "error", r"#\s*include\s*<linux/",
       "Linux kernel header",
       "Remove it; find the POSIX or QNX header that declares what you need."),
    _r("QP010", "warning", r"\bCLOCK_(MONOTONIC_RAW|BOOTTIME|REALTIME_COARSE|MONOTONIC_COARSE)\b",
       "Linux-only clock id",
       "Use CLOCK_MONOTONIC or CLOCK_REALTIME."),
    _r("QP011", "warning", r"#\s*if(def)?\s*\(?\s*(defined\s*\(\s*)?__linux__",
       "__linux__ branch",
       "Make sure there is a matching #elif defined(__QNX__) branch, or the QNX build falls through to the wrong code."),
    _r("QP012", "info", r"#\s*include\s*<sys/socket\.h>",
       "sockets on QNX live in libsocket",
       "Link with -lsocket when building for QNX."),
    _r("QP013", "info", r"\bpthread_cond_timedwait\s*\(|\bsem_timedwait\s*\(",
       "real-time wait",
       "Fine on QNX. For hard deadlines, consider a QNX timeout via TimerTimeout() on the blocking call."),
]

SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}
