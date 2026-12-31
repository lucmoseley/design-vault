import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock

VAULT = pathlib.Path(__file__).resolve().parent.parent
CLAUDE = VAULT / "test/claude-fake.js"
RULES = VAULT / "plugin/skills/design-critique/rules"
VERSION = "2.1.358 (Claude Code)"
NAME = "v1-arches"
WORK = pathlib.Path(tempfile.mkdtemp())
sys.path.insert(0, str(VAULT))

with mock.patch.dict(os.environ, {"PLAIN_CRITIC_WORK": str(WORK)}):
    spec = importlib.util.spec_from_file_location(
        "gate_critics", VAULT / "gate-critics.py"
    )
    gate_critics = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate_critics)
    import gate_inputs
    import gate_needs

READER = "claude-sonnet-5-6"


def tearDownModule():
    shutil.rmtree(WORK)


PLAIN = {
    "project": "mmm-infra",
    "ticket": "lucmoseley/mmm-infra#9",
    "round": 2,
    "asset": "web-surface",
    "model": "claude-opus-5-6",
    "brief": "A bridge engineer's site.",
    "stand_ins": ["the hero photo is borrowed"],
    "report": "https://example.com/r2/whole-page.md",
    "candidates": {NAME: [f"{NAME}/shots/art.png"]},
}
GIVEN = {
    "brief": "brief.md",
    "brief_delta": None,
    "motion_kinds": None,
    "copy_bans": None,
    "project_rules": ["rules.md"],
    "examples": "examples.txt",
    "pages": {NAME: "page.html"},
    "not_made": {},
    "by_hand": [],
    "date": None,
}
LOOK = """1. manta.cue: is colour never the only cue?
   Applies to: every candidate
2. vault.focus-colour (one-step-up): is the focus shown?
   Applies to: every candidate
"""
SIGN_IN = """3. vault.sign-in: can it be signed in to?
   Applies to: a page with a sign-in
"""
PARTS = """4. vault.affordance: does each part look as it acts?
   Applies to: every candidate
"""
DEALT = '1. The founder rejected: "too loud" — a\n2. The founder kept: "calm" — b\n'
YES = {"answer": "Yes", "evidence": "the header, every window"}
PAIR = {"manta.cue": YES, "vault.focus-colour": YES}


def said(answers, clashes=()):
    reply = {"answers": answers, "clashes": list(clashes)}
    return {"text": f"```json\n{json.dumps(reply)}\n```"}


class Round(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = pathlib.Path(self.tmp.name) / "r2"
        self.counts = dict.fromkeys(gate_needs.BY_HAND_WHERE_COUNTED.values(), 0)
        self.states = True
        self.dates = []
        self.write("gate/plain-round.json", PLAIN)
        self.write("gate/gate-round.json", GIVEN)
        self.write("gate/look-1.txt", LOOK)
        self.write("brief.md", "the brief")
        self.write("rules.md", "the scale")
        self.write("examples.txt", DEALT)
        self.write("page.html", "<p>page</p>")
        self.write(f"{NAME}/shots/art.png", "art")

    def write(self, name, data):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def read(self, name):
        return json.loads((self.folder / name).read_text())

    def facts(self, folder, name, page, end, *, date=None):
        self.dates.append(date)
        self.write(f"{name}/facts{end}/markup.txt", "Tables: none")
        if self.states:
            self.write(f"{name}/facts{end}/states-1.png", "states")
        return self.counts

    def call(self, *replies, code=0, args=("--pass", "1")):
        canary = {"held": True, "claude_code": VERSION.split()[0]}
        (WORK / "canary.json").write_text(json.dumps(canary))
        self.log = pathlib.Path(self.tmp.name) / "calls.jsonl"
        self.log.unlink(missing_ok=True)
        replying = pathlib.Path(self.tmp.name) / "replies.json"
        replying.write_text(json.dumps(replies))
        env = {
            "WFC_CLAUDE_BIN": str(CLAUDE),
            "FAKE_CLAUDE_VERSION": VERSION,
            "FAKE_CLAUDE_REPLIES": str(replying),
            "FAKE_CLAUDE_LOG": str(self.log),
        }
        out = io.StringIO()
        with (
            mock.patch.dict(os.environ, env),
            mock.patch.object(gate_critics, "make_facts", self.facts),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(out),
        ):
            got = gate_critics.main([str(self.folder), *args])
        self.assertEqual(got, code, out.getvalue())
        return out.getvalue()

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]


