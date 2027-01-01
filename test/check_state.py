import os
import pathlib
import sys
import tempfile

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
