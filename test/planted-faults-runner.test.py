import contextlib
import importlib.util
import io
import json
import os
import pathlib
import re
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
SIBLINGS = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "siblings.py"
)
sys.path.insert(0, os.path.dirname(SIBLINGS))
import siblings  # noqa: E402


def load_runner(work):
    with mock.patch.dict(os.environ, {"KIT_WORK": work}):
        # #1029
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


class Dispatches(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)

    def groups(self, names, sheets):
        cids = [self.runner.CID[n] for n in names]
        return self.runner.gate_groups(cids, dict.fromkeys(cids, sheets))

    def test_a_dispatch_holds_at_most_30_sheets(self):
        names = ["r1-v1", "r1-v2", "r1-v3", "r1-v5"]
        self.assertEqual([len(g) for g in self.groups(names, 10)], [3, 1])
        self.assertEqual([len(g) for g in self.groups(names, 11)], [2, 2])

    def test_a_candidate_over_the_bound_gets_a_dispatch_to_itself(self):
        self.assertEqual([len(g) for g in self.groups(["r1-v1", "r1-v2"], 31)], [1, 1])

    def test_a_dispatch_holds_at_most_the_group_bound(self):
        names = ["r1-v1", "r1-v2", "r1-v3", "r1-v5"]
        with mock.patch.object(self.runner, "GATE_GROUP", 3):
            self.assertEqual([len(g) for g in self.groups(names, 1)], [3, 1])

    def test_two_copies_of_one_page_never_share_a_dispatch(self):
        self.assertEqual([len(g) for g in self.groups(["r2-v7", "r2-v7p"], 1)], [1, 1])


