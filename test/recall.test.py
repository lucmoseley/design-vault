import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock

VAULT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(VAULT / "plugin/skills/design-round/scripts"))
import siblings  # noqa: E402

HERE = tempfile.mkdtemp()
with mock.patch.dict(os.environ, {"RECALL_WORK": HERE}):
    recall = siblings.load(str(VAULT / "kits/recall/tools"), "recall.py")
SET = VAULT / "kits/recall"
FULL_RUNS = {"P": 4, "W": 1, "T": 1, "G": 1}
SHORT_RUNS = {"P": 2, "W": 1}


def tearDownModule():
    shutil.rmtree(HERE)


# #828
class PublicSet(unittest.TestCase):
    def setUp(self):
        self.pages = {
            p["id"]: p for p in json.loads((SET / "pages.json").read_text())["pages"]
        }
        self.key = json.loads((SET / "key.json").read_text())

    def test_every_page_ships_its_html_and_its_frozen_shots(self):
        for page in self.pages:
            folder = SET / "hcb" / page
            self.assertTrue((folder / "page.html").exists(), page)
            self.assertTrue(list((folder / "shots").glob("shot-*.jpg")), page)

    def test_every_fault_names_a_page_a_place_and_who_said_it(self):
        self.assertEqual(len({r["id"] for r in self.key}), len(self.key))
        for r in self.key:
            self.assertIn(r["page"], self.pages)
            self.assertTrue(r["what"] and r["where"] and r["judges"], r["id"])

    def test_the_public_half_holds_no_health_page(self):
        self.assertEqual({p["source"] for p in self.pages.values()}, {"hcb"})
        self.assertEqual({r["source"] for r in self.key}, {"hcb"})


# #828
class Blindness(unittest.TestCase):
    def test_a_finding_loses_the_rule_id_that_names_its_critic(self):
        self.assertEqual(
            recall.plain_words("The label is small (`vault.type-floor`, vault.size)."),
            "The label is small.",
        )
        self.assertEqual(
            recall.plain_words("Too dense, per `rules/tone.md`."), "Too dense, per."
        )

    def test_a_scorer_sees_shuffled_ids_and_no_source(self):
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d) / "match/p01-1"
            rows = [{"src": f"r1:W:{i}", "fault": str(i)} for i in range(9)]
            ids = recall.blind(folder, "findings", rows, seed="s")
            shown = (folder / "findings.json").read_text()
            self.assertNotIn("r1:W", shown)
            self.assertEqual([f.name for f in folder.iterdir()], ["findings.json"])
            for r in json.loads(shown):
                self.assertEqual(ids[r["id"]], f"r1:W:{r['fault']}")
            with self.assertRaises(SystemExit):
                recall.blind(folder, "findings", rows[:3], seed="s")

    def test_the_vault_critics_are_told_of_the_shots_they_get(self):
        for critic in ("W", "T"):
            prompt = recall.vault_prompt(critic)
            self.assertIn("shot-01", prompt)
            self.assertNotIn("desktop-", prompt)
            self.assertNotIn("{EXTRA_FILES}", prompt)


# #828
class GatePasses(unittest.TestCase):
    def test_the_look_list_is_cut_in_the_passes_gate_js_names(self):
        self.assertEqual(
            recall.pass_count("Look questions, in 4 passes of at most 20:"), 4
        )
        self.assertEqual(recall.pass_count("1. vault.a: Is it?"), 1)

    def test_a_long_list_naming_no_pass_count_is_refused(self):
        whole = "\n".join(f"{n}. vault.q-{n}: Is it?" for n in range(1, 22))
        with self.assertRaises(ValueError):
            recall.pass_count(whole)


# #828
class PrivateHalf(unittest.TestCase):
    def test_one_json_block_of_pages_and_key_is_read(self):
        half = {"pages": [{"id": "h01"}], "key": []}
        body = f"Words.\n\n```json\n{json.dumps(half)}\n```\n"
        self.assertEqual(recall.private_half(body), half)

    def test_any_other_comment_is_refused(self):
        for body in ("Words.", '```json\n{"pages": []}\n```'):
            with self.assertRaises(ValueError):
                recall.private_half(body)


# #828
class Rates(unittest.TestCase):
    def test_a_critic_is_the_share_of_its_runs(self):
        self.assertEqual(recall.rate("P", ["r1:P:0", "r3:P:2"], FULL_RUNS), 0.5)

    def test_plain_run_k_times_is_the_any_of_k_estimate(self):
        self.assertAlmostEqual(recall.rate("P x2", ["r1:P:0"], FULL_RUNS), 0.5)
        self.assertEqual(recall.rate("P x4", ["r1:P:0"], FULL_RUNS), 1)
        self.assertEqual(recall.rate("P x4", [], FULL_RUNS), 0)

    def test_the_vault_names_what_any_of_its_critics_names(self):
        self.assertEqual(recall.rate("vault", ["r1:T:0"], FULL_RUNS), 1)
        self.assertEqual(recall.rate("vault", ["r1:P:0"], FULL_RUNS), 0)

    def test_a_partial_match_is_no_full_one(self):
        self.assertEqual(recall.rate("W", {"r1:W:0": 1}, FULL_RUNS, 2), 0)
        self.assertEqual(recall.rate("W", {"r1:W:0": 1}, FULL_RUNS, 1), 1)

    def test_versus_splits_each_item_between_the_sides(self):
        items = [("p01", ["r1:W:0", "r1:P:0"]), ("p01", ["r2:P:0"]), ("p02", [])]
        got = recall.versus(items, "P", FULL_RUNS)
        p = got.pop("sign-flip p over pages")
        self.assertEqual(
            got, {"both": 0.2, "vault only": 0.8, "plain only": 0.2, "neither": 1.8}
        )
        self.assertEqual(p, 1)

    def test_the_page_test_takes_each_page_as_one_cluster(self):
        items = [(f"p{i // 5}", ["r1:W:0"]) for i in range(15)]
        self.assertEqual(recall.page_test(items, "P", FULL_RUNS), 0.25)


