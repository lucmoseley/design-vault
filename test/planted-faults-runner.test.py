import contextlib
import importlib.util
import io
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "kits", "planted-faults", "tools", "runner.py")
PARTIAL = '{"type":"system","subtype":"init"}\n'
# guess, #586
STUB_SLEEP_S = 30
# guess, #586
TIMEOUT_S = 1
STUB = (
    "#!/usr/bin/env python3\n"
    "import sys, time\n"
    f"sys.stdout.write({PARTIAL!r})\n"
    "sys.stdout.flush()\n"
    f"time.sleep({STUB_SLEEP_S})\n"
)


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
        self.assertIn(
            "vault.filter-bar",
            runner.gate_questions(runner.lists_dir("G-712") / "look-2.txt"),
        )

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
        stub = pathlib.Path(self.work, "claude-stub")
        stub.write_text(STUB)
        stub.chmod(0o755)
        self.env = mock.patch.dict(os.environ, {"WFC_CLAUDE_BIN": str(stub)})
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
        self.assertEqual((folder / "transcript.jsonl").read_text(), PARTIAL)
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
                parsed, ["c01"], ["vault.map-list", "vault.filter-place"]
            ),
            [
                'c01 vault.map-list: {"answer": "n/a"}',
                "c01 vault.filter-place: absent",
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
                    parsed, ["c01"], ["vault.map-list", "vault.filter-place"]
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
        for f in ("sheet-desktop.png", "sheet-phone.png", "sheet.json"):
            (packet / "sheet" / f).write_text("x")
        cid = self.runner.CID["r2-v7g"]
        seen = {}

        def child(folder, prompt, *a, **k):
            seen["prompt"], seen["folder"] = prompt, folder / cid
            return True

        with (
            mock.patch.object(self.runner, "run_child", child),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.runner.gate_job(1, load, 3, critic="a", group=[cid])
        return seen

    def test_a_moving_load_hands_each_critic_the_contact_sheets_and_names_them(self):
        seen = self.dispatch("M-new")
        self.assertTrue((seen["folder"] / "sheet/sheet-desktop.png").exists())
        self.assertIn("`sheet/`", seen["prompt"])
        self.assertNotIn("{SHEETS}", seen["prompt"])

    def test_a_load_cut_without_has_motion_gets_no_sheets(self):
        seen = self.dispatch("G-new")
        self.assertFalse((seen["folder"] / "sheet").exists())
        self.assertNotIn("`sheet/`", seen["prompt"])
        self.assertNotIn("{SHEETS}", seen["prompt"])


if __name__ == "__main__":
    sys.exit(unittest.main())