class Refused(Round):
    def test_no_child_runs_where_a_questions_input_is_missing(self):
        self.states = False
        told = self.call(said({NAME: PAIR}), code=1)
        self.assertIn(
            f"no critic was run: {NAME}: vault.focus-colour needs facts/states-*.png",
            told,
        )
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.folder / "gate/critic-a-1.json").exists())

    def test_an_input_said_not_to_be_made_is_told_to_the_critic_instead(self):
        why = {NAME: {"vault.focus-colour": "no control on the page"}}
        self.write("gate/gate-round.json", GIVEN | {"not_made": why})
        self.call(said({NAME: PAIR}))
        told = pathlib.Path(self.calls()[0]["cwd"]) / NAME / "not-made.txt"
        self.assertEqual(
            told.read_text(), "- vault.focus-colour: no control on the page\n"
        )
        self.assertFalse((told.parent / "facts").exists())

    def test_a_round_file_missing_a_field_or_naming_no_such_file_is_refused(self):
        part = {k: v for k, v in GIVEN.items() if k != "copy_bans"}
        self.write("gate/gate-round.json", part)
        self.assertIn("has no copy_bans", self.call(said({}), code=1))
        self.write("gate/gate-round.json", GIVEN | {"copy_bans": "gone.md"})
        self.assertIn("gone.md is missing", self.call(said({}), code=1))
        self.assertEqual(self.calls(), [])

    def test_a_reply_missing_a_question_a_part_or_its_evidence_is_refused(self):
        bare = PAIR | {"vault.focus-colour": {"answer": "yes", "evidence": " "}}
        self.write("gate/look-1.txt", LOOK + PARTS)
        self.write(f"{NAME}/parts/key.txt", "p1 p2")
        self.write(f"{NAME}/parts/key-desktop.png", "key")
        self.write(f"{NAME}/parts/parts.json", {"parts": [{"id": "p1"}, {"id": "p2"}]})
        one = {"parts": {"p1": YES}, "unlisted": []}
        full = bare | {"vault.affordance": one}
        full["vault.affordance"]["unlisted"] = "badge"
        clashes = [
            {"candidate": None, "quotes": ["one"]},
            {"candidate": "v9-gone", "quotes": ["one", "two"]},
            {"quotes": ["one", "two"]},
            {"candidate": NAME, "quotes": ["one", "two"]},
        ]
        told = self.call(said({NAME: full}), code=1)
        for fault in (
            "vault.focus-colour'",
            "vault.affordance p2'",
            "unlisted is not a list",
        ):
            self.assertIn(fault, told)
        self.assertNotIn("vault.affordance p1'", told)
        self.write("gate/look-1.txt", LOOK)
        told = self.call(said({NAME: PAIR}, clashes), code=1)
        self.assertIn("['clash 1', 'clash 2', 'clash 3']", told)
        two = {"answer": "yes", "evidence": "one\ntwo"}
        told = self.call(said({NAME: PAIR | {"manta.cue": two}}), code=1)
        self.assertIn("critic a failed", told)

    def test_a_projects_own_question_needs_its_rules(self):
        self.write("gate/look-1.txt", "7. mmm-infra.task-first: is the task first?\n")
        self.write("gate/gate-round.json", GIVEN | {"project_rules": []})
        told = self.call(said({}), code=1)
        self.assertIn("mmm-infra.task-first needs project-rules.md", told)

    def test_the_facts_are_made_on_the_rounds_date_928(self):
        self.write("gate/gate-round.json", GIVEN | {"date": "2026-12-20"})
        self.call(said({NAME: PAIR}))
        self.assertEqual(self.dates, ["2026-12-20"])

    def test_a_page_the_facts_script_cannot_read_stops_the_run(self):
        self.write("gate/gate-round.json", GIVEN | {"pages": {NAME: "gone.html"}})
        self.facts = gate_inputs.make_facts
        told = self.call(said({NAME: PAIR}), code=1)
        self.assertIn(f"{NAME}: critic-facts.py exited 2", told)
        self.assertIn("gone.html", told)
        self.assertEqual(self.calls(), [])


