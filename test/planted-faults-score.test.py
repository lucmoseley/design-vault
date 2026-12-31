import importlib.util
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
SCORE = os.path.join(HERE, "..", "kits/planted-faults/tools/score.py")
KEY = os.path.join(HERE, "..", "kits/planted-faults/fixtures/key.json")
META = os.path.join(HERE, "..", "kits/planted-faults/packets/meta.json")


def tally(work, cands, critics="G-old"):
    return subprocess.run(
        [sys.executable, SCORE, "tally", "--critics", critics, "--runs", "1"]
        + ["--cands", cands],
        env={**os.environ, "KIT_WORK": str(work)},
        capture_output=True,
        text=True,
    )


def seed(folder, result, ids):
    folder.mkdir(parents=True)
    (folder / "result.json").write_text(json.dumps({"parsed": result}))
    pathlib.Path(f"{folder}.ids.json").write_text(json.dumps(ids))


# #672
class Tally(unittest.TestCase):
    def setUp(self):
        self.work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.work)

    def test_a_run_cut_to_planted_pages_tallies_recall_and_no_clean_rate(self):
        for s in (1, 2, 3):
            seed(
                self.work / f"runs/score/match/r1-v5g-r1-s{s}",
                {"matches": {"K1": ["f1"]}},
                {
                    "faults": {"K1": "v5g-current"},
                    "findings": {"f1": "G-old#1:vault.colour-look"},
                },
            )
        plants = sum(
            1
            for k in json.load(open(KEY))
            if k["candidate"] == "r1-v5g" and k.get("set") == "gate"
        )
        p = tally(self.work, "r1-v5g")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(f"gate all=1 of {plants}", p.stdout)
        self.assertIn("no clean page in this run", p.stdout)
        res = json.loads((self.work / "results.json").read_text())
        self.assertEqual(res["judged"], {})

    # #1014
    def test_a_whole_page_critic_run_on_the_gate_plants_is_scored_on_them(self):
        for s in (1, 2, 3):
            seed(
                self.work / f"runs/score/match/plot-g-r1-s{s}",
                {"matches": {}},
                {"faults": {}, "findings": {}},
            )
        for critics, scored in (("WE0", True), ("WM", False)):
            p = tally(self.work, "plot-g", critics)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual("gate all=0 of" in p.stdout, scored, critics)

    # #720
    def test_a_script_plant_is_left_out_of_the_critics_recall(self):
        key = json.load(open(KEY))
        gate = [k for k in key if k["candidate"] == "r2-v7g" and k.get("set") == "gate"]
        self.assertTrue(
            any(k["candidate"] == "r2-v7g" and k.get("set") == "script" for k in key)
        )
        for s in (1, 2, 3):
            seed(
                self.work / f"runs/score/match/r2-v7g-r1-s{s}",
                {"matches": {}},
                {"faults": {}, "findings": {}},
            )
        p = tally(self.work, "r2-v7g")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(f"gate all=0 of {len(gate)}", p.stdout)

    def test_a_plant_whose_question_was_left_to_a_subagent_is_not_counted(self):
        cid = json.load(open(META))["ids"]["manta-rank-g"]
        plants = sum(
            1
            for k in json.load(open(KEY))
            if k["candidate"] == "manta-rank-g" and k.get("set") == "gate"
        )
        for s in (1, 2, 3):
            seed(
                self.work / f"runs/score/match/manta-rank-g-r1-s{s}",
                {"matches": {}},
                {"faults": {}, "findings": {}},
            )
        seed(
            self.work / f"runs/r1/G-old/p1-a/g-{cid}",
            {"answers": {cid: {}}, "by_hand": ["vault.offer-deadline"]},
            {},
        )
        p = tally(self.work, "manta-rank-g")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(f"gate all=0 of {plants - 1}", p.stdout)
        self.assertIn("left to a subagent: manta-rank-g:mrg-deadline", p.stdout)

    # #973
    def test_a_run_not_scored_takes_no_plant_out(self):
        cid = json.load(open(META))["ids"]["manta-rank-g"]
        for s in (1, 2, 3):
            seed(
                self.work / f"runs/score/match/manta-rank-g-r1-s{s}",
                {"matches": {}},
                {"faults": {}, "findings": {}},
            )
        seed(
            self.work / f"runs/r7/G-old/p1-a/g-{cid}",
            {"answers": {cid: {}}, "by_hand": ["vault.offer-deadline"]},
            {},
        )
        p = tally(self.work, "manta-rank-g")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("left to a subagent", p.stdout)
        res = json.loads((self.work / "results.json").read_text())
        self.assertNotIn("left_out", res)

    def test_a_run_with_a_clean_page_tallies_its_judged_rate(self):
        for s in (1, 2):
            seed(
                self.work / f"runs/score/judge/r1-v5-r1-orig-s{s}",
                {"verdicts": {"f1": {"verdict": "invented", "group": "g1"}}},
                {"findings": {"f1": "G-old#1:vault.borrowing"}},
            )
        p = tally(self.work, "r1-v5")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("no clean page in this run", p.stdout)
        res = json.loads((self.work / "results.json").read_text())
        self.assertEqual(res["judged"]["415 gate, live"]["invented"], [1.0])


