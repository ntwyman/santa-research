import subprocess
import sys
import unittest
from pathlib import Path

from check import check, run, Violation
from exact import solve


class TestHarness(unittest.TestCase):
    def test_overestimate_cli(self):
        # An executable returning exactly OPT+1 must fail the real stdin path.
        script = Path(__file__).with_name("check.py")
        result = subprocess.run([sys.executable, str(script), "--stdin",
                                 str(script.with_name("inflated.sh")), "1", "4", "4"],
                                input=b"1 2\n", capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"5 > OPT 4", result.stderr)

    def test_comparison(self):
        sizes = (60, 60, 40, 40)
        oracle = solve(sizes)
        command = [sys.executable, "-c"]
        self.assertEqual(check(command + ["print(13)"], sizes, *oracle)[0], 13)
        with self.assertRaisesRegex(Violation, "14 > OPT 13"):
            check(command + ["print(14)"], sizes, *oracle)
        for code in ["print('13.0')", "print('13 0')", "print('1_3')", "pass",
                     "print(13); exit(1)"]:
            with self.assertRaises(Violation):
                check(command + [code], sizes, *oracle)
        for marker in ("", "PPx"):
            with self.assertRaisesRegex(Violation, "marker"):
                check(command + [f"import sys; print(13); sys.stderr.write({marker!r})"],
                      sizes, *oracle, forced=True)
        with self.assertRaises(Violation):
            run(command + ["import time; time.sleep(1)"], sizes, timeout=0.05)
