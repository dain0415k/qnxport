"""Scan C/C++ sources with the rules in rules.py."""
import os
from dataclasses import dataclass, asdict

from .rules import RULES, SEVERITY_ORDER

SOURCE_EXT = {".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh"}
SKIP_DIRS = {".git", "build", "node_modules", "__pycache__"}


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    severity: str
    title: str
    advice: str
    code: str

    def to_dict(self):
        return asdict(self)


def _strip_comments(line, in_block):
    """Blank out /* */ and // comments so rules only see code. Returns (code, in_block)."""
    out, i = [], 0
    while i < len(line):
        if in_block:
            end = line.find("*/", i)
            if end == -1:
                return "".join(out), True
            i, in_block = end + 2, False
            continue
        if line.startswith("/*", i):
            in_block, i = True, i + 2
            continue
        if line.startswith("//", i):
            break
        out.append(line[i])
        i += 1
    return "".join(out), in_block


def scan_text(text, path="<text>"):
    findings, in_block = [], False
    for n, raw in enumerate(text.splitlines(), 1):
        code, in_block = _strip_comments(raw, in_block)
        if not code.strip():
            continue
        for rule in RULES:
            if rule.pattern.search(code):
                findings.append(Finding(path, n, rule.id, rule.severity, rule.title, rule.advice, raw.strip()))
    return findings


def iter_sources(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for f in sorted(files):
                if os.path.splitext(f)[1].lower() in SOURCE_EXT:
                    yield os.path.join(root, f)


def scan_paths(paths):
    findings = []
    for f in iter_sources(paths):
        with open(f, encoding="utf-8", errors="replace") as fh:
            findings.extend(scan_text(fh.read(), f))
    findings.sort(key=lambda x: (SEVERITY_ORDER[x.severity], x.path, x.line))
    return findings
