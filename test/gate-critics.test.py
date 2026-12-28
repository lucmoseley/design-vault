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
    "project_rules": [],
    "examples": "examples.txt",
    "pages": {NAME: "page.html"},
    "not_made": {},
}
LOOK = """1. vault.stock-look: does it avoid the stock look?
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
STYLES = """5. vault.text-style-count: is every style on the scale?
   Applies to: every candidate
"""
YES = {"answer": "Yes", "evidence": "the header, every window"}
PAIR = {"vault.stock-look": YES, "vault.focus-colour": YES}


def said(answers, clashes=()):
    reply = {"answers": answers, "clashes": list(clashes)}
    return {"text": f"```json\n{json.dumps(reply)}\n```"}


class Round(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = pathlib.Path(self.tmp.name) / "r2"
        self.counts = {"passwords": 0, "forms": 0}
        self.states = True
        self.write("gate/plain-round.json", PLAIN)
        self.write("gate/gate-round.json", GIVEN)
        self.write("gate/look-1.txt", LOOK)
        self.write("brief.md", "the brief")
        dealt = "".join(f"## Critic {c}\n\nexample for {c}\n\n" for c in "abcde")
        self.write("examples.txt", dealt)
        self.write("page.html", "<p>page</p>")
        self.write(f"{NAME}/shots/art.png", "art")

    def write(self, name, data):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def read(self, name):
        return json.loads((self.folder / name).read_text())

    def facts(self, folder, name, page):
        self.write(f"{name}/facts/markup.txt", "Tables: none")
        if self.states:
            self.write(f"{name}/facts/states-1.png", "states")
        return self.counts

    def call(self, *replies, code=0):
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
            got = gate_critics.main([str(self.folder), "--pass", "1"])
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

    def test_the_type_scale_question_needs_the_projects_rules(self):
        self.write("gate/look-1.txt", STYLES)
        self.assertIn("needs project-rules.md", self.call(said({}), code=1))
        self.write("rules.md", "the scale")
        self.write("gate/gate-round.json", GIVEN | {"project_rules": ["rules.md"]})
        self.call(said({NAME: {"vault.text-style-count": YES}}))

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
        asked = {
            "vault.stock-look": "",
            "vault.focus-colour": "",
            "vault.affordance": "",
        }
        reply = {"answers": {NAME: bare | {"vault.affordance": one}}, "clashes": []}
        self.assertEqual(
            gate_critics.unanswered(reply, asked, {NAME: ["p1", "p2"]}),
            [f"{NAME} vault.focus-colour", f"{NAME} vault.affordance p2"],
        )
        self.assertIn("critic a, b, c failed", self.call(said({NAME: bare}), code=1))


class Run(Round):
    def test_each_critic_gets_what_its_questions_need_and_its_own_examples(self):
        self.call(said({NAME: PAIR}))
        folders = [pathlib.Path(c["cwd"]) for c in self.calls()]
        self.assertEqual(len(set(folders)), 3)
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
                f"{NAME}/shots/01-art.png",
                f"{NAME}/facts/states-1.png",
            },
        )
        dealt = {(f / "examples.md").read_text().strip() for f in folders}
        self.assertEqual(dealt, {f"example for {c}" for c in "abc"})
        for flag in ("--restricted", "--safe-mode", "--strict-mcp-config"):
            self.assertIn(flag, self.calls()[0]["args"])
        got = self.read("gate/critic-b-1.json")
        self.assertEqual(got["answers"][NAME]["vault.stock-look"]["answer"], "yes")

    def test_a_question_needing_the_page_driven_goes_to_a_hand_list(self):
        self.counts = {"passwords": 1}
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
        (self.folder / "gate/critic-c-1.json").unlink()
        shutil.rmtree(WORK / "runs")
        self.call(said({NAME: PAIR}))
        self.assertEqual(len(self.calls()), 1)


class Split(unittest.TestCase):
    def test_candidates_split_at_six_and_at_thirty_sheets(self):
        few = {f"v{n}-x": 1 for n in range(1, 8)}
        self.assertEqual([len(g) for g in gate_critics.groups_of(few)], [6, 1])
        heavy = {"v1-x": 20, "v2-x": 10, "v3-x": 1}
        self.assertEqual([len(g) for g in gate_critics.groups_of(heavy)], [2, 1])

    def test_every_question_with_a_need_is_a_live_record_of_the_rules(self):
        rules = "\n".join(p.read_text() for p in RULES.glob("*.md"))
        records = {r.split("\n", 1)[0]: r for r in rules.split("\n### ")}
        for q in (*gate_critics.NEEDS, *gate_critics.BY_HAND_WHERE_COUNTED):
            self.assertIn("\n- status: live", records.get(q, ""), q)


if __name__ == "__main__":
    unittest.main()
