import os
import sys
import time

from playwright.sync_api import Page

# measured 1000 ms reproduced the late read, #697
LATE_EDGE_MS = 1000
EDGE_READ = "performance.now()"
PLANTED = "late edge planted"

FLOW = os.path.join(
    os.path.dirname(__file__),
    "..",
    "plugin",
    "skills",
    "design-round",
    "scripts",
    "check-flow.py",
)
SCRIPTS = os.path.dirname(FLOW)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402


def late_first_edge(evaluate):
    planted = []

    def delayed(self, expression, *args, **kw):
        if expression == EDGE_READ and not planted:
            planted.append(True)
            time.sleep(LATE_EDGE_MS / 1000)
            print(PLANTED, flush=True)
        return evaluate(self, expression, *args, **kw)

    return delayed


if __name__ == "__main__":
    Page.evaluate = late_first_edge(Page.evaluate)
    flow = siblings.load(SCRIPTS, "check-flow.py")
    sys.exit(flow.main(sys.argv[1:]))
