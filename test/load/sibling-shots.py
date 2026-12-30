"""Run by hand, never by the gate:
    python3 test/load/sibling-shots.py <access|frames-last|frames-hash|sheet|layout> [runs=30] [busy=16]

Runs the script's own main() in-process on a fixture from its suite, beside <busy> CPU busy loops at the
lowest priority, with check-overlay-shot.py's stall on every page.screenshot() call. Prints the exit counts
and each screenshot line's outcomes. A "failed:" outcome with "Unable to capture screenshot" means that line
is exposed, and needs page-shot.py's retake where it has none; none, over the stalled first shots the counts
show, means it is not. An exit 5 on a line with the retake means the retake was refused too.
"""

import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "..", "plugin", "skills", "design-round", "scripts")
FIXTURES = os.path.join(HERE, "..", "fixtures")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402


# #606
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shot = load("check_overlay_shot", os.path.join(HERE, "check-overlay-shot.py"))

TARGETS = {
    "access": ("check-access.py", [os.path.join(FIXTURES, "access", "ended.html")], 1),
    "frames-last": (
        "check-frames.py",
        [
            "last",
            os.path.join(FIXTURES, "frames", "twice.html"),
            "--at",
            "#logo",
            "--asset",
            os.path.join(FIXTURES, "frames", "mark.svg"),
        ],
        1,
    ),
    "frames-hash": (
        "check-frames.py",
        ["hash", os.path.join(FIXTURES, "frames", "draft", "index.html")],
        0,
    ),
    "sheet": ("contact-sheet.py", [os.path.join(FIXTURES, "sheet", "ramp.html")], 0),
    "layout": (
        "check-layout.py",
        [os.path.join(FIXTURES, "layout", "clean.html"), "--step", "400"],
        0,
    ),
}


def main(target, runs=shot.RUNS, busy=shot.BUSY):
    script, args, expected = TARGETS[target]
    module = siblings.load(SCRIPTS, script)

    def call():
        with tempfile.TemporaryDirectory() as out:
            return module.main([*args, "--out", out])

    print(target, flush=True)
    return shot.loop(call, {expected}, runs, busy)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], *(int(a) for a in sys.argv[2:4])))
