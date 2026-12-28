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
SCRIPT = VAULT / "plain-critic.py"
CLAUDE = VAULT / "test/claude-fake.js"
VERSION = "2.1.358 (Claude Code)"
NAME = "v1-arches"
WORK = pathlib.Path(tempfile.mkdtemp())
sys.path.insert(0, str(VAULT))

with mock.patch.dict(os.environ, {"PLAIN_CRITIC_WORK": str(WORK)}):
    spec = importlib.util.spec_from_file_location("plain_critic", SCRIPT)
    plain_critic = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plain_critic)


def tearDownModule():
    shutil.rmtree(WORK)


ROUND = {
    "project": "mmm-infra",
    "ticket": "lucmoseley/mmm-infra#9",
    "round": 2,
    "asset": "web-surface",
    "model": "claude-opus-5-6",
    "brief": "A bridge engineer's site.\nVisitors read it on a laptop.",
    "stand_ins": ["the hero photo is borrowed"],
    "report": "https://example.com/r2/whole-page.md",
    "candidates": {NAME: [f"{NAME}/slices/slices.json", f"{NAME}/art.png"]},
}


def finding(where, fault, severity="P2"):
    return {"where": where, "fault": fault, "severity": severity}


def said(answer, evidence):
    return {"answer": answer, "evidence": evidence}


def answers(**given):
    return {"answers": {NAME: given}, "clashes": []}


