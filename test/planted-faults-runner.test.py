import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "kits", "planted-faults", "tools", "runner.py")
CLAUDE = os.path.join(HERE, "claude-fake.js")
# guess, #586
HANG_S = 30
# guess, #586
TIMEOUT_S = 1


def load_runner(work):
    with mock.patch.dict(os.environ, {"KIT_WORK": work}):
        spec = importlib.util.spec_from_file_location("planted_faults_runner", SCRIPT)
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
    return runner


# #710
class GateLists(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)

    def test_g_710_reads_its_own_frozen_lists(self):
        runner = load_runner(self.work)
        self.assertEqual(runner.pass_plan(["G-710"], None), {"G-710": [1, 2, 3, 4]})

    def test_g_712_reads_its_own_frozen_lists(self):
        runner = load_runner(self.work)
        self.assertEqual(runner.pass_plan(["G-712"], None), {"G-712": [1, 2, 3, 4]})
        asked = runner.gate_questions(runner.lists_dir("G-712") / "look-2.txt")
        for q in ("vault.filter-bar", "vault.filter-panel", "vault.filter-drawer"):
            self.assertIn(q, asked)

    def test_a_load_whose_lists_were_never_cut_is_refused(self):
        runner = load_runner(self.work)
        with mock.patch.dict(runner.GATE["G-710"], {"lists": "gate-none"}):
            with self.assertRaisesRegex(ValueError, "no frozen lists for G-710"):
                runner.pass_plan(["G-710"], None)

    def test_a_load_the_kit_does_not_run_is_named_as_such(self):
        runner = load_runner(self.work)
        with self.assertRaisesRegex(ValueError, "no gate load G-typo"):
            runner.pass_plan(["G-typo"], None)


# #586
class ChildTimeout(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)
        replies = pathlib.Path(self.work, "replies.json")
        replies.write_text(json.dumps([{"hang": HANG_S}]))
        self.env = mock.patch.dict(
            os.environ, {"WFC_CLAUDE_BIN": CLAUDE, "FAKE_CLAUDE_REPLIES": str(replies)}
        )
        self.env.start()
        self.addCleanup(self.env.stop)
        self.runner.TIMEOUT = TIMEOUT_S

    def test_a_child_outlasting_the_timeout_fails_open_and_keeps_its_partial_transcript(
        self,
    ):
        folder = pathlib.Path(self.runner.WORK, "runs/r1/W/c01")
        folder.mkdir(parents=True)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            ok = self.runner.run_child(folder, "prompt", [], "findings")
        self.assertFalse(ok)
        self.assertIn(
            "fail-open: runs/r1/W/c01's partial transcript is read: TimeoutExpired: ",
            err.getvalue(),
        )
        init = {
            "type": "system",
            "subtype": "init",
            "cwd": os.path.realpath(folder),
            "model": self.runner.MODEL,
        }
        self.assertEqual(
            (folder / "transcript.jsonl").read_text(),
            json.dumps(init, separators=(",", ":")) + "\n",
        )
        self.assertFalse((folder / "result.json").exists())


