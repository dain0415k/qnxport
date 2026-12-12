import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from qnxport.scanner import scan_text, scan_paths  # noqa: E402


class ScannerTests(unittest.TestCase):
    def test_linux_example_has_errors(self):
        f = scan_paths([os.path.join(ROOT, "examples/linux")])
        ids = {x.rule for x in f}
        for rid in ("QP001", "QP002", "QP003", "QP005", "QP007"):
            self.assertIn(rid, ids)

    def test_qnx_port_is_clean(self):
        f = scan_paths([os.path.join(ROOT, "examples/qnx")])
        self.assertEqual([x for x in f if x.severity == "error"], [])

    def test_comments_ignored(self):
        self.assertEqual(scan_text("// epoll_wait(ep, e, 1, 0);\n/* #include <sys/epoll.h> */"), [])

    def test_block_comment_across_lines(self):
        self.assertEqual(scan_text("/*\n epoll_create1(0);\n*/\nint x;"), [])

    def test_line_numbers(self):
        f = scan_text("int a;\nsched_setaffinity(0, s, &m);\n")
        self.assertEqual((f[0].line, f[0].rule), (2, "QP006"))

    def test_cli_exit_codes(self):
        run = lambda *a: subprocess.run([sys.executable, "-m", "qnxport", *a], cwd=ROOT, capture_output=True).returncode
        self.assertEqual(run("scan", "examples/linux", "--no-color"), 1)
        self.assertEqual(run("scan", "examples/qnx", "--no-color"), 0)


if __name__ == "__main__":
    unittest.main()
