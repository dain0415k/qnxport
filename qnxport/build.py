"""Optional check: compile a file with QNX's qcc for one or more QNX 8.0 targets.

Needs the QNX SDP 8.0 environment sourced (qnxsdp-env.sh / qnxsdp-env.bat),
which sets QNX_HOST and QNX_TARGET and puts qcc on PATH.
"""
import os
import shutil
import subprocess

TARGETS = {
    "x86_64": "gcc_ntox86_64",
    "aarch64le": "gcc_ntoaarch64le",
}


def sdp_info():
    return {
        "QNX_HOST": os.environ.get("QNX_HOST"),
        "QNX_TARGET": os.environ.get("QNX_TARGET"),
        "qcc": shutil.which("qcc"),
    }


def build(source, out_dir, targets=("x86_64", "aarch64le"), libs=("socket",)):
    info = sdp_info()
    if not info["qcc"]:
        raise RuntimeError("qcc not found. Source qnxsdp-env.sh (or run qnxsdp-env.bat) from your QNX SDP 8.0 install first.")
    os.makedirs(out_dir, exist_ok=True)
    results = []
    base = os.path.splitext(os.path.basename(source))[0]
    for t in targets:
        out = os.path.join(out_dir, f"{base}-{t}")
        cmd = [info["qcc"], f"-V{TARGETS[t]}", "-Wall", "-O2", "-o", out, source] + [f"-l{l}" for l in libs]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        results.append({
            "target": t,
            "command": " ".join(cmd),
            "ok": proc.returncode == 0,
            "output": out if proc.returncode == 0 else None,
            "bytes": os.path.getsize(out) if proc.returncode == 0 else 0,
            "log": (proc.stdout + proc.stderr).strip(),
        })
    return results