# #793
class StagedOnly(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(self.work)

    def test_a_live_checked_record_leaves_the_list_and_a_staged_one_stays(self):
        live = "### vault.a\n- answered-by: script\n- script: x.py\n- status: live\n"
        staged = live.replace("live", "staged")
        self.assertEqual(self.runner.without_live_checks(staged), staged)
        owed = staged.replace("x.py", "owed")
        self.assertIn("answered-by: whole-page", self.runner.without_live_checks(owed))
        self.assertEqual(
            self.runner.without_live_checks(live),
            "### vault.a\n- answered-by: whole-page\n- status: live\n",
        )

    def test_a_staged_only_cut_holds_the_staged_records_and_no_live_one(self):
        store = pathlib.Path(self.work, "rules")
        shutil.copytree(self.runner.STORE, store)
        parts = store / "interaction.md"
        head, rest = parts.read_text().split("### vault.affordance\n")
        rest = rest.replace("- status: live", "- status: staged", 1)
        parts.write_text(f"{head}### vault.affordance\n{rest}")
        with (
            mock.patch.object(self.runner, "ROOT", pathlib.Path(self.work)),
            mock.patch.object(self.runner, "STORE", store),
        ):
            self.runner.gate_lists(["B1-new"])
            looks = list(self.runner.lists_dir("B1-new").glob("look-*.txt"))
        asked = [q for look in looks for q in self.runner.gate_questions(look)]
        text = "".join(f.read_text() for f in store.glob("*.md"))
        records = dict(
            re.findall(r"^### (vault\.[\w-]+)\n(.*?)(?=^### |\Z)", text, re.M | re.S)
        )
        staged = [
            q
            for q, record in records.items()
            if "- status: staged" in record and "- answered-by: look" in record
        ]
        self.assertIn("vault.affordance", staged)
        self.assertEqual(sorted(asked), sorted(staged))

    def test_the_two_batch_1_loads_ask_no_question_twice(self):
        asked = {
            load: [
                q
                for look in self.runner.lists_dir(load).glob("look-*.txt")
                for q in self.runner.gate_questions(look)
            ]
            for load in ("B1-old", "B1-new")
        }
        self.assertEqual(
            {k: len(v) for k, v in asked.items()}, {"B1-old": 74, "B1-new": 40}
        )
        self.assertFalse(set(asked["B1-old"]) & set(asked["B1-new"]))


def serve_fake(case, replies):
    case.work = tempfile.mkdtemp()
    case.addCleanup(shutil.rmtree, case.work)
    case.runner = load_runner(case.work)
    served = pathlib.Path(case.work, "replies.json")
    served.write_text(json.dumps(replies))
    case.calls = pathlib.Path(case.work, "calls.jsonl")
    env = mock.patch.dict(
        os.environ,
        {
            "WFC_CLAUDE_BIN": CLAUDE,
            "FAKE_CLAUDE_REPLIES": str(served),
            "FAKE_CLAUDE_LOG": str(case.calls),
        },
    )
    env.start()
    case.addCleanup(env.stop)


# #586
class ChildTimeout(unittest.TestCase):
    def setUp(self):
        serve_fake(self, [{"hang": HANG_S}])
        self.runner.TIMEOUT = TIMEOUT_S

    def test_a_child_outlasting_the_timeout_fails_open_and_keeps_its_partial_transcript(
        self,
    ):
        folder = pathlib.Path(self.runner.WORK, "runs/r1/W/c01")
        folder.mkdir(parents=True)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            ok = self.runner.run_child(folder, "prompt", "findings")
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


# #1024
class EffortAndReuse(unittest.TestCase):
    def setUp(self):
        serve_fake(self, [{"text": '{"findings": []}'}])
        self.folder = pathlib.Path(self.runner.WORK, "runs/r1/W/c01")
        self.folder.mkdir(parents=True)

    def run_on(self, model):
        with contextlib.redirect_stderr(io.StringIO()):
            return self.runner.run_child(self.folder, "p", "findings", model=model)

    def calls_made(self):
        return [json.loads(line) for line in self.calls.read_text().splitlines()]

    def test_a_child_runs_at_the_confined_effort_whatever_the_environment_says(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "max"}):
            self.assertTrue(self.run_on("claude-a"))
        (call,) = self.calls_made()
        self.assertEqual(call["args"][call["args"].index("--effort") + 1], "medium")
        self.assertIsNone(call["effortEnv"])
        stored = json.loads((self.folder / "result.json").read_text())
        self.assertEqual(stored["effort"], "medium")

    def test_a_stored_answer_is_reused_for_its_own_model_only(self):
        for model in ("claude-a", "claude-a", "claude-b"):
            self.assertTrue(self.run_on(model))
        models = [c["args"][c["args"].index("--model") + 1] for c in self.calls_made()]
        self.assertEqual(models, ["claude-a", "claude-b"])
        self.assertTrue(self.runner.is_stored(self.folder, "claude-b"))
        self.assertFalse(self.runner.is_stored(self.folder, "claude-a"))


# #693
class UsageLimit(unittest.TestCase):
    def setUp(self):
        serve_fake(self, [{"usageLimit": "You've hit your limit"}])

    def test_a_usage_limit_result_stops_the_run_without_a_second_attempt(self):
        folder = pathlib.Path(self.runner.WORK, "runs/r1/W/c01")
        folder.mkdir(parents=True)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
            ok = self.runner.run_child(folder, "prompt", "findings")
        self.assertFalse(ok)
        self.assertTrue(self.runner.STOP.is_set())
        self.assertEqual(len(self.calls.read_text().splitlines()), 1)
        self.assertIn("USAGE LIMIT: You've hit your limit", err.getvalue())
        self.assertFalse((folder / "result.json").exists())


REAL_LOOK = pathlib.Path(HERE, "fixtures/look-first/transcript.jsonl")
LIST = "## The look \n\n- Header: too small."
BRIEF, SHOT, RULE = "brief.md", "shots/shot-01.png", "rules/records.md"


def said(role, **block):
    return {"type": role, "message": {"role": role, "content": [block]}}


def wrote(text=LIST):
    return [said("assistant", type="text", text=text)]


def read(name, *, tool="Read", **result):
    use = {"id": name, "name": tool, "input": {"file_path": name}}
    done = {"tool_use_id": name, "content": "x"} | result
    return [
        said("assistant", type="tool_use", **use),
        said("user", type="tool_result", **done),
    ]


