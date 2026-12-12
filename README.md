# qnxport

**Find the Linux-only code that stops your C/C++ project from building on QNX 8.0, then prove the port with `qcc`.**

Category: *Developer Tooling & Host Tools* (QNX Global Hackathon 2026).

Most embedded and robotics code starts life on Linux. Porting it to QNX usually fails one compile error at a time: `sys/epoll.h` not found, `timerfd_create` undeclared, `/proc/cpuinfo` empty at runtime. `qnxport` reads the whole source tree first, lists every Linux-only construct with the QNX 8.0 alternative, and then builds the result with the QNX toolchain for x86_64 and aarch64le.

## What it does

| Command | What happens |
|---|---|
| `python -m qnxport scan <paths>` | Scans `.c/.h/.cpp/...` files, skipping comments. Prints each finding with a fix. Exit code 1 if errors remain (use it in CI). `--format md` writes a port report, `--format json` for tooling. |
| `python -m qnxport doctor` | Checks that the QNX SDP 8.0 environment is loaded (`QNX_HOST`, `QNX_TARGET`, `qcc`). |
| `python -m qnxport build <file.c>` | Compiles with `qcc -Vgcc_ntox86_64` and `qcc -Vgcc_ntoaarch64le` and shows each result. |

Rules (see `qnxport/rules.py`): epoll, timerfd, eventfd/signalfd, prctl, Linux CPU affinity, Linux `/proc` text files, raw `syscall(SYS_…)`, `<linux/…>` headers, Linux-only clock ids, `__linux__` branches without a `__QNX__` branch, and notes for `-lsocket`.

## Where QNX is used

- `qnxport/build.py`: drives the QNX SDP 8.0 `qcc` cross compiler for QNX 8.0 targets.
- `examples/qnx/heartbeat.c`: the ported program; uses the QNX system page (`_syspage_ptr->num_cpu`, `<sys/syspage.h>`) and builds for QNX 8.0 x86_64 and aarch64le.
- `examples/linux/heartbeat.c`: the original Linux program (epoll + timerfd + prctl + `/proc/cpuinfo`) that `scan` flags.

## Requirements

- Python 3.8+ (no third-party packages).
- For `build`: **QNX SDP 8.0** (free non-commercial license via QNX Everywhere), installed with QNX Software Center, on a Windows, Linux or macOS host supported by SDP 8.0.
- Targets: QNX 8.0 `x86_64` and `aarch64le`. Running the built binary is optional (QNX QEMU image or Raspberry Pi with the QNX 8.0 image).

## Quick start

```bash
git clone <this repo> && cd qnxport

# 1. find what blocks the port
python -m qnxport scan examples/linux
python -m qnxport scan examples/linux --format md > PORT_REPORT.md

# 2. check the ported code is clean
python -m qnxport scan examples/qnx

# 3. load the QNX SDP 8.0 environment, then build for QNX 8.0
source ~/qnx800/qnxsdp-env.sh        # Windows: C:\Users\<you>\qnx800\qnxsdp-env.bat
python -m qnxport doctor
python -m qnxport build examples/qnx/heartbeat.c --out build
```

Optional, on a QNX 8.0 target (QEMU or Raspberry Pi): copy `build/heartbeat-x86_64` (QEMU) or `build/heartbeat-aarch64le` (Pi) and run it. It prints the CPU count from the system page, five ticks, and echoes what you type.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Limits

Pattern-based, not a full C parser: macros that hide a Linux call are missed, and the rules list is a starting set. Pull requests with new rules are welcome.

## License

MIT, see `LICENSE`.
