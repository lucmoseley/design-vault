# #923
import json
import os
import pathlib
import pty
import re
import subprocess
import sys
import tempfile
import unittest

VAULT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = VAULT / "plugin" / "skills" / "design-round" / "scripts"
HELD = ("WFC_BROWSER_SLOT", "DESIGN_VAULT_BROWSER_ROOM")
RUN_S = 120  # guess, #923
NO_ROOM = "the browser opens with no memory held for it"
RESOLVER = VAULT / "scripts" / "lib" / "resolve-core.js"
LAUNCHER = """
const fs = require("node:fs");
const { spawnSync } = require("node:child_process");
const [flag, dashes, ...words] = process.argv.slice(2);
if (flag !== "--browser" || dashes !== "--") process.exit(90);
fs.appendFileSync(__dirname + "/launched", JSON.stringify(words) + "\\n");
if (fs.readFileSync(__dirname + "/launched", "utf8").split("\\n").length > 3) process.exit(93);
const done = spawnSync(words[0], words.slice(1), { stdio: "inherit" });
process.exitCode = done.status;
"""
FULL_LINES = f"<!doctype html><html lang=en><title>t</title><p>{'words ' * 2000}</p>"
PAGE = "<!doctype html><html lang=en><title>t</title><p>One line of plain text.</p>"
SEAMS = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
    '<path id="a" fill="#c00" d="M10 10 H50 V50 H10 Z"/>'
    '<path id="b" fill="#00c" d="M50 10 H90 V50 H50 Z"/>'
    '<path d="M10 10 L"/></svg>'
)


def untimed(progress):
    return re.sub(r"\d+ s$", "", progress, flags=re.MULTILINE)


class BrowserRoom(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name)
        self.adopter = self.tmp / "adopter"
        (self.adopter / "scripts" / "lib").mkdir(parents=True)
        (self.adopter / "scripts" / "lib" / "resolve-core.js").symlink_to(RESOLVER)
        self.core = self.tmp / "core"
        (self.core / "scripts").mkdir(parents=True)
        self.launcher(LAUNCHER)
        self.page = self.tmp / "page.html"
        self.page.write_text(PAGE)
        (self.tmp / "long.html").write_text(FULL_LINES)

    def launcher(self, source):
        (self.core / "scripts" / "queue-run.js").write_text(source)

    def launched(self):
        log = self.core / "scripts" / "launched"
        return (
            [json.loads(line) for line in log.read_text().splitlines()]
            if log.exists()
            else []
        )

    def env(self, **more):
        clean = {k: v for k, v in os.environ.items() if k not in HELD}
        return {**clean, "WORKFLOW_CORE_DIR": str(self.core), **more}

    def run_script(self, name, *args, cwd=None, **env):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *map(str, args)],
            cwd=cwd or self.adopter,
            env=self.env(**env),
            capture_output=True,
            text=True,
            timeout=RUN_S,
            check=False,
        )

    def cross_table(self, device):
        table = self.tmp / "cross.table"
        text = (SCRIPTS / "check-cross.table").read_text()
        table.write_text(text.replace("Pixel 7", device))
        return table

    def test_a_hand_run_script_restarts_once_through_the_launcher(self):
        out = self.tmp / "out"
        done = self.run_script("check-text.py", self.page, "--out", out)
        self.assertEqual(
            self.launched(),
            [
                [
                    sys.executable,
                    str(SCRIPTS / "check-text.py"),
                    str(self.page),
                    "--out",
                    str(out),
                ]
            ],
            done.stderr,
        )

    def test_the_launcher_leaves_report_output_and_exit_code_unchanged(self):
        for name, words in (
            ("check-text.py", [self.page, "--out", self.tmp / "text"]),
            ("check-measure.py", [self.page]),
            ("check-measure.py", [self.tmp / "long.html"]),
        ):
            with self.subTest(name, words=words):
                direct = self.run_script(name, *words, WFC_BROWSER_SLOT="held")
                self.assertEqual(self.launched(), [])
                through = self.run_script(name, *words)
                self.assertEqual(len(self.launched()), 1, through.stderr)
                (self.core / "scripts" / "launched").unlink()
                self.assertEqual(
                    (through.returncode, through.stdout, untimed(through.stderr)),
                    (direct.returncode, direct.stdout, untimed(direct.stderr)),
                )

    def test_a_script_the_launcher_started_does_not_wait_again(self):
        self.run_script("check-measure.py", self.page, WFC_BROWSER_SLOT="held")
        self.assertEqual(self.launched(), [])

    def test_with_no_workflow_core_in_the_project_it_runs_at_once_and_says_nothing(
        self,
    ):
        done = self.run_script("check-measure.py", self.page, cwd=self.tmp)
        self.assertEqual(self.launched(), [])
        self.assertNotIn("fail-open", done.stderr)
        self.assertIn("Measure lens", done.stdout)

    def test_a_project_whose_workflow_core_is_absent_or_too_old_runs_and_says_so(self):
        self.launcher("process.exit(91)")
        for core in (self.core, self.tmp / "none"):
            with self.subTest(core.name):
                done = self.run_script(
                    "check-measure.py", self.page, WORKFLOW_CORE_DIR=str(core)
                )
                self.assertIn(NO_ROOM, done.stderr)
                self.assertIn("Measure lens", done.stdout)

    def test_a_run_that_opens_no_browser_does_not_wait(self):
        done = self.run_script("check-measure.py", self.tmp / "none.html")
        self.assertEqual((done.returncode, self.launched()), (2, []), done.stderr)

    def test_a_program_that_only_imports_the_runner_is_never_restarted(self):
        program = self.tmp / "program.py"
        program.write_text(
            f"import sys\nsys.path.insert(0, {str(SCRIPTS)!r})\n"
            "import runner\nwith runner.chromium():\n    print('opened')\n"
        )
        done = subprocess.run(
            [sys.executable, program],
            cwd=self.adopter,
            env=self.env(),
            capture_output=True,
            text=True,
            timeout=RUN_S,
            check=False,
        )
        self.assertEqual((done.stdout, self.launched()), ("opened\n", []), done.stderr)

    def test_check_cross_waits_before_its_own_playwright_block(self):
        self.launcher(LAUNCHER.replace("const done", "process.exit(92);\nconst done"))
        done = self.run_script(
            "check-cross.py",
            self.page,
            "--out",
            self.tmp / "cross",
            "--table",
            self.cross_table("no such device"),
        )
        self.assertEqual((done.returncode, len(self.launched())), (92, 1), done.stderr)

    def test_check_seams_says_each_note_once_on_a_terminal(self):
        svg = self.tmp / "seams.svg"
        svg.write_text(SEAMS)
        ours, theirs = pty.openpty()
        child = subprocess.Popen(
            [
                sys.executable,
                SCRIPTS / "check-seams.py",
                svg,
                "--out",
                self.tmp / "seams",
            ],
            cwd=self.adopter,
            env=self.env(),
            stdout=theirs,
            stderr=subprocess.DEVNULL,
        )
        os.close(theirs)
        said = b""
        while True:
            try:
                got = os.read(ours, 65536)
            except OSError:
                break
            if not got:
                break
            said += got
        os.close(ours)
        child.wait(RUN_S)
        lines = said.decode().splitlines()
        self.assertEqual(len(self.launched()), 1, lines)
        self.assertEqual(
            sum("could not read the shape" in line for line in lines), 1, lines
        )
        self.assertEqual(len(lines), len(set(lines)), said.decode())


if __name__ == "__main__":
    unittest.main()
