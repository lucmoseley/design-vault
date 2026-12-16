import contextlib
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

progress = siblings.load(SCRIPTS, "progress.py")


class Tick(unittest.TestCase):
    def test_each_tick_prints_one_stderr_line_of_units_and_seconds_834(self):
        times = iter([100.0, 104.4, 141.6])
        tick = progress.Progress("style", clock=lambda: next(times)).tick
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            tick(block=(1, 9), width=(1, 65))
            tick(block=(3, 9), width=(14, 65))
        self.assertEqual(
            err.getvalue(),
            "style: block 1/9, width 1/65, 4 s\nstyle: block 3/9, width 14/65, 42 s\n",
        )
        self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