class LoneCritics(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        with mock.patch.dict(os.environ, {"KIT_WORK": self.work}):
            sys.modules.pop("runner", None)
            spec = importlib.util.spec_from_file_location("lone_score", SCORE)
            self.score = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.score)
        self.addCleanup(sys.modules.pop, "runner", None)
        parts = pathlib.Path(self.work, "packets/r2-v7g/pm/parts.json")
        parts.parent.mkdir(parents=True)
        parts.write_text('{"parts": []}')
        self.score.PASSES = {"B1-new": [2]}
        cid = self.score.runner.CID["r2-v7g"]
        for critic, answer in zip("abc", ("no", "yes", "yes"), strict=True):
            folder = pathlib.Path(self.work, f"runs/r1/B1-new/p2-{critic}/g-{cid}")
            folder.mkdir(parents=True)
            (folder / "look.txt").write_text("1. vault.icon-set: one set?\n")
            answers = {"vault.icon-set": {"answer": answer, "evidence": critic}}
            (folder / "result.json").write_text(
                json.dumps({"parsed": {"answers": {cid: answers}}})
            )

    def found(self, run):
        return [f["where"] for f in self.score.gate_findings("r2-v7g", run, "B1-new")]

    def test_one_critics_no_is_a_finding_only_where_it_is_scored_alone(self):
        self.assertEqual(self.found(1), [])
        self.assertEqual(self.found("1a"), ["a"])
        self.assertEqual(self.found("1b"), [])

    def test_runs_name_a_run_or_one_critic_of_it(self):
        self.assertEqual(self.score.scored_runs("1,2c"), [1, "2c"])
        with self.assertRaises(ValueError):
            self.score.scored_runs("1d")


# #1024
class Reuse(unittest.TestCase):
    def setUp(self):
        self.work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.work)
        sys.path.insert(0, os.path.dirname(SCORE))
        self.addCleanup(sys.path.remove, os.path.dirname(SCORE))
        spec = importlib.util.spec_from_file_location("score_reuse", SCORE)
        self.score = importlib.util.module_from_spec(spec)
        with mock.patch.dict(os.environ, {"KIT_WORK": str(self.work)}):
            spec.loader.exec_module(self.score)

    def test_a_scorer_folder_refuses_findings_worded_anew(self):
        folder = self.work / "judge"
        folder.mkdir()
        found = {"src": "C1#0", "where": "w", "fault": "a", "who_objects": "v"}
        ids, shown = self.score.blind([dict(found)], "s")
        (folder / "findings.json").write_text(json.dumps(shown))
        self.score.ids_file(folder).write_text(json.dumps({"findings": ids}))
        self.score.same_findings(folder, [found])
        with self.assertRaisesRegex(self.score.NotReadyError, "other findings"):
            self.score.same_findings(folder, [{**found, "fault": "b"}])

    def test_a_page_with_no_findings_starts_no_judge_on_a_second_run(self):
        jset = ("orig", self.work / "packet", ["C1"])
        packet = self.work / "packet"
        (packet / "shots").mkdir(parents=True)
        (packet / "brief.md").write_text("b")
        (packet / "parts.txt").write_text("p")
        refuse = AssertionError("a judge was started")
        with (
            mock.patch.object(self.score, "gather", return_value=[]),
            mock.patch.object(self.score.runner.subprocess, "run", side_effect=refuse),
            mock.patch.object(self.score.runner, "claude_bin", return_value="claude"),
        ):
            for _ in (1, 2):
                self.assertTrue(self.score._judge_job("r2-v7g", 1, jset, 1))


if __name__ == "__main__":
    sys.exit(unittest.main())
