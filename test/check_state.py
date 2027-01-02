import contextlib
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-state.py"
)
SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

state = siblings.load(SCRIPTS, "check-state.py")
FIXTURES = pathlib.Path(HERE, "fixtures", "state").resolve()
FAULT = FIXTURES / "tier01-fault.html"


with open(state.TABLE, encoding="utf8") as fh:
    TABLE_TEXT = fh.read()


PARTS = {
    "editable-value": ".editable",
    "video": ".player",
    "zoomable": ".zoomable",
    "select-all": ".select-all",
    "toast": ".toast",
}
# guess, #312
CLI_TIMEOUT_S = 2400
# guess, #1109: five times the 60 s the self-swapping page took
HANG_TIMEOUT_S = 300


def command(page, out, *extra):
    argv = [sys.executable, SCRIPT, str(page), "--out", str(out), *map(str, extra)]
    for name, selector in PARTS.items():
        argv += ["--part", f"{name}={selector}"]
    return argv


def table_for(records):
    lines = TABLE_TEXT.splitlines()
    return "".join(f"{x}\n" for x in lines if x.split("|")[0].strip() in records)


EXPANDED_LINE = table_for({"vault.expanded-state"}).strip()


class PageRun:
    page = None
    records = ()
    stale = False

    @classmethod
    def setUpClass(cls):
        folder = pathlib.Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        table = folder / "share.table"
        table.write_text(table_for(cls.records))
        out = folder / "out" / "state.json"
        out.parent.mkdir()
        if cls.stale:
            out.write_text("{}")
        before = out.stat() if cls.stale else None
        done = child.run(
            command(cls.page, out.parent, "--table", table), timeout=CLI_TIMEOUT_S
        )
        written = child.output_json(done, out, before)
        cls.code, cls.printed, cls.err = done.returncode, done.stdout, done.stderr
        cls.written = written
        cls.found = {f["id"]: f for f in written["findings"]}

    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(list(self.written), ["url", "run_at", "answers", "findings"])


def run_line(page, line, *extra, timeout=CLI_TIMEOUT_S):
    with tempfile.TemporaryDirectory() as out:
        table = pathlib.Path(out, "one.table")
        table.write_text(line + "\n")
        done = child.run(
            command(page, out, "--table", table, *extra),
            timeout=timeout,
        )
        return done.returncode, done.stdout, done.stderr


LEAVE_TIMEOUT_MS = 5000  # guess, #868


@contextlib.contextmanager
def written(source):
    with tempfile.TemporaryDirectory() as folder:
        page = pathlib.Path(folder, "page.html")
        page.write_text(source)
        yield page.as_uri()


OWN_CAP_MS = 1000  # guess, #1051


class OwnChangesRun(unittest.TestCase):
    def setUp(self):
        self.browser = self.enterContext(state.runner.chromium())
        self.runs = {}

    def judged(self, page, record, *, cap=OWN_CAP_MS):
        run = self.runs.get(page) or state.Run(
            self.browser,
            page,
            parts=PARTS,
            absent=set(),
            handover=[],
            timeout=LEAVE_TIMEOUT_MS,
        )
        self.runs[page] = run
        table = state.parse(table_for({record}))
        with mock.patch.object(state.pointer, "SETTLE_CAP_MS", cap):
            (found,) = state.gathered(table, [state.judge(run, table, *table)])
        return found

    def found(self, source, record, **how):
        with written(source) as page:
            return self.judged(page, record, **how)

    def clean_source(self, source, record):
        with written(source) as page:
            self.clean(page, record)

    def clean(self, page, record, **how):
        f = self.judged(page, record, **how)
        review = [r for r in f["review"] if not r["what"].startswith("axe ")]
        self.assertEqual(
            (f["answer"], f["misses"], f["unjudged"], review), ("pass", [], [], [])
        )


SWAP_MS = 700  # guess, #1067


DRIVERS = {
    "interval": "setInterval(step,SWAP)",
    "timeout": "(function go(){setTimeout(()=>{step();go()},SWAP)})()",
    "frames": "let t=performance.now();requestAnimationFrame(function f(now)"
    "{if(now-t>=SWAP){t=now;step()}requestAnimationFrame(f)})",
    "css": "document.body.insertAdjacentHTML('beforeend','<style>@keyframes s{to{opacity:.5}}"
    '</style><i style="animation:s SWAPms infinite">.</i>\');'
    "addEventListener('animationiteration',step)",
    "web": "(function go(){document.body.animate({color:['#000','#111']},SWAP).onfinish="
    "()=>{step();go()}})()",
    "task": "(async()=>{for(;;){await scheduler.postTask(()=>{},{delay:SWAP});step()}})()",
    "frame": "addEventListener('message',step);const f=document.createElement('iframe');"
    "f.srcdoc='<scr'+'ipt>setInterval(()=>parent.postMessage(1,\"*\"),SWAP)</scr'+'ipt>';"
    "document.body.append(f)",
}


DRIVERS = {k: v.replace("SWAP", str(SWAP_MS)) for k, v in DRIVERS.items()}


QUOTE = """<!doctype html><title>Quote</title>
<button type=button id=b>Next quote</button><p id=q>Quote 0</p>
<script>let k=0;const step=()=>{q.textContent='Quote '+ ++k};%s;%s</script>"""


FAULTS = {
    "vault.key-shortcuts": "addEventListener('keydown',e=>{if(e.key==='n')step()})",
    "vault.act-on-release": "b.onpointerdown=step",
}


# #1088
ON_WATCH = (
    "const onWatch=f=>Object.defineProperty(window,'%s',"
    "{get:()=>true,set:()=>{setTimeout(f)}});" % state.WATCHED
)