# #828
class Verdicts(unittest.TestCase):
    def test_sign_flip_is_exact(self):
        self.assertEqual(recall.sign_flip([1, 1, 1, 0]), 0.25)
        self.assertEqual(recall.sign_flip([0, 0]), 1)
        self.assertAlmostEqual(recall.sign_flip([0.25] * 40), 2**-39)

    def test_two_readers_settle_a_fault(self):
        for said, want in (
            (["fix", "fix"], "fix"),
            (["fix", "minor"], "minor"),
            (["fix", "absent", "minor"], "minor"),
            (["fix", "absent", "absent"], "absent"),
            (["unsure", "absent", "fix"], "unsure"),
        ):
            self.assertEqual(recall.settled(said), want, said)

    def test_a_group_reply_dropping_or_doubling_a_finding_is_refused(self):
        reply = {"groups": [{"findings": ["f1", "f2"]}, {"findings": ["f2"]}]}
        self.assertEqual(recall.ungrouped(reply, ["f1", "f2", "f3"]), ["f3", "f2"])


# #828
class Tally(unittest.TestCase):
    def setUp(self):
        self.work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.work)
        for name, value in (
            ("WORK", self.work),
            ("PRIVATE", self.work / "none"),
            ("all_known", lambda: self.known),
        ):
            patch = mock.patch.object(recall, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.known = [
            {"id": "h01.1", "page": "h01", "source": "luc", "what": "a"},
            {"id": "h01.p01", "page": "h01", "source": "plain13", "what": "b"},
            {"id": "h01.p02", "page": "h01", "source": "plain13", "what": "c"},
        ]

    def reply(self, folder, parsed, ids=None):
        recall.dump(
            folder / "result.json",
            {
                "parsed": parsed,
                "usage": {"input_tokens": 1000, "cache_read_input_tokens": 9000},
                "cost": 0.5,
            },
        )
        if ids:
            recall.dump(folder.parent / f"{folder.name}.ids.json", ids)

    def seed(self):
        found = {"findings": [{"where": "x", "fault": "y"}]}
        self.reply(recall.critic_folder(1, "P", "h01"), found)
        self.reply(recall.critic_folder(2, "P", "h01"), {"findings": []})
        self.reply(recall.critic_folder(1, "W", "h01"), found)
        self.reply(
            recall.score_folder("confirm", "h01"),
            {
                "verdicts": {
                    "f1": {"verdict": "absent"},
                    "f2": {"verdict": "minor"},
                    "f3": {"verdict": "absent"},
                }
            },
            {"f1": "h01.1", "f2": "h01.p01", "f3": "h01.p02"},
        )
        both = {"f1": "r1:P:0", "f2": "r1:W:0"}
        for reader, level in ((1, "full"), (2, "full"), (3, "part")):
            folder = recall.score_folder("match", "h01", reader)
            vault = {1: {"f2": "full"}, 2: {"f2": "part"}, 3: {}}[reader]
            lone = {"f2": "full"} if reader == 3 else {}
            named = {"k1": {"f1": level, **vault}, "k2": lone}
            self.reply(folder, {"matches": named}, both)
            recall.dump(
                folder.parent / f"{folder.name}-known.ids.json",
                {"k1": "h01.1", "k2": "h01.p01"},
            )
        self.reply(
            recall.score_folder("group", "h01"),
            {
                "groups": [
                    {"fault": "y", "findings": ["f1"]},
                    {"fault": "z", "findings": ["f2"]},
                ]
            },
            both,
        )
        for reader in (1, 2):
            self.reply(
                recall.score_folder("real", "h01", reader),
                {
                    "verdicts": {
                        "f1": {"verdict": "fix"},
                        "f2": {"verdict": "absent"},
                    }
                },
                {"f1": "h01.g1", "f2": "h01.g2"},
            )

    def test_recall_faults_found_and_cost_add_up(self):
        self.seed()
        got = recall.tally(["h01"], SHORT_RUNS)
        luc = got["recall"]["luc"]
        self.assertEqual(luc["P"], {"full": 0.5, "full or part": 0.5})
        self.assertEqual(luc["P x2"], {"full": 1.0, "full or part": 1.0})
        self.assertEqual(luc["vault"], {"full": 0.0, "full or part": 1.0})
        lone = got["recall"]["plain13"]["vault"]
        self.assertEqual(lone, {"full": 0.0, "full or part": 0.0})
        self.assertEqual(got["found"]["P x2"]["fix a page"], 1)
        self.assertEqual(got["found"]["P x2"]["tokens a page"], 20000)
        self.assertEqual(got["found"]["vault"]["absent a page"], 1)
        self.assertEqual(got["found"]["vault"]["fix or minor per 100k tokens"], 0)

    def test_a_pooled_fault_the_second_reader_refuses_is_not_scored(self):
        self.seed()
        got = recall.tally(["h01"], SHORT_RUNS)
        self.assertEqual(got["recall"]["plain13"]["faults"], 1)

    def test_a_founder_fault_the_second_reader_refuses_still_counts(self):
        self.seed()
        got = recall.tally(["h01"], SHORT_RUNS)
        self.assertEqual(got["recall"]["luc"]["faults"], 1)
        self.assertEqual(got["second reader on the known faults"]["luc"], {"absent": 1})

    def test_scoring_before_the_second_reader_has_run_is_refused(self):
        with self.assertRaises(SystemExit):
            recall.key()


if __name__ == "__main__":
    unittest.main()