class Round(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = pathlib.Path(self.tmp.name) / "r2"
        self.log = pathlib.Path(self.tmp.name) / "log.jsonl"
        self.write("gate/plain-round.json", ROUND)
        shows = {"devices": [{"show": ["sheet-1536x889-1.png"]}]}
        self.write(f"{NAME}/slices/slices.json", shows)
        self.write(f"{NAME}/slices/sheet-1536x889-1.png", "sheet")
        self.write(f"{NAME}/slices/slice-1536x889-1.png", "not shown")
        self.write(f"{NAME}/art.png", "art")

    def write(self, name, data):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def read(self, name):
        return json.loads((self.folder / name).read_text())

    def call(self, mode, *replies, code=0):
        canary = {"held": True, "claude_code": VERSION.split()[0]}
        (WORK / "canary.json").write_text(json.dumps(canary))
        self.calls = pathlib.Path(self.tmp.name) / "calls.jsonl"
        said = pathlib.Path(self.tmp.name) / "replies.json"
        said.write_text(json.dumps(replies))
        env = {
            "WFC_CLAUDE_BIN": str(CLAUDE),
            "FAKE_CLAUDE_VERSION": VERSION,
            "FAKE_CLAUDE_REPLIES": str(said),
            "FAKE_CLAUDE_LOG": str(self.calls),
        }
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(os.environ, env),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            got = plain_critic.main([mode, str(self.folder), "--log", str(self.log)])
        self.assertEqual(got, code, err.getvalue())
        return out.getvalue() + err.getvalue()


def found(*findings):
    reply = {"seen": [], "findings": findings}
    return {"text": f"```json\n{json.dumps(reply)}\n```"}


class PlainRun(Round):
    def test_the_critic_gets_the_images_the_brief_and_the_stand_ins_alone(self):
        for _ in range(2):
            self.call("run", found(finding("Header", "too small", "P1")))
        (call,) = [json.loads(line) for line in self.calls.read_text().splitlines()]
        cwd = pathlib.Path(call["cwd"])
        given = {str(p.relative_to(cwd)) for p in cwd.rglob("*") if p.is_file()}
        images = {"shots/01-sheet-1536x889-1.png", "shots/02-art.png"}
        self.assertEqual(
            given - {"transcript.jsonl", "result.json"}, images | {"brief.md"}
        )
        for told in ("mmm-infra", "r2", NAME, "plain"):
            self.assertNotIn(told, str(cwd.relative_to(WORK)))
        brief = (cwd / "brief.md").read_text()
        self.assertIn(ROUND["brief"], brief)
        self.assertIn("- the hero photo is borrowed", brief)
        for flag in ("--restricted", "--safe-mode", "--strict-mcp-config"):
            self.assertIn(flag, call["args"])
        kit = plain_critic.recall.PLAIN_PROMPT.read_text().splitlines()[0]
        self.assertEqual(
            call["prompt"].splitlines()[0], kit.replace("{KIND}", "web page")
        )
        self.assertEqual(self.read("gate/plain-critic.json")[NAME]["tokens"], 2)

    def test_a_finding_with_no_severity_is_refused(self):
        bad = found(finding("Header", "x"), {"where": "Header", "fault": "x"})
        self.assertIn(f"{NAME}: its child failed", self.call("run", bad, code=1))
        self.assertFalse((self.folder / "gate/plain-critic.json").exists())

    def test_one_candidate_failing_keeps_what_the_others_found(self):
        two = {**ROUND["candidates"], "v2-gone": ["v2-gone/art.png"]}
        self.write("gate/plain-round.json", ROUND | {"candidates": two})
        self.assertIn("v2-gone has no image", self.call("run", found(), code=1))
        self.assertEqual(list(self.read("gate/plain-critic.json")), [NAME])


class Matched(Round):
    def setUp(self):
        super().setUp()
        found = [
            finding("Header", "the menu is faint", "P1"),
            finding("Footer, shots/01-sheet-1536x889-1.png", "links crowd", "P2"),
            finding("Footer", "the links touch", "P0"),
        ]
        self.write("gate/plain-critic.json", {NAME: {"findings": found, "tokens": 9}})
        whole = finding("Header", "faint menu (vault.contrast), says impeccable")
        self.write("gate/whole-page-findings.json", {"findings": {NAME: [whole]}})
        typed = finding("Body", "two faces, the type critic's bar")
        self.write("gate/type-findings.json", {"findings": {NAME: [typed]}})
        parts = [{"id": "p1", "actable": True}, {"id": "p2", "actable": False}]
        self.write(f"{NAME}/parts/parts.json", {"parts": parts})
        by_part = {
            "parts": {"p1": said("no", "flat button"), "p2": said("no", "plain text")},
            "unlisted": ["the badge"],
        }
        given = {
            "vault.grid": said(
                "No", "cards miss the grid, as critic-b and the whole page critic said"
            ),
            "manta.accent-one": said(
                "no", "two accents (manta.accent-one) in the Three.js canvas"
            ),
            "vault.space": said("yes", "even gaps"),
            "vault.affordance": by_part,
        }
        listed = "".join(f"{n}. {q}: ?\n" for n, q in enumerate(given, 1))
        self.write("gate/look.txt", f"Look questions, for the critics:\n\n{listed}")
        for critic in "abc":
            self.write(f"gate/critic-{critic}.json", answers(**given))
        failed = said("fail", "check-layout.py exit 1") | {"fault": "Hero: cut off"}
        passed = said("pass", "exit 0")
        self.write("gate/answered.json", answers(**{"vault.load": passed}))
        self.write("gate/before-1.json", answers(**{"vault.load": failed}))

    def match(self, *same, code=0):
        out = self.call("match", {"sameFault": same}, code=code)
        if self.calls.exists():
            (self.sent,) = [json.loads(s) for s in self.calls.read_text().splitlines()]
            self.told = pathlib.Path(self.sent["cwd"], "findings.json").read_text()
        return out

    def test_the_matcher_reads_every_finding_with_no_source_and_no_fixed_order(self):
        self.match("menu")
        given = {p.name for p in pathlib.Path(self.sent["cwd"]).iterdir()}
        kept = {"transcript.jsonl", "result.json"}
        self.assertEqual(given - kept, {"findings.json"})
        self.assertNotIn(ROUND["model"], self.sent["args"])
        rows = json.loads(self.told)
        self.assertEqual({k for r in rows for k in r}, {"id", "fault"})
        faults = [r["fault"] for r in rows]
        for part in ("cards miss", "Hero: cut off", "flat button", "the badge"):
            self.assertTrue(any(part in f for f in faults), part)
        for part in ("even gaps", "plain text"):
            self.assertFalse(any(part in f for f in faults), part)
        marks = (
            "plain",
            "whole-page",
            "whole page",
            "type critic",
            "critic-",
            "vault.",
        )
        for mark in (*marks, "impeccable", "manta.", "check-layout", "shots/", "01-"):
            self.assertNotIn(mark, self.told)
        for kept in ("Three.js canvas", "sheet-1536x889-1.png"):
            self.assertIn(kept, self.told)
        plain = plain_critic.read(self.folder / "gate/plain-critic.json")
        given = plain_critic.findings_of(self.folder, NAME, plain[NAME]["findings"])
        self.assertCountEqual(faults, [r["fault"] for r in given])
        self.assertNotEqual(faults, [r["fault"] for r in given])

    def test_a_group_only_the_plain_critic_is_in_is_one_plain_only_fault(self):
        self.match("menu", "Footer")
        (only,) = self.read("gate/plain-only.json")[NAME]["faults"]
        self.assertEqual(
            only, finding("Footer", "the links touch", "P0") | {"outcome": None}
        )

    def test_a_pass_short_of_a_critic_is_refused(self):
        (self.folder / "gate/critic-b.json").unlink()
        self.assertIn("critic-b has not answered vault.grid", self.match(code=1))

    def test_a_pass_no_critic_has_answered_yet_is_refused(self):
        listed = (self.folder / "gate/look.txt").read_text()
        self.write(
            "gate/look.txt", f"{listed}\nPass 2, treatment:\n\n9. vault.hue: ?\n"
        )
        self.assertIn("has not answered vault.hue", self.match(code=1))
        self.assertFalse(self.calls.exists())

    def test_a_script_fault_with_no_words_is_refused(self):
        self.write("gate/before-1.json", answers(**{"vault.load": said("fail", "x")}))
        self.assertIn("vault.load", self.match(code=1))

    def test_a_matcher_on_the_critics_model_is_refused(self):
        with mock.patch.object(plain_critic.recall, "JUDGE_MODEL", ROUND["model"]):
            self.assertIn("JUDGE_MODEL", self.match(code=1))


class Logged(Round):
    def only(self, *faults):
        self.write("gate/plain-only.json", {NAME: {"faults": faults, "tokens": 5}})

    def test_one_row_a_candidate_counts_faults_and_never_quotes_one(self):
        ends = [("P1", "fixed"), ("P0", "not-there"), ("P2", "declined")]
        self.only(*(finding("Hero", f"f {s}", s) | {"outcome": o} for s, o in ends))
        out = self.call("log")
        (row,) = [json.loads(line) for line in self.log.read_text().splitlines()]
        counts = {"P0": 1, "P1": 1, "P2": 1, "P3": 0}
        self.assertEqual(row["plain_only"], counts)
        self.assertEqual((row["fixed"], row["not_there"], row["declined"]), (1, 1, 1))
        self.assertNotIn("Hero", self.log.read_text())
        self.assertIn(f"<!-- round-record: {ROUND['ticket']} r2: {NAME} -->", out)
        self.assertIn(f"VAULT FAILURE {NAME} P1", out)
        self.assertEqual(out.count("VAULT FAILURE"), 1)

    def test_a_candidate_with_no_plain_only_fault_still_gets_a_row(self):
        self.only()
        self.call("log")
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_the_vaults_main_checkout_is_never_written(self):
        self.only()
        main = pathlib.Path(self.tmp.name) / "main"
        (main / ".git").mkdir(parents=True)
        self.log = main / "data/log.jsonl"
        self.assertIn("takes no commits", self.call("log", code=1))
        self.assertFalse(self.log.exists())

    def test_an_open_fault_or_a_second_row_is_refused(self):
        self.only(finding("Hero", "faint") | {"outcome": None})
        self.assertIn("outcome None", self.call("log", code=1))
        self.assertFalse(self.log.exists())
        self.only()
        self.call("log")
        self.assertIn("duplicate-candidate", self.call("log", code=1))
        self.assertEqual(len(self.log.read_text().splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
