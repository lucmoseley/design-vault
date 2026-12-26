import io
import json
import os
import pty
import re
import subprocess
import sys
import tempfile
import unittest

import child

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
TEXT = os.path.join(SCRIPTS, "check-text.py")
MEASURE = os.path.join(SCRIPTS, "check-measure.py")
CROSS = os.path.join(SCRIPTS, "check-cross.py")
CROSS_TABLE = os.path.join(SCRIPTS, "check-cross.table")
SEAMS = os.path.join(SCRIPTS, "check-seams.py")
RESOLVER = os.path.join(HERE, "..", "scripts", "lib", "resolve-core.js")
HELD = ("WFC_BROWSER_SLOT", "DESIGN_VAULT_NO_BROWSER_WAIT")
RUN_S = 120  # guess, #923
NO_ROOM = "the browser opens with no memory held for it"
UNFILLED = "No running text sets a full line at any width"
LAUNCHER = """
const fs = require("node:fs");
const { spawnSync } = require("node:child_process");
const [flag, dashes, ...words] = process.argv.slice(2);
if (flag !== "--browser" || dashes !== "--") process.exit(90);
const log = __dirname + "/launched";
const again = fs.existsSync(log);
fs.appendFileSync(log, JSON.stringify(words) + "\\n");
if (again) process.exit(93);
process.exitCode = spawnSync(words[0], words.slice(1), { stdio: "inherit" }).status;
"""
HOLDING_LAUNCHER = LAUNCHER.replace("process.exitCode =", "process.exit(92);")
OLD_LAUNCHER = "process.exit(91);"
LONG_TEXT = "words " * 2000  # guess, #923
PAGE = "<!doctype html><html lang=en><title>t</title><p>{}</p>"
SEAMS_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
    '<path id="a" fill="#c00" d="M10 10 H50 V50 H10 Z"/>'
    '<path id="b" fill="#00c" d="M50 10 H90 V50 H50 Z"/>'
    '<path d="M10 10 L"/></svg>'
)
ECHO = (
    "import sys; print(sys.argv[2:]); print('said', file=sys.stderr);"
    " sys.exit(int(sys.argv[1]))"
)
ECHOED = ((0, []), (1, ["a b", "--out"]), (7, ["--", "é"]))


def untimed(progress):
    return re.sub(r"\d+ s$", "", progress, flags=re.MULTILINE)


def run(argv, cwd, env):
    return subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=RUN_S,
        check=False,
    )