LOOKED = [*read(BRIEF), *read(SHOT), *wrote()]


# #941
class LookFirst(unittest.TestCase):
    def setUp(self):
        answer = '```json\n{"findings": []}\n```'
        looked = {"events": [*LOOKED, *read(RULE)], "text": answer}
        early = {"events": [*read(RULE), *LOOKED], "text": answer}
        serve_fake(self, [early, looked])
        self.folder = pathlib.Path(self.runner.WORK, "packet")
        for name in (BRIEF, "brief-tone.md", "parts.txt", SHOT):
            (self.folder / name).parent.mkdir(parents=True, exist_ok=True)
            (self.folder / name).write_text("x")

    def breaches(self, *events):
        return self.runner.look_first.order_breaches(events, self.folder)

    def run_critic(self, critic):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ok = self.runner.critic_job(1, critic, "c01", packet=self.folder)
        self.assertTrue(ok)
        return out.getvalue(), len(self.calls.read_text().splitlines())

    def test_a_list_written_after_the_look_and_before_the_rules_passes(self):
        self.assertEqual(self.breaches(*LOOKED, *read(RULE)), [])

    def test_a_rule_opened_before_the_list_is_named(self):
        early = ["opened records.md before writing its list"]
        self.assertEqual(self.breaches(*read(RULE), *LOOKED), early)

    def test_a_search_of_the_folder_before_the_list_is_named(self):
        self.assertEqual(len(self.breaches(*read(".", tool="Grep"), *LOOKED)), 1)

    def test_an_image_not_shown_before_the_list_is_named(self):
        unseen = ["wrote its list before seeing shot-01.png"]
        self.assertEqual(self.breaches(*read(BRIEF), *wrote(), *read(SHOT)), unseen)
        failed = read(SHOT, is_error=True)
        self.assertEqual(self.breaches(*read(BRIEF), *failed, *wrote()), unseen)

    def test_a_list_never_written_is_named(self):
        shown = [*read(BRIEF), *read(SHOT)]
        for words in ("I have my list.", "## The look\n\nLater.\n\n## Rules\n- a"):
            said = self.breaches(*shown, *wrote(words))
            self.assertEqual(said, ["never wrote its list"])

    def test_a_real_critics_transcript_reads_as_written(self):
        real = REAL_LOOK.read_text().splitlines()
        (self.folder / SHOT).rename(self.folder / "shots/shot-01.jpg")
        events = [json.loads(line) for line in real]
        self.assertEqual(self.breaches(*events), [])
        listed = next(i for i, line in enumerate(real) if "## The look" in line)
        late = events[:listed] + events[listed + 1 :] + [events[listed]]
        self.assertIn("opened records.md before writing its list", self.breaches(*late))

    def test_a_look_first_critic_that_opened_a_rule_early_is_run_again(self):
        out, calls = self.run_critic("WM")
        self.assertIn("opened records.md before writing its list", out)
        self.assertEqual(calls, 2)

    # #1014
    def test_a_gate_plant_critic_looks_first_and_gets_the_motion_sheets(self):
        sheets = self.folder.parent / "sheets"
        sheets.mkdir()
        for name in self.runner.SHEET_FILES:
            (sheets / name).write_text("x")
        cid = next(c for c, name in self.runner.NAME.items() if name == "r1-v5g")
        with (
            mock.patch.object(self.runner, "motion_sheet", return_value=sheets),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            self.runner.critic_job(1, "WE1", cid, packet=self.folder)
        self.assertIn("opened records.md before writing its list", out.getvalue())
        shots = pathlib.Path(self.runner.WORK, f"runs/r1/WE1/{cid}/shots")
        self.assertEqual(
            {f.name for f in shots.glob("sheet*")},
            {"sheet-desktop.png", "sheet-phone.png"},
        )

    # #1024
    def test_a_job_refills_its_folder_for_an_answer_of_another_model(self):
        self.run_critic("WB")
        (self.folder / self.runner.BRIEF.get("WB", BRIEF)).write_text("new")
        self.runner.MODEL = "claude-other"
        self.run_critic("WB")
        refilled = pathlib.Path(self.runner.WORK, "runs/r1/WB/c01", BRIEF)
        self.assertEqual(refilled.read_text(), "new")

    def test_only_a_look_first_critic_is_held_to_the_order(self):
        self.assertEqual(self.run_critic("WB")[1], 1)


# #941
class WholePrompts(unittest.TestCase):
    def test_a_whole_prompt_takes_no_shared_head(self):
        runner = load_runner(tempfile.gettempdir())
        page = next(iter(runner.CID))
        for critic in ("WM", "WB", "WV0", "TT1", "W"):
            prompt = runner.prompt_for(critic, page)
            self.assertEqual(prompt.count("You are a fresh design critic"), 1, critic)
            self.assertIn("reply with only one JSON object", prompt, critic)
            hides = critic != "WM"
            for words in ("Out of scope: scripts", "No change for the sake of change"):
                self.assertEqual(words in prompt, hides, critic)

    # #961
    def test_the_whole_page_critic_holds_no_reasons_and_is_told_of_none(self):
        work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        runner = load_runner(str(work))
        packet = work / "packet"
        (packet / "shots").mkdir(parents=True)
        for name in ("brief-tone.md", "parts.txt"):
            (packet / name).write_text("x")
        runner.fill(work / "run", "WM", packet)
        self.assertEqual(
            {f.name for f in (work / "run/rules").iterdir()},
            {
                "records.md",
                "house-principles.md",
                "first-visit-trust.md",
                "tone.md",
                "lenses.md",
            },
        )
        prompt = runner.prompt_for("WM", next(iter(runner.CID)))
        self.assertNotIn("sections.md", prompt)

    # #1014
    def test_only_a_gate_plant_critic_on_a_moving_page_is_told_of_motion_sheets(self):
        runner = load_runner(tempfile.gettempdir())
        for critic, page, told in (
            ("WE0", "r1-v5g", True),
            ("WE1", "r1-v5g", True),
            ("WE1", "plot-g", False),
            ("WM", "r1-v5g", False),
        ):
            prompt = runner.prompt_for(critic, page)
            self.assertEqual("sheet-phone.png" in prompt, told, (critic, page))

    def test_only_the_critic_with_the_gate_pass_holds_its_questions(self):
        work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        runner = load_runner(str(work))
        packet = work / "packet"
        (packet / "shots").mkdir(parents=True)
        for name in ("brief-tone.md", "parts.txt"):
            (packet / name).write_text("x")
        for critic, held in (("WE0", False), ("WE1", True)):
            runner.fill(work / critic, critic, packet)
            questions = work / critic / "rules/gate-questions.md"
            self.assertEqual(questions.exists(), held)
            prompt = runner.prompt_for(critic, "plot-g")
            self.assertEqual("gate-questions.md" in prompt, held)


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
                "answers",
                valid=lambda parsed: ["c01 vault.filter-bar: absent"],
            )
        self.assertFalse(ok)
        for n in (1, 2):
            self.assertEqual((folder / f"transcript-{n}.jsonl").read_text(), REPLY)
        self.assertFalse((folder / "result.json").exists())


