import contextlib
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
SIBLINGS = VAULT / "plugin/skills/design-round/scripts/siblings.py"
sys.path[:0] = [str(VAULT), str(SIBLINGS.parent)]
import siblings  # noqa: E402

with mock.patch.dict(os.environ, {"PLAIN_CRITIC_WORK": str(WORK)}):
    plain_critic = siblings.load(str(VAULT), SCRIPT.name)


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
        self.write("gate/critic-a.json", answers(**given))
        failed = said("fail", "check-layout.py exit 1") | {"fault": "Hero: cut off"}
        passed = said("pass", "exit 0")
        self.write("gate/answered.json", answers(**{"vault.load": passed}))
        self.write("gate/before-1.json", answers(**{"vault.load": failed}))

    def match(self, *same, names=(), code=0):
        replies = ({"sameFault": same}, {"names": names})
        out = self.call("match", *replies, code=code)
        if self.calls.exists():
            self.sent, *self.checks = map(
                json.loads, self.calls.read_text().splitlines()
            )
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

    def plain_only(self):
        faults = self.read("gate/plain-only.json")[NAME]["faults"]
        return [f["fault"] for f in faults]

    def test_a_named_second_fault_is_dropped_unlike_an_unnamed_one(self):  # #1075
        two = finding("Header", "faint menu, and the footer links touch")
        self.write("gate/whole-page-findings.json", {"findings": {NAME: [two]}})
        names = [("the links touch", "footer links touch", "full")]
        self.match("menu", "Footer", names=names)
        self.assertEqual(self.plain_only(), [])

    def test_a_group_is_dropped_when_any_of_its_wordings_is_named(self):
        self.match("menu", "Footer", names=[("links crowd", "cards miss", "full")])
        self.assertEqual(self.plain_only(), [])

    def test_a_fault_matched_only_in_part_stays_plain_only(self):
        self.match("menu", "Footer", names=[("the links touch", "cards miss", "part")])
        self.assertEqual(self.plain_only(), ["the links touch"])

    def test_a_fault_no_vault_finding_names_is_still_a_vault_failure(self):  # #1075
        self.match("Footer")
        matched = self.read("gate/plain-only.json")
        for fault in matched[NAME]["faults"]:
            fault["outcome"] = "fixed"
        self.write("gate/plain-only.json", matched)
        self.assertIn(f"VAULT FAILURE {NAME} P1", self.call("log"))

    def test_the_check_reads_the_plain_only_faults_and_the_vaults_findings(self):
        self.match("menu", "Footer")
        (check,) = self.checks
        cwd = pathlib.Path(check["cwd"])
        given = {p.name for p in cwd.iterdir()} - {"transcript.jsonl", "result.json"}
        self.assertEqual(given, {"faults.json", "findings.json"})
        self.assertEqual(check["prompt"], plain_critic.recall.MATCH_PROMPT)
        self.assertIn(plain_critic.recall.JUDGE_MODEL, check["args"])
        faults = json.loads((cwd / "faults.json").read_text())
        asked = sorted(f["fault"] for f in faults)
        self.assertEqual(len(asked), 2)
        self.assertIn("Footer: the links touch", asked)
        findings = (cwd / "findings.json").read_text()
        self.assertIn("cards miss", findings)
        for plain in ("the links touch", "links crowd", "the menu is faint", "plain:"):
            self.assertNotIn(plain, findings)
        self.assertEqual(self.read("gate/plain-only.json")[NAME]["tokens"], 4)

    def test_no_second_child_where_nothing_is_plain_only(self):
        self.match("")
        self.assertEqual(self.checks, [])

    def test_no_second_child_where_the_vault_found_nothing(self):
        self.write("gate/whole-page-findings.json", {"findings": {NAME: []}})
        self.write("gate/critic-a.json", answers())
        self.write("gate/look.txt", "")
        self.write("gate/before-1.json", answers())
        self.match("Footer")
        self.assertEqual(self.checks, [])
        self.assertEqual(len(self.plain_only()), 2)

    def test_a_failed_check_writes_nothing_and_a_rerun_resumes(self):
        group = {"sameFault": ("menu", "Footer")}
        out = self.call("match", group, {"fail": "boom"}, code=1)
        self.assertIn(f"{NAME}: its child failed: run it again", out)
        self.assertFalse((self.folder / "gate/plain-only.json").exists())
        self.calls.unlink()
        self.match("menu", "Footer")
        self.assertEqual(self.plain_only(), ["the links touch"])

    def test_a_pass_short_of_a_critic_is_refused(self):
        (self.folder / "gate/critic-a.json").unlink()
        self.assertIn("critic-a has not answered vault.grid", self.match(code=1))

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
