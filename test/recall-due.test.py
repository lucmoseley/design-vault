import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ("kits/recall/tools", "plugin/skills/design-round/scripts")
sys.path[:0] = [str(ROOT / part) for part in TOOLS]
import regression  # noqa: E402

HELD = (
    "kits/recall/tools",
    "kits/recall/prompts",
    "kits/planted-faults/tools",
    "kits/planted-faults/prompts",
    "kits/planted-faults/packets",
    "plugin/skills",
    "scripts/lib",
)
RECORDS = "plugin/skills/design-critique/rules"
CHECK = "plugin/skills/design-round/scripts/check-text.py"
WHOLE = "kits/planted-faults/prompts/WM.md"
SCORED = "2026-12-01T12:00+00:00"
SAME_DAY, NEXT_DAY = "2026-12-01", "2026-12-02"
GH = """#!/usr/bin/env python3
import json, pathlib, sys
here = pathlib.Path(__file__).parent
print((here / "open.json").read_text())
"""
FILER = """const fs = require("node:fs");
fs.appendFileSync(process.env.FILED, JSON.stringify({ args: process.argv.slice(2), body: fs.readFileSync(0, "utf8") }) + "\\n");
const alike = !process.argv.includes("--distinct-from");
if (alike) console.error("Nothing filed: re-run with --distinct-from 944,943.");
else console.log("#950");
process.exitCode = alike ? 2 : 0;
"""