class Render(unittest.TestCase):
    def setUp(self):
        self.work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.work)
        self.runner = load_runner(str(self.work))
        self.ran = []

    def fake_script(self, script, *args):
        self.ran.append((pathlib.Path(script).name, *map(str, args)))
        if self.ran[-1][0] != "page-slices.py":
            return
        out = pathlib.Path(args[-1])
        out.mkdir()
        for f in ("shown.png", "held.png"):
            (out / f).write_text(f)
        devices = [
            {"device": d, "show": ["shown.png"], "sheets": 1}
            for d in self.runner.DEVICES
        ]
        (out / "slices.json").write_text(json.dumps({"devices": devices}))

    def render(self, packet):
        with mock.patch.object(self.runner, "run_script", self.fake_script):
            self.runner.render(self.work, packet, parts=False)

    def test_a_critic_gets_only_the_images_the_slices_say_to_show(self):
        self.render(self.work / "p")
        shots = [f.name for f in (self.work / "p/shots").iterdir()]
        self.assertEqual(shots, ["shown.png"])

    def test_a_packet_shot_another_way_is_shot_again(self):
        packet = self.work / "p"
        (packet / "shots").mkdir(parents=True)
        (packet / "shots/desktop-01.png").touch()
        (packet / "overview.png").touch()
        self.render(packet)
        self.assertEqual([f.name for f in (packet / "shots").iterdir()], ["shown.png"])
        self.ran.clear()
        self.render(packet)
        self.assertEqual(self.ran, [])

    def test_a_script_that_fails_is_named_with_its_own_words(self):
        script = self.work / "bad.py"
        script.write_text("import sys; sys.exit('no page here')")
        with self.assertRaisesRegex(RuntimeError, "bad.py exited 1: no page here"):
            self.runner.run_script(script)

    def test_a_motion_sheet_never_names_the_kit_to_the_critic(self):
        with mock.patch.object(self.runner, "run_script", self.fake_script):
            self.runner.motion_sheet("r2-v7g")
        page = self.ran[0][1]
        self.assertNotIn("planted", page)
        self.assertNotIn("r2-v7g", page)