# #693
class UsageLimit(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)
        replies = pathlib.Path(self.work, "replies.json")
        replies.write_text(json.dumps([{"usageLimit": "You've hit your limit"}]))
        self.calls = pathlib.Path(self.work, "calls.jsonl")
        self.env = mock.patch.dict(
            os.environ,
            {
                "WFC_CLAUDE_BIN": CLAUDE,
                "FAKE_CLAUDE_REPLIES": str(replies),
                "FAKE_CLAUDE_LOG": str(self.calls),
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_a_usage_limit_result_stops_the_run_without_a_second_attempt(self):
        folder = pathlib.Path(self.runner.WORK, "runs/r1/W/c01")
        folder.mkdir(parents=True)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
            ok = self.runner.run_child(folder, "prompt", [], "findings")
        self.assertFalse(ok)
        self.assertTrue(self.runner.STOP.is_set())
        self.assertEqual(len(self.calls.read_text().splitlines()), 1)
        self.assertIn("USAGE LIMIT: You've hit your limit", err.getvalue())
        self.assertFalse((folder / "result.json").exists())


# #712
REPLY = (
    '{"type":"result","result":"```json\\n'
    '{\\"answers\\": {\\"c01\\": {\\"vault.map-list\\": {\\"answer\\": \\"yes\\"}}}}'
    '\\n```"}\n'
)


class GateReplies(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)

    def test_a_left_out_question_is_named_absent_and_a_bad_answer_is_quoted(self):
        parsed = {"answers": {"c01": {"vault.map-list": {"answer": "n/a"}}}}
        self.assertEqual(
            self.runner.gate_unanswered(
                parsed, ["c01"], ["vault.map-list", "vault.filter-bar"]
            ),
            [
                'c01 vault.map-list: {"answer": "n/a"}',
                "c01 vault.filter-bar: absent",
            ],
        )

    def test_each_rejected_attempt_keeps_its_own_transcript(self):
        stub = pathlib.Path(self.work, "claude-stub")
        stub.write_text(
            f"#!/usr/bin/env python3\nimport sys\nsys.stdout.write({REPLY!r})\n"
        )
        stub.chmod(0o755)
        folder = pathlib.Path(self.runner.WORK, "runs/r1/G-new/p2-a/g-c01")
        folder.mkdir(parents=True)
        with (
            mock.patch.dict(os.environ, {"WFC_CLAUDE_BIN": str(stub)}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            ok = self.runner.run_child(
                folder,
                "prompt",
                [],
                "answers",
                valid=lambda parsed: self.runner.gate_unanswered(
                    parsed, ["c01"], ["vault.map-list", "vault.filter-bar"]
                ),
            )
        self.assertFalse(ok)
        for n in (1, 2):
            self.assertEqual((folder / f"transcript-{n}.jsonl").read_text(), REPLY)
        self.assertFalse((folder / "result.json").exists())


class ClaudeBin(unittest.TestCase):
    def test_the_bare_name_stands_where_the_var_is_unset(self):
        runner = load_runner(tempfile.gettempdir())
        with mock.patch.dict(os.environ):
            os.environ.pop("WFC_CLAUDE_BIN", None)
            self.assertEqual(runner.claude_bin(), "claude")

    def test_the_bare_name_stands_where_the_var_is_empty(self):
        runner = load_runner(tempfile.gettempdir())
        with mock.patch.dict(os.environ, {"WFC_CLAUDE_BIN": ""}):
            self.assertEqual(runner.claude_bin(), "claude")


# #711
PLANTS = os.path.join(HERE, "../kits/planted-faults/tools/gate-plants.py")
SCORE = os.path.join(HERE, "../kits/planted-faults/tools/score.py")
PROMPT_STUB = (
    "#!/usr/bin/env python3\n"
    "import sys\n"
    "open('prompt.txt', 'w').write(sys.stdin.read())\n"
)


def load_plants(work):
    with mock.patch.dict(os.environ, {"KIT_WORK": work}):
        spec = importlib.util.spec_from_file_location("planted_faults_plants", PLANTS)
        plants = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plants)
    return plants


class GateFacts(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)

    def test_a_load_cut_with_has_motion_runs_only_on_the_pages_that_move(self):
        self.assertTrue(self.runner.suits("M-new", "r2-v7g"))
        self.assertFalse(self.runner.suits("M-new", "manta-rank-g"))
        self.assertTrue(self.runner.suits("G-new", "manta-rank-g"))

    def dispatch(self, load):
        packet = pathlib.Path(self.work, "packets/r2-v7g")
        for f in ("shots/desktop-01.png", "pm/key.txt", "brief.md"):
            (packet / f).parent.mkdir(parents=True, exist_ok=True)
            (packet / f).write_text("x")
        (packet / "sheet").mkdir()
        for f in self.runner.SHEET_FILES:
            (packet / "sheet" / f).write_text("x")
        stub = pathlib.Path(self.work, "claude-stub")
        stub.write_text(PROMPT_STUB)
        stub.chmod(0o755)
        cid = self.runner.CID["r2-v7g"]
        with (
            mock.patch.dict(os.environ, {"WFC_CLAUDE_BIN": str(stub)}),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            self.runner.gate_job(1, load, 3, critic="a", group=[cid])
        folder = self.runner.gate_folder(1, load, 3, critic="a", group=[cid])
        return folder / cid, (folder / "prompt.txt").read_text()

    def test_a_moving_load_hands_each_critic_the_contact_sheets_and_names_them(self):
        cand, prompt = self.dispatch("M-new")
        self.assertTrue((cand / "sheet/sheet-desktop.png").exists())
        self.assertIn("`sheet/`", prompt)
        self.assertNotIn("{SHEETS}", prompt)

    def test_a_load_cut_without_has_motion_gets_no_sheets(self):
        cand, prompt = self.dispatch("G-new")
        self.assertFalse((cand / "sheet").exists())
        self.assertNotIn("`sheet/`", prompt)
        self.assertNotIn("{SHEETS}", prompt)

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, *args],
            capture_output=True,
            text=True,
            env={**os.environ, "KIT_WORK": self.work},
        )

    def test_a_gate_run_or_cut_names_its_loads(self):
        for mode in ("gate", "gate-lists"):
            p = self.run_tool(SCRIPT, mode)
            self.assertEqual(p.returncode, 2, mode)
            self.assertIn(f"{mode} needs --loads", p.stderr)

    def test_a_gate_run_refuses_where_no_candidate_has_the_loads_facts(self):
        p = self.run_tool(SCRIPT, "gate", "--loads", "M-new", "--cands", "manta-rank")
        self.assertEqual(p.returncode, 2)
        self.assertIn("M-new: no candidate given has its facts", p.stderr)

    def test_the_scorer_refuses_a_candidate_a_load_did_not_run_on(self):
        p = self.run_tool(SCORE, "tally", "--critics", "M-old", "--cands", "manta-rank")
        self.assertEqual(p.returncode, 2)
        self.assertIn("not every load ran on manta-rank (M-old)", p.stderr)


class GatePlantChecks(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.plants = load_plants(self.work)

    def test_a_test_is_its_one_old_and_one_new_load(self):
        self.assertEqual(self.plants.test_loads("gate-711"), ("M-old", "M-new"))
        with self.assertRaisesRegex(SystemExit, "names no one old and one new load"):
            self.plants.test_loads("gate-none")

    def fault(self, **over):
        return {
            "faults": [
                {
                    "id": "t",
                    "record": "vault.motion-purpose",
                    "stage": "treatment",
                    "area": "motion",
                    "lists": "gate-711",
                    **over,
                }
            ]
        }

    def test_a_plant_on_its_records_stage_and_asked_only_by_its_new_load_passes(self):
        self.plants.check_store(self.fault())

    def test_a_plant_naming_the_wrong_stage_is_refused(self):
        with self.assertRaisesRegex(SystemExit, "is not a role record"):
            self.plants.check_store(self.fault(stage="role"))

    def test_a_plant_whose_record_its_old_load_asks_is_refused(self):
        with self.assertRaisesRegex(SystemExit, "M-new asks and M-old does not"):
            self.plants.check_store(
                self.fault(
                    record="vault.focus-colour", stage="treatment", area="interaction"
                )
            )

    # #720
    def test_a_script_plant_on_a_record_check_flow_answers_passes(self):
        self.plants.check_store(
            self.fault(record="vault.motion-frequency", set="script", lists=None)
        )

    def test_a_script_plant_on_a_look_record_is_refused(self):
        with self.assertRaisesRegex(
            SystemExit, "not a record check-flow.table answers"
        ):
            self.plants.check_store(self.fault(set="script", lists=None))


# #720
class Scripts(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)

    def test_the_table_holds_only_the_script_plants_records_rows(self):
        wanted = {k["record"] for k in self.runner.script_plants()}
        source = [
            line
            for line in self.runner.FLOW_TABLE.read_text().splitlines()
            if line.split("|")[0].strip() in wanted
        ]
        self.assertTrue(source)
        self.assertEqual(self.runner.script_table().read_text().splitlines(), source)

    def seed(self, run, name, subjects):
        out = self.runner.script_folder(run, name)
        out.mkdir(parents=True)
        faults = [{"subject": s} for s in subjects]
        (out / "motion.json").write_text(
            json.dumps({"records": {"vault.motion-frequency": {"faults": faults}}})
        )

    def test_a_plant_is_caught_only_in_a_run_whose_faults_name_its_subject(self):
        self.seed(1, "r2-v7g", ["nav > button.open-sub", "a.other"])
        self.seed(2, "r2-v7g", ["a.other"])
        self.seed(1, "r2-v7", ["a.other"])
        self.seed(2, "r2-v7", [])
        with contextlib.redirect_stdout(io.StringIO()):
            got = self.runner.script_tally([1, 2], ["r2-v7g", "r2-v7"])
        self.assertEqual(got["plants"]["v7g-menu"], [True, False])
        self.assertEqual(
            got["pages"],
            {
                "r2-v7g": {"vault.motion-frequency": [1, 1]},
                "r2-v7": {"vault.motion-frequency": [1, 0]},
            },
        )


if __name__ == "__main__":
    sys.exit(unittest.main())