class Run(Round):
    def test_an_empty_deal_gives_the_critic_no_examples_file(self):
        self.write("examples.txt", "")
        self.call(said({NAME: PAIR}))
        folder = pathlib.Path(self.calls()[0]["cwd"])
        self.assertFalse((folder / "examples.md").exists())

    def test_one_critic_gets_what_its_questions_need_and_the_examples_as_dealt(
        self,
    ):
        self.call(said({NAME: PAIR}))
        folders = [pathlib.Path(c["cwd"]) for c in self.calls()]
        self.assertEqual(len(folders), 1)
        given = {
            str(p.relative_to(folders[0])) for p in folders[0].rglob("*") if p.is_file()
        }
        self.assertEqual(
            given - {"transcript.jsonl", "result.json"},
            {
                "look.txt",
                "brief.md",
                "stand-ins.md",
                "examples.md",
                "project-rules.md",
                f"{NAME}/shots/01-art.png",
                f"{NAME}/facts/states-1.png",
                f"{NAME}/facts/markup.txt",
            },
        )
        self.assertEqual((folders[0] / "examples.md").read_text(), DEALT)
        for flag in ("--restricted", "--safe-mode", "--strict-mcp-config"):
            self.assertIn(flag, self.calls()[0]["args"])
        got = self.read("gate/critic-a-1.json")
        self.assertEqual(got["answers"][NAME]["manta.cue"]["answer"], "yes")

    def test_a_question_needing_the_page_driven_goes_to_a_hand_list(self):
        self.counts["passwords"] = 1
        self.write("gate/look-1.txt", LOOK + SIGN_IN)
        self.assertIn("vault.sign-in", self.call(said({NAME: PAIR})))
        asked = pathlib.Path(self.calls()[0]["cwd"]) / "look.txt"
        self.assertNotIn("vault.sign-in", asked.read_text())
        self.assertEqual((self.folder / "gate/hand-1.txt").read_text(), SIGN_IN)

    def test_a_question_to_hand_stays_confined_where_no_page_has_the_part(self):
        self.write("gate/look-1.txt", LOOK + SIGN_IN)
        self.call(said({NAME: PAIR | {"vault.sign-in": YES}}))
        self.assertFalse((self.folder / "gate/hand-1.txt").exists())
        self.assertIn(
            "vault.sign-in", self.read("gate/critic-a-1.json")["answers"][NAME]
        )

    def test_a_critic_already_written_is_not_run_again(self):
        self.call(said({NAME: PAIR}))
        shutil.rmtree(WORK / "runs")
        self.call(said({NAME: PAIR}))
        self.assertEqual(self.calls(), [])

    def test_a_motion_with_no_still_images_reaches_its_critic_as_frames(self):
        self.write("gate/look-1.txt", "1. manta.cue: is there a second cue?\n")
        self.write(f"{NAME}/sheet/sheet-desktop.png", "frames")
        listed = {NAME: [f"{NAME}/sheet/sheet-desktop.png"]}
        told = PLAIN | {"asset": "motion", "candidates": listed, "ticket": "motion"}
        self.write("gate/plain-round.json", told)
        self.call(said({NAME: {"manta.cue": YES}}))
        work = pathlib.Path(self.calls()[0]["cwd"]) / NAME
        self.assertTrue((work / "motion/sheet-desktop.png").exists())

    def test_the_frames_reach_a_projects_own_question_beside_stills(self):
        self.write(f"{NAME}/sheet/sheet-desktop.png", "frames")
        for look, answers, given in (
            (LOOK, PAIR, True),
            (
                "1. vault.focus-colour: is the focus shown?\n",
                {"vault.focus-colour": YES},
                False,
            ),
        ):
            self.write("gate/look-1.txt", look)
            self.call(said({NAME: answers}))
            work = pathlib.Path(self.calls()[0]["cwd"]) / NAME
            self.assertEqual((work / "motion/sheet-desktop.png").exists(), given)
            (self.folder / "gate/critic-a-1.json").unlink()

    def test_the_reduced_versions_slices_reach_no_gate_critic(self):
        self.write(f"{NAME}/slices-reduced/slice-1.png", "still")
        shown = {"devices": [{"show": ["slice-1.png"], "sheets": 40}]}
        self.write(f"{NAME}/slices-reduced/slices.json", shown)
        listed = {NAME: [f"{NAME}/shots/art.png", f"{NAME}/slices-reduced/slices.json"]}
        self.write("gate/plain-round.json", PLAIN | {"candidates": listed})
        self.call(said({NAME: PAIR}))
        work = pathlib.Path(self.calls()[0]["cwd"]) / NAME
        self.assertEqual([p.name for p in (work / "shots").iterdir()], ["01-art.png"])
        self.assertEqual(gate_critics.sheets_of(self.folder, NAME, listed[NAME]), 1)
        self.write(f"{NAME}/parts/key-desktop-opened-1.png", "key")
        keys = {"parts/key.txt", "parts/key-*.png"}
        self.assertEqual(gate_critics.sheets_of(self.folder, NAME, listed[NAME]), 1)
        self.assertEqual(
            gate_critics.sheets_of(self.folder, NAME, listed[NAME], keys), 2
        )

    def test_a_question_undeclared_or_named_by_hand_goes_to_the_hand_list(self):
        self.write("gate/look-1.txt", LOOK + "6. vault.load (script owed): quick?\n")
        self.write("gate/gate-round.json", GIVEN | {"by_hand": ["manta.cue"]})
        self.call(said({NAME: {"vault.focus-colour": YES}}))
        hand = (self.folder / "gate/hand-1.txt").read_text()
        self.assertIn("vault.load", hand)
        self.assertIn("manta.cue", hand)

    def test_candidates_split_at_six_and_at_thirty_sheets(self):
        for counts, sizes in (([1] * 7, [6, 1]), ([20, 10, 1], [2, 1])):
            listed = {
                f"v{n}-x": [f"v{n}-x/shots/{k}.png" for k in range(count)]
                for n, count in enumerate(counts, 1)
            }
            for image in sum(listed.values(), []):
                self.write(image, "art")
            told = PLAIN | {"candidates": listed, "ticket": f"split {sizes}"}
            self.write("gate/plain-round.json", told)
            pages = dict.fromkeys(listed, "page.html")
            self.write("gate/gate-round.json", GIVEN | {"pages": pages})
            names, first = list(listed), sizes[0]
            groups = (names[:first], names[first:])
            self.call(*(said(dict.fromkeys(g, PAIR)) for g in groups))
            self.assertEqual(len(self.calls()), 2)
            answers = self.read("gate/critic-a-1.json")["answers"]
            self.assertEqual(sorted(answers), sorted(names))
            (self.folder / "gate/critic-a-1.json").unlink()


