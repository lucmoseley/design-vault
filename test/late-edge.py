import os
import sys

# measured 1000 ms reproduced the late read, #697
LATE_EDGE_MS = 1000
PLANTED = "late edge planted"
EDGE_READ = "if (now.at !== last.at) changes.push([performance.now(), now]);"
LATE_READ = (
    "if (now.at !== last.at) { if (!globalThis.__lateEdge) { globalThis.__lateEdge = true; "
    f"await new Promise((done) => globalThis.__pwClock.builtins.setTimeout(done, {LATE_EDGE_MS})); }} "
    "changes.push([performance.now(), now]); }"
)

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

if __name__ == "__main__":
    flow = siblings.load(SCRIPTS, "check-flow.py")
    if flow.WATCH_JS.count(EDGE_READ) != 1:
        sys.exit(
            f"late-edge.py: check-flow's WATCH_JS no longer reads a frame edge as {EDGE_READ}"
        )
    flow.WATCH_JS = flow.WATCH_JS.replace(EDGE_READ, LATE_READ)
    print(PLANTED, flush=True)
    sys.exit(flow.main(sys.argv[1:]))
