import contextlib
import importlib.util
import io
import json
import os
import pathlib
import subprocess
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

with mock.patch.dict(os.environ, {"PLAIN_CRITIC_WORK": str(WORK)}):
    spec = importlib.util.spec_from_file_location("plain_critic", SCRIPT)
    plain_critic = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plain_critic)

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

    def call(self, mode, code=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            got = plain_critic.main([mode, str(self.folder), "--log", str(self.log)])
        self.assertEqual(got, code, err.getvalue())
        return out.getvalue() + err.getvalue()


# #943
class PlainRun(Round):
    def test_the_critic_gets_the_images_the_brief_and_the_stand_ins_alone(self):
        work = pathlib.Path(self.tmp.name) / "work"
        work.mkdir()
        canary = {"held": True, "claude_code": VERSION.split()[0]}
        (work / "canary.json").write_text(json.dumps(canary))
        reply = {"seen": [], "findings": [finding("Header", "too small", "P1")]}
        replies, calls = work / "replies.json", work / "calls.jsonl"
        replies.write_text(json.dumps([{"text": f"```json\n{json.dumps(reply)}\n```"}]))
        env = os.environ | {
            "PLAIN_CRITIC_WORK": str(work),
            "WFC_CLAUDE_BIN": str(CLAUDE),
            "FAKE_CLAUDE_VERSION": VERSION,
            "FAKE_CLAUDE_REPLIES": str(replies),
            "FAKE_CLAUDE_LOG": str(calls),
        }
        cmd = [sys.executable, str(SCRIPT), "run", str(self.folder)]
        for _ in range(2):
            done = subprocess.run(
                cmd, env=env, capture_output=True, text=True, check=False
            )
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        (call,) = [json.loads(line) for line in calls.read_text().splitlines()]
        cwd = pathlib.Path(call["cwd"])
        given = {str(p.relative_to(cwd)) for p in cwd.rglob("*") if p.is_file()}
        images = {"shots/01-sheet-1536x889-1.png", "shots/02-art.png"}
        self.assertEqual(
            given - {"transcript.jsonl", "result.json"}, images | {"brief.md"}
        )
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
        bad = [finding("Header", "x"), {"where": "Header", "fault": "x"}]
        self.assertEqual(plain_critic.bad_findings(bad), ["finding 2"])

    def test_a_missing_image_stops_the_run(self):
        (self.folder / NAME / "art.png").unlink()
        with mock.patch.object(plain_critic, "ensure_canary"):
            self.assertIn("art.png", self.call("run", code=1))


class Matched(Round):
    def setUp(self):
        super().setUp()
        found = [
            finding("Header", "the menu is faint", "P1"),
            finding("Footer", "links crowd", "P2"),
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
            "vault.grid": said("No", "cards miss the grid"),
            "vault.space": said("yes", "even gaps"),
            "vault.affordance": by_part,
        }
        for critic in "abc":
            self.write(f"gate/critic-{critic}.json", answers(**given))
        failed = said("fail", "check-layout.py exit 1") | {"fault": "Hero: cut off"}
        passed = said("pass", "exit 0")
        self.write("gate/answered.json", answers(**{"vault.load": passed}))
        self.write("gate/before-1.json", answers(**{"vault.load": failed}))

    def match(self, *same, code=0):
        def child(folder, prompt, expect, *, model, valid):
            self.sent = {p.name: p.read_text() for p in folder.iterdir()} | {
                "prompt": prompt,
                "model": model,
            }
            rows = json.loads(self.sent["findings.json"])
            groups = [[r["id"] for r in rows if w in r["fault"]] for w in same]
            taken = {f for g in groups for f in g}
            groups += [[r["id"]] for r in rows if r["id"] not in taken]
            parsed = {"groups": [{"fault": "x", "findings": g} for g in groups]}
            self.assertEqual(valid(parsed), [])
            done = {"parsed": parsed, "usage": {"input_tokens": 5}}
            (folder / "result.json").write_text(json.dumps(done))
            return True

        with (
            mock.patch.object(plain_critic, "ensure_canary"),
            mock.patch.object(plain_critic.recall, "child", child),
        ):
            return self.call("match", code)

    def test_the_matcher_reads_every_finding_with_no_source_and_no_fixed_order(self):
        self.match("menu")
        self.assertEqual(set(self.sent), {"findings.json", "prompt", "model"})
        self.assertNotEqual(self.sent["model"], ROUND["model"])
        rows = json.loads(self.sent["findings.json"])
        self.assertEqual({k for r in rows for k in r}, {"id", "fault"})
        faults = [r["fault"] for r in rows]
        for part in ("cards miss", "Hero: cut off", "flat button", "the badge"):
            self.assertTrue(any(part in f for f in faults), part)
        for part in ("even gaps", "plain text"):
            self.assertFalse(any(part in f for f in faults), part)
        told = self.sent["findings.json"]
        for mark in ("plain", "whole-page", "type critic", "vault.", "impeccable"):
            self.assertNotIn(mark, told)
        self.assertNotIn("check-layout", told)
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
        self.assertIn("critic-b", self.match(code=1))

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