FAULT = f"{NAME}:manta.cue"
SCRIPTED = f"{NAME}:vault.clip"
RECHECK = ("--recheck", "1", "--fault", FAULT, "--fault", SCRIPTED)
GONE = {"manta.cue": YES, "others": YES}


def mended(answers):
    return {"text": f"```json\n{json.dumps({'answers': answers})}\n```"}


class Recheck(Round):
    def setUp(self):
        super().setUp()
        self.write("gate/look.txt", LOOK)
        self.answered("pass")
        self.write(f"{NAME}/before-1/shots/art.png", "old art")
        self.facts(self.folder, NAME, "page.html", "")
        self.facts(self.folder, f"{NAME}/before-1", "page.html", "")

    def answered(self, clip):
        now = {"vault.clip": {"answer": clip, "evidence": "seen"}}
        self.write("gate/answered.json", {"answers": {NAME: now}})

    def recheck(self, *replies, code=0, args=RECHECK):
        return self.call(*replies, code=code, args=args)

    def test_three_critics_get_both_renders_and_each_writes_its_file(self):
        self.recheck(*[mended({NAME: GONE})] * 3)
        self.assertEqual(len(self.calls()), 3)
        prompt = self.calls()[0]["prompt"]
        self.assertIn('"answers": {"v1-arches": {"manta.cue"', prompt)
        work = pathlib.Path(self.calls()[0]["cwd"])
        self.assertEqual(
            (work / f"before/{NAME}/shots/01-art.png").read_text(), "old art"
        )
        self.assertEqual((work / f"after/{NAME}/shots/01-art.png").read_text(), "art")
        self.assertEqual(
            (work / "faults.txt").read_text(),
            f"- {NAME} {LOOK.split('2. ')[0].splitlines()[0]}\n"
            "   Applies to: every candidate\n",
        )
        for letter in "abc":
            got = self.read(f"gate/recheck-1-{letter}.json")
            self.assertEqual(got["answers"][NAME]["others"]["answer"], "yes")

    def test_a_script_fault_is_asked_only_where_it_cannot_be_measured(self):
        self.answered("cannot measure")
        self.write("gate/look.txt", LOOK + "3. vault.clip: is it whole?\n")
        self.recheck(*[mended({NAME: GONE | {"vault.clip": YES}})] * 3)
        got = self.read("gate/recheck-1-a.json")["answers"][NAME]
        self.assertEqual(got["vault.clip"]["answer"], "yes")

    def test_a_measured_script_fault_is_not_asked_though_it_is_listed(self):
        self.write("gate/look.txt", LOOK + "3. vault.clip: is it whole?\n")
        self.recheck(*[mended({NAME: GONE})] * 3)
        self.assertTrue((self.folder / "gate/recheck-1-c.json").exists())

    def test_a_round_cut_into_passes_gives_every_passs_questions_and_facts(self):
        (self.folder / "gate/look.txt").unlink()
        first, second = LOOK.split("2. ")
        self.write("gate/look-1.txt", first)
        self.write("gate/look-2.txt", "2. " + second)
        for name in (NAME, f"{NAME}/before-1"):
            shutil.rmtree(self.folder / name / "facts")
            self.facts(self.folder, name, "page.html", "-2")
        self.recheck(*[mended({NAME: GONE})] * 3)
        work = pathlib.Path(self.calls()[0]["cwd"])
        self.assertIn("vault.focus-colour", (work / "look.txt").read_text())
        self.assertTrue((work / f"after/{NAME}/facts/markup.txt").exists())

    def test_a_shot_the_fix_added_has_no_before(self):
        self.write(f"{NAME}/shots/menu.png", "menu")
        listed = [f"{NAME}/shots/art.png", f"{NAME}/shots/menu.png"]
        self.write("gate/plain-round.json", PLAIN | {"candidates": {NAME: listed}})
        self.recheck(*[mended({NAME: GONE})] * 3)
        work = pathlib.Path(self.calls()[0]["cwd"])
        self.assertEqual(len(list((work / f"before/{NAME}/shots").iterdir())), 1)
        self.assertEqual(len(list((work / f"after/{NAME}/shots").iterdir())), 2)
        self.assertIn("menu.png", (work / "before-gaps.txt").read_text())

    def test_a_fault_needing_the_page_driven_is_left_to_subagents(self):
        self.write("gate/hand.txt", LOOK.split("2. ")[0])
        out = self.recheck(*[mended({NAME: {"others": YES}})] * 3)
        self.assertIn("subagents", out)
        hand = (self.folder / "gate/hand-recheck-1.txt").read_text()
        self.assertIn(f"{NAME} 1. manta.cue", hand)

    def test_the_answered_file_gate_js_takes_is_read(self):
        fixture = VAULT / "test/fixtures/gate/recheck/answered.json"
        (self.folder / "gate/answered.json").write_bytes(fixture.read_bytes())
        self.write("gate/look.txt", LOOK + "3. vault.focus: is it ringed?\n")
        args = ("--recheck", "1", "--fault", f"{NAME}:vault.focus")
        self.recheck(
            *[mended({NAME: {"others": YES, "vault.focus": YES}})] * 3, args=args
        )
        got = self.read("gate/recheck-1-a.json")["answers"][NAME]
        self.assertIn("vault.focus", got)

    def test_a_fault_the_fix_made_unmeasurable_is_asked_though_unlisted(self):
        self.answered("Cannot measure")
        self.recheck(*[mended({NAME: GONE | {"vault.clip": YES}})] * 3)
        work = pathlib.Path(self.calls()[0]["cwd"])
        self.assertIn(f"- {NAME} vault.clip", (work / "faults.txt").read_text())

    def test_what_before_lacks_is_printed_and_told_to_the_critics(self):
        shutil.rmtree(self.folder / NAME / "before-1/facts")
        out = self.recheck(*[mended({NAME: GONE})] * 3)
        self.assertIn("v1-arches: vault.focus-colour needs facts/markup.txt", out)
        work = pathlib.Path(self.calls()[0]["cwd"])
        self.assertIn("facts/markup.txt", (work / "before-gaps.txt").read_text())

    def test_the_two_forms_flags_are_not_mixed(self):
        for args in (("--fault", FAULT), (*RECHECK, "--pass", "1")):
            with self.assertRaises(SystemExit):
                self.recheck(args=args)

    def test_a_reply_missing_an_owed_answer_writes_no_file(self):
        short = mended({NAME: {"others": YES}})
        self.assertIn("failed", self.recheck(*[short] * 6, code=1))
        self.assertEqual(list(self.folder.glob("gate/recheck-*")), [])

    def test_only_the_missing_files_are_asked_again_and_again_names_its_own(self):
        for letter in "ab":
            self.write(f"gate/recheck-1-{letter}.json", {})
        self.recheck(mended({NAME: GONE}))
        self.assertEqual(len(self.calls()), 1)
        self.recheck(*[mended({NAME: GONE})] * 3, args=(*RECHECK, "--again"))
        self.assertTrue((self.folder / "gate/recheck-1-again-c.json").exists())

    def test_a_missing_render_stops_the_run_unless_its_question_is_driven(self):
        shutil.rmtree(self.folder / NAME / "facts")
        self.assertIn("facts/markup.txt", self.recheck(code=1))
        self.write("gate/hand.txt", "2. " + LOOK.split("2. ")[1])
        self.recheck(*[mended({NAME: GONE})] * 3)

    def test_no_child_runs_without_before_renders_a_known_fault_or_a_note(self):
        parts = ("--recheck", "1", "--fault", f"{NAME}:vault.affordance")
        self.assertIn("--note", self.recheck(code=1, args=parts))
        noted = (*RECHECK, "--note", "none.md")
        self.assertIn("missing", self.recheck(code=1, args=noted))
        unknown = ("--recheck", "1", "--fault", f"{NAME}:vault.none")
        self.assertIn("no list", self.recheck(code=1, args=unknown))
        shutil.rmtree(self.folder / NAME / "before-1")
        self.assertIn("no image", self.recheck(code=1))
        self.assertEqual(self.calls(), [])