class PartsOf(unittest.TestCase):
    def test_a_page_that_cannot_be_mapped_is_named_with_the_scripts_own_words(self):
        work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        runner = load_runner(str(work))
        with self.assertRaisesRegex(RuntimeError, r"exit \d+ on .*none\.html: \S"):
            runner.parts_of(work / "none.html", work)

    def test_a_map_with_text_not_judged_is_still_read(self):  # #1076
        work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        runner = load_runner(str(work))

        def mapped(argv, **_):
            if "--out" in argv:
                (work / "pm").mkdir()
                (work / "pm/parts.json").write_text("{}")
            return subprocess.CompletedProcess(argv, 6, "", "")

        with mock.patch.object(runner.subprocess, "run", mapped):
            runner.parts_of(work / "p.html", work)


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
ANSWERING = """
import json, pathlib, sys
gate = pathlib.Path(sys.argv[1]) / "gate"
name, = json.loads((gate / "plain-round.json").read_text())["candidates"]
said = {"answers": {name: {"by": pathlib.Path(sys.argv[1]).name}}, "clashes": []}
(gate / f"critic-a-{sys.argv[3]}.json").write_text(json.dumps(said))
"""
FILLING = """
import importlib.util, pathlib, sys
sys.path.insert(0, ".")
# #1029
spec = importlib.util.spec_from_file_location("gate_critics", "gate-critics.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
folder = pathlib.Path(sys.argv[1])
told = g.read_round(folder)
inputs = g.read_inputs(folder, told)
asked = g.entries_of((folder / "gate/look-3.txt").read_text())
left = g.by_hand(asked, {}, [])
assert sorted(asked[q].split()[1].rstrip(":") for q in left) == [
    "vault.child-indent", "vault.display-step", "vault.grid-across-pages",
    "vault.grid-coarseness", "vault.heading-numbering", "vault.link-hue",
    "vault.link-span", "vault.list-style-kept", "vault.marquee"]
asked = {q: e for q, e in asked.items() if q not in left}
assert asked
work = folder / "work"
g.fill(folder, told, inputs, work, group=list(told["candidates"]), asked=asked, end="-3")
print(*(f.relative_to(work) for f in work.rglob("*")))
"""
LEAVING = """
(gate / f"hand-{sys.argv[3]}.txt").write_text("9. vault.sign-in: driven?")
"""

ALL_LEFT = """
import pathlib, shutil, sys
gate = pathlib.Path(sys.argv[1]) / "gate"
shutil.copy(gate / f"look-{sys.argv[3]}.txt", gate / f"hand-{sys.argv[3]}.txt")
"""