class BrowserRoom(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.adopter = self.at("adopter")
        lib = self.at("adopter", "scripts", "lib")
        os.makedirs(lib)
        os.symlink(RESOLVER, os.path.join(lib, "resolve-core.js"))
        self.core = self.at("core")
        os.makedirs(self.at("core", "scripts"))
        self.launcher = self.write(LAUNCHER, "core", "scripts", "queue-run.js")
        self.page = self.write(PAGE.format("One line."), "page.html")

    def at(self, *parts):
        return os.path.join(self.tmp, *parts)

    def write(self, text, *parts):
        with open(self.at(*parts), "w", encoding="utf8") as fh:
            fh.write(text)
        return self.at(*parts)

    def launched(self):
        log = self.at("core", "scripts", "launched")
        if not os.path.exists(log):
            return []
        with open(log, encoding="utf8") as fh:
            return [json.loads(line) for line in fh]

    def env(self, **more):
        clean = {k: v for k, v in os.environ.items() if k not in HELD}
        return {**clean, "WORKFLOW_CORE_DIR": self.core, **more}

    def by_hand(self, script, *args, cwd=None, **env):
        argv = [sys.executable, script, *args]
        return run(argv, cwd or self.adopter, self.env(**env))

    def judged(self, done, code, stdout="", stderr=""):
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        self.assertIn(stdout, done.stdout)
        self.assertIn(stderr, done.stderr)

    def test_a_hand_run_script_restarts_once_with_its_report_and_exit_code_unchanged(
        self,
    ):
        long = self.write(PAGE.format(LONG_TEXT), "long.html")
        codes = set()
        for script, *args in (
            (TEXT, self.page, "--out", self.at("text")),
            (MEASURE, self.page),
            (MEASURE, long),
        ):
            with self.subTest(os.path.basename(script), args=args):
                direct = self.by_hand(script, *args, WFC_BROWSER_SLOT="held")
                self.assertEqual(self.launched(), [])
                through = self.by_hand(script, *args)
                self.assertEqual(self.launched(), [[sys.executable, script, *args]])
                os.remove(self.at("core", "scripts", "launched"))
                self.assertNotEqual(direct.stdout, "", direct.stderr)
                self.assertEqual(
                    (through.returncode, through.stdout, untimed(through.stderr)),
                    (direct.returncode, direct.stdout, untimed(direct.stderr)),
                )
                codes.add(direct.returncode)
        self.assertGreater(len(codes), 1, codes)

    def test_with_no_launcher_to_wait_through_it_runs_at_once_and_says_so_in_a_line(
        self,
    ):
        self.write(OLD_LAUNCHER, "core", "scripts", "queue-run.js")
        for name, cwd, core, why in (
            ("no project", self.tmp, self.core, "no project holding"),
            ("not installed", self.adopter, self.at("none"), "resolve-core: no"),
            ("too old", self.adopter, self.core, "takes no --browser"),
        ):
            with self.subTest(name):
                done = self.by_hand(
                    MEASURE, self.page, cwd=cwd, WORKFLOW_CORE_DIR=core
                )
                self.judged(done, 6, stdout=UNFILLED)
                notices = [
                    line
                    for line in done.stderr.splitlines()
                    if not line.startswith("measure: ")
                ]
                self.assertEqual(len(notices), 1, done.stderr)
                self.assertIn(NO_ROOM, notices[0])
                self.assertIn(why, notices[0])

    def test_a_run_that_opens_no_browser_does_not_wait(self):
        done = self.by_hand(MEASURE, self.at("none.html"))
        self.judged(done, 2, stderr="no such file")
        self.assertEqual(self.launched(), [])

    def test_a_program_that_only_imports_the_runner_is_never_restarted(self):
        program = self.write(
            f"import sys\nsys.path.insert(0, {SCRIPTS!r})\n"
            "import runner\nwith runner.chromium():\n    print('opened')\n",
            "program.py",
        )
        self.judged(self.by_hand(program), 0, stdout="opened\n")
        self.assertEqual(self.launched(), [])

    def test_check_cross_waits_before_its_own_playwright_block(self):
        self.write(HOLDING_LAUNCHER, "core", "scripts", "queue-run.js")
        with open(CROSS_TABLE, encoding="utf8") as fh:
            table = fh.read()
        self.assertIn("Pixel 7", table)
        unknown = self.write(table.replace("Pixel 7", "no such device"), "cross.table")
        done = self.by_hand(
            CROSS, self.page, "--out", self.at("cross"), "--table", unknown
        )
        self.judged(done, 92)
        self.assertEqual(len(self.launched()), 1)

    def test_check_seams_says_each_note_once_on_a_terminal(self):
        svg = self.write(SEAMS_SVG, "seams.svg")
        ours, theirs = pty.openpty()
        self.addCleanup(os.close, ours)
        child = subprocess.Popen(
            [sys.executable, SEAMS, svg, "--out", self.at("seams")],
            cwd=self.adopter,
            env=self.env(),
            stdout=theirs,
            stderr=subprocess.DEVNULL,
        )
        os.close(theirs)
        said = b""
        try:
            while got := os.read(ours, io.DEFAULT_BUFFER_SIZE):
                said += got
        except OSError:
            pass
        self.assertEqual(child.wait(RUN_S), 6, said.decode())
        self.assertEqual(len(self.launched()), 1)
        self.assertEqual(said.decode().count("could not read the shape"), 1)

    @unittest.skipIf(
        os.environ.get("CI"),
        "the real launcher's cases run on the founder's machine, never in CI",
    )
    def test_the_stand_in_runs_a_command_as_the_real_launcher_does(self):
        asked = run(
            ["node", "-p", "require(process.argv[1]).resolveCore()", RESOLVER],
            HERE,
            {**os.environ},
        )
        self.judged(asked, 0)
        real = os.path.join(asked.stdout.strip(), "scripts", "queue-run.js")
        for launcher in (self.launcher, real):
            for code, args in ECHOED:
                with self.subTest(launcher, code=code):
                    words = [sys.executable, "-c", ECHO, str(code), *args]
                    done = run(
                        ["node", launcher, "--browser", "--", *words], HERE, self.env()
                    )
                    self.judged(done, code, stderr="said\n")
                    self.assertEqual(done.stdout, f"{args}\n")
                    if launcher == self.launcher:
                        os.remove(self.at("core", "scripts", "launched"))


if __name__ == "__main__":
    child.main(workers=3)  # measured 9-15 s, against 21 s on one, #923