def named_reply(*answers):
    seen = {"one": "what one shows", "two": "what two shows"}
    ids = {f"F{n}": seen | {"answer": a} for n, a in enumerate(answers, 1)}
    return mended(ids)


NAMED_FAULT = {
    "candidate": NAME,
    "id": "tight",
    "fault": "The page is cramped.",
    "where": "between the cards",
    "before": "r1/v3-water",
    "opposite": "The spacing is too wide.",
}
STILL = named_reply("both_equal", "neither")
FIXED_FIRST = named_reply("one_only", "neither")
FIXED_SECOND = named_reply("two_only", "neither")


class Named(Round):
    def setUp(self):
        super().setUp()
        self.write("r1/v3-water/shots/art.png", "old art")
        self.named(NAMED_FAULT)

    def named(self, *faults):
        self.write("gate/named.json", {"faults": list(faults)})

    def check(self, *replies, n="1", code=0):
        replies = replies or (FIXED_FIRST, FIXED_SECOND)
        return self.call(*replies, code=code, args=("--named", n))

    def verdict(self, n="1"):
        return self.read(f"gate/named-{n}.json")["faults"][NAME]["tight"]

    def versions(self, work):
        return [(work / v / "shots/01-art.png").read_text() for v in ("one", "two")]

    def test_two_readers_get_the_pair_in_both_orders_and_both_read_it_gone(self):
        out = self.check()
        works = [pathlib.Path(c["cwd"]) for c in self.calls()]
        self.assertEqual(
            list(map(self.versions, works)),
            [["old art", "art"], ["art", "old art"]],
        )
        self.assertEqual(self.verdict()["votes"], ["gone", "gone"])
        self.assertIn("tight: confirmed gone", out)

    def test_the_reader_is_told_neither_which_is_newer_nor_who_named_it(self):
        self.check()
        for call in self.calls():
            self.assertIn("F1: The page is cramped. Where: between", call["prompt"])
            self.assertIn("F2: The spacing is too wide.", call["prompt"])
            for word in ("Luc", "founder", "newer", "older", "fixed", "tight"):
                self.assertNotRegex(call["prompt"], rf"\b{word}\b")
            self.assertEqual(call["args"][call["args"].index("--model") + 1], READER)
            work = pathlib.Path(call["cwd"])
            self.assertEqual(
                {p.name for p in work.iterdir()} - {"result.json", "transcript.jsonl"},
                {"brief.md", "one", "two"},
            )

    def test_one_reader_still_seeing_the_fault_is_not_gone(self):
        self.check(FIXED_FIRST, STILL)
        self.assertFalse(self.verdict()["confirmed"])

    def test_an_opposite_both_readers_find_new_fails_the_fix(self):
        out = self.check(
            named_reply("one_only", "two_only"), named_reply("two_only", "one_only")
        )
        self.assertTrue(self.verdict()["opposite_new"])
        self.assertFalse(self.verdict()["confirmed"])
        self.assertIn("the opposite is new", out)

    def test_an_opposite_one_reader_alone_finds_new_does_not_fail_the_fix(self):
        self.check(FIXED_FIRST, named_reply("two_only", "one_only"))
        self.assertEqual(self.verdict()["opposite_votes"], ["neither", "added"])
        self.assertTrue(self.verdict()["confirmed"])

    def test_a_fault_with_no_opposite_is_confirmed_on_its_own(self):
        self.named(NAMED_FAULT | {"opposite": None})
        self.check(named_reply("one_only"), named_reply("two_only"))
        self.assertTrue(self.verdict()["confirmed"])

    def test_an_opposite_the_page_already_had_does_not_fail_the_fix(self):
        self.check(
            named_reply("one_only", "one_only"), named_reply("two_only", "two_only")
        )
        self.assertTrue(self.verdict()["confirmed"])

    def test_past_the_cap_it_is_named_as_not_confirmed_gone(self):
        self.assertIn("fix it again", self.check(STILL, STILL, n="2"))
        out = self.check(STILL, STILL, n="3")
        self.assertIn("not confirmed gone", out)
        self.assertNotIn("fix it again", out)
        self.assertIn("1 to 3", self.check(n="4", code=1))
        self.assertEqual(self.calls(), [])

    def test_a_check_already_written_asks_no_reader_again(self):
        self.check()
        self.assertIn("tight: confirmed gone", self.check())
        self.assertEqual(self.calls(), [])

    def test_no_reader_runs_on_a_fault_it_cannot_ask_fairly(self):
        for change, word in (
            ({"opposite": ...}, "opposite"),
            ({"where": ""}, "where"),
            ({"candidate": "v9-none"}, "candidate"),
            ({"before": "r1/gone"}, "no image"),
            ({"before": NAME}, "own folder"),
        ):
            fault = {k: v for k, v in (NAMED_FAULT | change).items() if v is not ...}
            self.named(fault)
            self.assertIn(word, self.check(code=1), change)
        self.named(NAMED_FAULT, NAMED_FAULT)
        self.assertIn("twice", self.check(code=1))
        self.assertEqual(self.calls(), [])

    def test_a_changed_list_of_faults_is_asked_again(self):
        self.check()
        self.named(NAMED_FAULT | {"id": "ugly"})
        self.check()
        self.assertEqual(len(self.calls()), 2)
        self.assertIn("ugly", self.read("gate/named-1.json")["faults"][NAME])

    def test_an_eased_fault_is_not_gone(self):
        self.check(
            named_reply("both_one_worse", "neither"),
            named_reply("both_two_worse", "neither"),
        )
        self.assertEqual(self.verdict()["votes"], ["eased", "eased"])
        self.assertFalse(self.verdict()["confirmed"])

    def test_the_reader_is_given_the_frames_and_told_the_kind_of_asset(self):
        self.write("gate/plain-round.json", PLAIN | {"asset": "brand-art"})
        for root in ("r1/v3-water", NAME):
            self.write(f"{root}/sheet/sheet-1.png", "frames")
        self.check()
        for call in self.calls():
            work = pathlib.Path(call["cwd"])
            for v in ("one", "two"):
                self.assertTrue((work / v / "motion/sheet-1.png").is_file())
            self.assertIn("piece of brand art", call["prompt"])
            self.assertNotIn("web page", call["prompt"])

    def test_a_shot_missing_before_the_fix_is_said(self):
        self.write(
            f"gate/plain-round.json",
            PLAIN
            | {
                "candidates": {NAME: [f"{NAME}/shots/art.png", f"{NAME}/shots/new.png"]}
            },
        )
        self.write(f"{NAME}/shots/new.png", "new")
        self.assertIn("before the fix, not there", self.check())

    def test_no_reader_runs_on_a_list_it_cannot_read(self):
        for faults, word in (([], "lists no fault"), (["x"], "not an object")):
            self.named(*faults)
            self.assertIn(word, self.check(code=1))
        self.assertEqual(self.calls(), [])

    def test_named_is_not_mixed_with_another_form(self):
        with self.assertRaises(SystemExit):
            self.call(args=("--named", "1", "--pass", "1"))
        self.assertEqual(self.calls(), [])

    def test_a_reply_missing_a_fault_writes_no_verdict(self):
        for reply in (named_reply("one_only"), named_reply("gone", "neither")):
            self.assertIn("failed", self.check(reply, reply, code=1))
            self.assertFalse((self.folder / "gate/named-1.json").exists())


class Records(unittest.TestCase):
    def test_every_look_question_has_its_input_declared(self):
        rules = "\n".join(p.read_text() for p in RULES.glob("*.md"))
        looks = [
            r.split("\n", 1)[0]
            for r in rules.split("\n### ")
            if "\n- status: live" in r and "\n- answered-by: look" in r
        ]
        self.assertEqual(
            [q for q in looks if gate_needs.needs_of(q) is None],
            [],
            "give each its input in gate_needs.py's NEEDS",
        )

    def test_every_question_with_a_need_is_a_record_of_the_rules(self):
        rules = "\n".join(p.read_text() for p in RULES.glob("*.md"))
        records = {r.split("\n", 1)[0]: r for r in rules.split("\n### ")}
        for q in (
            *gate_needs.NEEDS,
            *gate_needs.BY_HAND_WHERE_COUNTED,
        ):
            self.assertIn(q, records)


if __name__ == "__main__":
    unittest.main()