def load_plants(work):
    with mock.patch.dict(os.environ, {"KIT_WORK": work}):
        # #1029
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

    def slice_packet(self, name, desktop, phone):
        folder = pathlib.Path(self.work, "packets", name, "slices")
        folder.mkdir(parents=True)
        devices = [
            {
                "device": d,
                "slices": [{}] * n,
                "show": [f"{d}.png"],
                "sheets": n,
            }
            for d, n in zip(self.runner.DEVICES, (desktop, phone), strict=True)
        ]
        (folder / "slices.json").write_text(json.dumps({"devices": devices}))

    def make_packet(self, name):
        packet = pathlib.Path(self.work, "packets", name)
        self.slice_packet(name, 7, 12)
        for d in self.runner.DEVICES:
            (packet / f"slices/{d}.png").write_text("x")
        for f in ("pm/key.txt", *(f"sheet/{f}" for f in self.runner.SHEET_FILES)):
            (packet / f).parent.mkdir(parents=True, exist_ok=True)
            (packet / f).write_text("x")

    def round_of(self, load, *names, n=3):
        for name in names:
            self.make_packet(name)
        group = [self.runner.CID[name] for name in names]
        folder, called = self.runner.round_folder(1, load, n, group, critic="a")
        given = json.loads((folder / "gate/gate-round.json").read_text())
        return folder, [called[c] for c in group], given

    def test_a_moving_page_brings_its_motion_sheets_and_a_still_one_none(self):
        folder, (moving,), _ = self.round_of("M-new", "r2-v7g", n=4)
        self.assertTrue((folder / moving / "sheet/sheet-desktop.png").exists())
        folder, (still,), _ = self.round_of("B1-new", "manta-rank-g", n=3)
        self.assertFalse((folder / still / "sheet").exists())

    # #1024
    def test_a_round_folder_another_model_answered_in_is_built_afresh(self):
        folder, _, _ = self.round_of("B1-new", "manta-rank-g")
        answer = folder / "gate/critic-a-3.json"
        answer.write_text("{}")
        group = [self.runner.CID["manta-rank-g"]]
        self.runner.round_folder(1, "B1-new", 3, group, critic="a")
        self.assertTrue(answer.exists(), "the same model's answers are kept")
        self.runner.MODEL = "claude-other"
        self.runner.round_folder(1, "B1-new", 3, group, critic="a")
        self.assertFalse(answer.exists())

    def test_a_rounds_file_holds_every_field_the_gate_critics_read_928(self):
        _, _, given = self.round_of("B1-new", "manta-rank-g")
        script = pathlib.Path(SCRIPT).resolve().parents[3] / "gate-critics.py"
        with mock.patch.object(sys, "path", [str(script.parent), *sys.path]):
            gate_critics = siblings.load(str(script.parent), script.name)
        self.assertLessEqual(set(gate_critics.FIELDS), set(given))

    def test_a_rounds_brief_says_what_each_candidate_is_and_names_no_plant(self):
        folder, names, _ = self.round_of("B1-new", "manta-rank-g", "manta-home-p")
        brief = (folder / "gate/brief.md").read_text()
        self.assertIn(f"`{names[0]}`: MantaHostels, How we rank", brief)
        self.assertIn(f"`{names[1]}`: MantaHostels, the homepage", brief)
        self.assertNotIn("rank-g", brief)
        self.assertNotIn("# Dispatch", brief)
        self.assertIn("design system", (folder / "gate/rules.md").read_text())

    def test_a_rounds_stand_ins_reach_the_critics_as_their_own_file(self):
        folder, _, _ = self.round_of("B1-new", "r2-v7g")
        told = json.loads((folder / "gate/plain-round.json").read_text())
        self.assertEqual(len(told["stand_ins"]), 1)
        self.assertIn("Placeholder", told["stand_ins"][0])

    def gate(self, script):
        self.make_packet("r2-v7g")
        pathlib.Path(self.work, "canary.json").write_text("{}")
        vault = pathlib.Path(self.work, "vault")
        vault.mkdir()
        (vault / "gate-critics.py").write_text(script)
        group = [self.runner.CID["r2-v7g"]]
        with (
            mock.patch.object(self.runner, "VAULT", vault),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            ok = self.runner.gate_job(1, "B1-new", 3, group=group)
        folders = [
            self.runner.gate_folder(1, "B1-new", 3, critic=c, group=group)
            for c in self.runner.GATE_CRITICS
        ]
        return ok, group[0], folders, out.getvalue()

    def test_each_critics_answers_are_filed_under_the_kits_own_ids(self):
        ok, cid, folders, _ = self.gate(ANSWERING)
        self.assertTrue(ok)
        for letter, folder in zip("abc", folders, strict=True):
            said = json.loads((folder / "result.json").read_text())["parsed"]
            self.assertEqual(said["answers"], {cid: {"by": letter}})
            self.assertTrue((folder / "look.txt").exists())
            self.assertTrue(self.runner.is_stored(folder, self.runner.MODEL))

    def test_a_question_left_to_a_subagent_is_named_and_the_rest_filed(self):
        ok, cid, folders, out = self.gate(ANSWERING + LEAVING)
        self.assertTrue(ok)
        self.assertIn("need the page driven: vault.sign-in;", out)
        for letter, folder in zip("abc", folders, strict=True):
            said = json.loads((folder / "result.json").read_text())["parsed"]
            self.assertEqual(said["answers"], {cid: {"by": letter}})
            self.assertEqual(said["by_hand"], ["vault.sign-in"])

    def test_a_pass_with_every_question_left_files_no_answer(self):
        ok, cid, folders, _ = self.gate(ALL_LEFT)
        self.assertTrue(ok)
        said = json.loads((folders[0] / "result.json").read_text())["parsed"]
        self.assertEqual(said["answers"], {cid: {}})

    def test_a_usage_limit_in_one_dispatch_stops_the_run(self):
        ok, _, _, out = self.gate("print('USAGE LIMIT: resets 5pm'); exit(1)\n")
        self.assertFalse(ok)
        self.assertIn("resets 5pm", out)
        self.assertTrue(self.runner.STOP.is_set())

    def test_the_rounds_script_takes_the_round_folder_as_written(self):
        folder, (name,), _ = self.round_of("B1-new", "manta-rank-g", n=3)
        (folder / name / "facts-3").mkdir()
        for fact in ("markup.txt", "states-1.png"):
            (folder / name / "facts-3" / fact).write_text("x")
        out = subprocess.run(
            [sys.executable, "-c", FILLING, str(folder)],
            capture_output=True,
            text=True,
            cwd=self.runner.VAULT,
            env={**os.environ, "PLAIN_CRITIC_WORK": self.work},
            check=False,
        )
        self.assertEqual(out.stderr, "")
        self.assertIn("project-rules.md", out.stdout)
        self.assertIn(f"{name}/shots", out.stdout)

    def test_a_refused_dispatch_says_why_and_files_nothing(self):
        ok, _, folders, out = self.gate("import sys\nsys.exit('no canary')\n")
        self.assertFalse(ok)
        self.assertIn("no canary", out)
        self.assertFalse((folders[0] / "result.json").exists())

    def test_a_moving_pages_motion_sheets_count_toward_its_dispatch(self):
        self.slice_packet("r2-v7g", 7, 12)
        self.slice_packet("manta-rank-g", 3, 4)
        moving, still = (self.runner.CID[n] for n in ("r2-v7g", "manta-rank-g"))
        self.assertEqual(self.runner.sheets_of(moving), 19)
        self.assertEqual(self.runner.sheets_of(moving, True), 21)
        self.assertEqual(self.runner.sheets_of(still, True), 7)

    def test_a_load_for_every_page_gives_a_still_page_no_motion_sheet(self):
        self.assertTrue(self.runner.suits("B1-new", "manta-rank-g"))
        moving, still = (self.runner.CID[n] for n in ("r2-v7g", "manta-rank-g"))
        self.assertTrue(self.runner.moves("B1-new", moving))
        self.assertFalse(self.runner.moves("B1-new", still))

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