# #944
class Due(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.tmp)
        cls.vault = cls.tmp / "vault"
        for part in HELD:
            shutil.copytree(
                ROOT / part,
                cls.vault / part,
                ignore=shutil.ignore_patterns("node_modules", "__pycache__"),
            )
        shutil.copy(ROOT / "confined-child.json", cls.vault)
        shutil.copy(ROOT / "gate_needs.py", cls.vault)
        (cls.vault / "plugin/node_modules").symlink_to(ROOT / "plugin/node_modules")
        cls.write("set/pages.json", {"pages": []})
        cls.write("gh", GH)
        (cls.tmp / "gh").chmod(0o755)
        cls.write("core/scripts/file-issue.js", FILER)
        cls.env = os.environ | {
            "RECALL_SET": str(cls.tmp / "set"),
            "RECALL_PRIVATE": str(cls.tmp / "private"),
            "RECALL_WORK": str(cls.tmp / "work"),
            "WFC_GH": str(cls.tmp / "gh"),
            "WORKFLOW_CORE_DIR": str(cls.tmp / "core"),
            "FILED": str(cls.tmp / "filed.jsonl"),
        }
        cls.git("init", "-q")
        cls.git("add", ".")
        cls.git("commit", "-qm", "Start")
        cls.recall("stored")
        cls.digests = json.loads((cls.tmp / "work/digests.json").read_text())

    @classmethod
    def write(cls, name, data):
        path = cls.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    @classmethod
    def git(cls, *args, **env):
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        cmd = ["git", "-C", str(cls.vault), *who, "-c", "core.hooksPath=/dev/null"]
        env = os.environ | env
        subprocess.run([*cmd, *args], check=True, capture_output=True, env=env)

    @classmethod
    def recall(cls, *args, **env):
        cmd = [sys.executable, str(cls.vault / "kits/recall/tools/recall.py"), *args]
        run = subprocess.run(
            cmd, env=cls.env | env, capture_output=True, text=True, check=False
        )
        if run.returncode:
            raise AssertionError(f"exit {run.returncode}: {run.stdout}{run.stderr}")
        return run.stdout

    def setUp(self):
        self.write(
            "set/results-1.json",
            {"scored": SCORED, "commit": "a", "digests": self.digests},
        )
        self.write("open.json", [])
        self.write("filed.jsonl", "")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.addCleanup(self.git, "checkout", "-q", "HEAD", "--", ".")

    def filed(self):
        lines = (self.tmp / "filed.jsonl").read_text().splitlines()
        return [json.loads(line) for line in lines]

    def edit(self, name, old, new):
        path = self.vault / name
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))

    def reword_a_record(self):
        for path in sorted((self.vault / RECORDS).glob("*.md")):
            for record in path.read_text().split("\n### ")[1:]:
                if "vault.theme\n" in record:
                    line = next(x for x in record.splitlines() if "question:" in x)
                    return self.edit(path.relative_to(self.vault), line, f"{line} So?")
        self.fail("no record vault.theme")

    def due(self, *args, day=NEXT_DAY, **env):
        return self.recall("due", "--today", day, *args, **env)

    def test_nothing_is_due_while_the_critics_read_what_was_last_scored(self):
        self.assertEqual(self.due(), "")

    def test_a_changed_rule_record_makes_a_run_due(self):
        self.reword_a_record()
        self.assertIn("recall run due: what W reads", self.due())

    def test_a_changed_critic_prompt_makes_a_run_due(self):
        self.edit(WHOLE, "You see it for the first time", "You see it once")
        self.assertIn("recall run due: what W reads", self.due())

    def test_a_changed_model_makes_a_run_due(self):
        said = self.due(CRITIC_MODEL="claude-next")
        self.assertIn("recall run due: what W, G reads", said)

    def test_a_changed_check_script_makes_nothing_due(self):
        self.edit(CHECK, "\n", "\n# reworded\n")
        self.assertEqual(self.due(), "")

    def test_a_change_on_a_day_already_scored_is_due_the_next_day(self):
        self.edit(WHOLE, "You see it for the first time", "You see it once")
        self.assertEqual(self.due(day=SAME_DAY), "")
        self.assertIn("recall run due", self.due(day=NEXT_DAY))

    def test_only_the_newest_score_of_a_critic_counts(self):
        older = {
            "scored": "2026-11-01T12:00+00:00",
            "commit": "a",
            "digests": {"W": "older"},
        }
        self.write("set/results-0.json", older)
        self.addCleanup((self.tmp / "set/results-0.json").unlink)
        self.assertEqual(self.due(), "")

    def test_a_due_run_is_filed_once_and_only_from_mains_text(self):
        old = {"scored": SCORED, "commit": "a", "digests": self.digests | {"G": "old"}}
        self.write("set/results-1.json", old)
        self.assertIn("filed its ticket: #950", self.due("--file"))
        refused, call = self.filed()
        args = call["args"]
        self.assertEqual(args, [*refused["args"], "--distinct-from", "944,943"])
        self.assertEqual(args[args.index("--standalone") + 1], regression.STANDALONE)
        self.assertTrue(regression.STANDALONE)
        self.assertIn("\nKeys: critics\n", call["body"])
        self.assertNotIn("urgent", args)
        self.assertIn("(G)", call["body"])

        title = args[args.index("--title") + 1]
        self.write("open.json", [{"number": 951, "title": title}])
        self.assertIn("its ticket is open: #951", self.due("--file"))
        self.write("open.json", [])
        self.edit(WHOLE, "You see it for the first time", "You see it once")
        self.assertEqual(self.due("--file"), "")
        self.assertEqual(len(self.filed()), 2)

    def test_a_failure_names_a_commit_older_than_the_score_that_landed_after_it(self):
        start = self.rev("HEAD")
        self.addCleanup(self.git, "reset", "-q", "--hard", start)
        self.edit(WHOLE, "You see it for the first time", "You see it once")
        self.git("commit", "-qam", "Reword", GIT_COMMITTER_DATE="2026-11-30T12:00Z")
        self.edit(CHECK, "\n", "\n# reworded\n")
        self.git("commit", "-qam", "Leave the critics alone")
        rows = [regression.Scored("results-1.json", None, start, {"W": "old"})]
        end = {"commit": self.rev("HEAD"), "digests": {"W": "new"}}
        said = regression.commits_between(self.vault, rows, end)
        self.assertRegex(said, r"^- \w+ Reword$")

    def rev(self, name):
        cmd = ["git", "-C", str(self.vault), "rev-parse", name]
        return subprocess.check_output(cmd, text=True).strip()

    def test_a_check_that_cannot_run_says_so_and_stops_no_session(self):
        self.write(
            "set/results-1.json",
            {"scored": SCORED, "commit": "a", "digests": {"W": "old"}},
        )
        unknown = "could not tell whether one is due, or file it"
        self.assertIn(unknown, self.due("--file", WFC_GH=str(self.tmp / "absent")))
        self.write("set/results-1.json", {"digests": self.digests})
        self.assertIn(unknown, self.due("--file"))


if __name__ == "__main__":
    unittest.main()
