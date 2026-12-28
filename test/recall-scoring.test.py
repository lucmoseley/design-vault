import json
import pathlib
import sys
import unittest
from fractions import Fraction

VAULT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(VAULT / "plugin/skills/design-round/scripts"))
import siblings  # noqa: E402

scoring = siblings.load(str(VAULT / "kits/recall/tools"), "scoring.py")
RUNS = {"P": 4, "W": 1, "T": 1, "G": 1}


class Blindness(unittest.TestCase):
    def test_a_finding_loses_the_rule_id_that_names_its_critic(self):
        for said, want in (
            ("It is small (`vault.type-floor`, vault.size).", "It is small."),
            ("Too dense, per `rules/tone.md`.", "Too dense, per."),
        ):
            self.assertEqual(scoring.plain_words(said), want)

    def test_a_finding_with_a_place_and_one_without_read_as_one_line(self):
        self.assertEqual(scoring.one_line("Header", "Too small."), "Header: Too small.")
        self.assertEqual(scoring.one_line("", "Too small."), "Too small.")


class GatePasses(unittest.TestCase):
    def test_the_look_list_is_cut_in_the_passes_gate_js_names(self):
        said = "Look questions, in 4 passes of at most 20:"
        self.assertEqual(scoring.pass_count(said, 71, 20), 4)
        self.assertEqual(scoring.pass_count("1. vault.a: Is it?", 1, 20), 1)

    def test_a_long_list_naming_no_pass_count_is_refused(self):
        with self.assertRaisesRegex(ValueError, "over 20 questions"):
            scoring.pass_count("a list", 21, 20)


class PrivateHalf(unittest.TestCase):
    def test_one_json_block_of_pages_and_key_is_read(self):
        half = {"pages": [{"id": "h01"}], "key": []}
        body = f"Words.\n\n```json\n{json.dumps(half)}\n```\n"
        self.assertEqual(scoring.private_half(body), half)

    def test_any_other_comment_is_refused(self):
        for body in ("Words.", '```json\n{"pages": []}\n```'):
            with self.assertRaisesRegex(ValueError, "no one json block"):
                scoring.private_half(body)


class Replies(unittest.TestCase):
    def test_an_answer_missing_or_outside_the_scale_is_named(self):
        reply = {"answers": {"a": {"answer": "Yes"}, "b": {"answer": "n/a"}, "c": "no"}}
        got = scoring.unanswered(reply, ["a", "b", "c", "d"], {"yes", "no", "unsure"})
        self.assertEqual(got, ["b", "c", "d"])

    def test_a_match_reply_is_whole_only_with_known_ids_and_levels(self):
        for matches, want in (
            ({"k1": {"f1": "full"}, "k2": {}}, []),
            ({"k1": {"f1": "full"}}, ["k2"]),
            ({"k1": {}, "k2": {}, "k3": {}}, ["k3"]),
            ({"k1": {"f1": "Full"}, "k2": {}}, ["f1"]),
            ({"k1": {"f9": "part"}, "k2": {}}, ["f9"]),
            ({"k1": ["f1"], "k2": {}}, ["k1"]),
            (["k1"], ["k1", "k2"]),
        ):
            got = scoring.unmatched({"matches": matches}, ["k1", "k2"], ["f1"])
            self.assertEqual(got, want, matches)

    def test_a_group_reply_dropping_or_doubling_a_finding_is_refused(self):
        reply = {"groups": [{"findings": ["f1", "f2"]}, {"findings": ["f2"]}]}
        self.assertEqual(scoring.ungrouped(reply, ["f1", "f2", "f3"]), ["f3", "f2"])

    def test_a_verdict_missing_or_outside_the_scale_is_named(self):
        reply = {"verdicts": {"f1": {"verdict": "fix"}, "f2": {"verdict": "Fix"}}}
        self.assertEqual(scoring.unjudged(reply, ["f1", "f2", "f3"]), ["f2", "f3"])


class Votes(unittest.TestCase):
    def test_two_readers_settle_a_fault(self):
        for said, want in (
            (["fix", "fix"], "fix"),
            (["fix", "minor"], "minor"),
            (["fix", "absent", "minor"], "minor"),
            (["fix", "absent", "absent"], "absent"),
            (["unsure", "absent", "fix"], "unsure"),
        ):
            self.assertEqual(scoring.settled(said), want, said)

    def test_a_match_counts_at_the_level_two_scorers_give(self):
        for levels, want in (([2], 0), ([2, 1], 1), ([2, 2], 2), ([2, 1, 1], 1)):
            self.assertEqual(scoring.agreed_level(levels), want, levels)


class Rates(unittest.TestCase):
    def test_a_critic_is_the_share_of_its_runs(self):
        self.assertEqual(scoring.rate("P", ["r1:P:0", "r3:P:2"], RUNS), 0.5)

    def test_plain_run_k_times_is_the_any_of_k_estimate(self):
        self.assertEqual(scoring.rate("P x2", ["r1:P:0"], RUNS), 0.5)
        self.assertEqual(scoring.rate("P x4", ["r1:P:0"], RUNS), 1)
        self.assertEqual(scoring.rate("P x4", [], RUNS), 0)
        self.assertEqual(scoring.members("P x4", RUNS), ["P"])

    def test_the_vault_names_what_any_of_its_critics_names(self):
        self.assertEqual(scoring.rate("vault", ["r1:T:0"], RUNS), 1)
        self.assertEqual(scoring.rate("vault", ["r1:P:0"], RUNS), 0)

    # #829
    def test_a_critic_beside_a_plain_run_names_what_either_names(self):
        runs = {"P": 2, "A": 2}
        self.assertEqual(scoring.rate("P+A", ["r1:P:0", "r2:A:0"], runs), 1)
        self.assertEqual(scoring.rate("P+A", ["r1:P:0", "r1:A:0"], runs), 0.5)

    def test_a_variant_is_no_part_of_the_vault(self):
        runs = {"P": 2, "W": 1, "A": 1}
        self.assertEqual(scoring.rate("vault", ["r1:A:0"], runs), 0)

    def test_each_side_meets_its_rivals(self):
        runs = {"P": 2, "W": 1, "T": 1, "A": 1}
        want = {("vault", "P"), ("vault", "P x2"), ("A", "P"), ("A", "W"), ("T", "W")}
        beside = {("P+W", "P x2"), ("P+T", "P x2"), ("P+A", "P x2")}
        self.assertEqual(set(scoring.rivals(runs)), want | beside)

    def test_a_partial_match_is_no_full_one(self):
        self.assertEqual(scoring.rate("W", {"r1:W:0": 1}, RUNS, 2), 0)
        self.assertEqual(scoring.rate("W", {"r1:W:0": 1}, RUNS, 1), 1)

    def test_a_fault_is_one_critics_alone_only_where_no_other_names_it(self):
        self.assertEqual(scoring.only_critic(["r1:P:0", "r2:P:0"], RUNS), "P")
        self.assertIsNone(scoring.only_critic(["r1:P:0", "r1:G:vault.a"], RUNS))
        self.assertIsNone(scoring.only_critic([], RUNS))


class Comparisons(unittest.TestCase):
    def test_versus_splits_each_item_between_the_sides(self):
        items = [("p01", ["r1:W:0", "r1:P:0"]), ("p01", ["r2:P:0"]), ("p02", [])]
        got = scoring.versus(items, ("vault", "P"), RUNS)
        self.assertEqual(got.pop("sign-flip p over pages"), 1)
        want = {"both": 0.2, "vault only": 0.8, "P only": 0.2, "neither": 1.8}
        self.assertEqual(got, want)

    def test_sign_flip_is_exact(self):
        self.assertEqual(scoring.sign_flip([1, 1, 1, 0]), 0.25)
        self.assertEqual(scoring.sign_flip([0, 0]), 1)
        self.assertEqual(scoring.sign_flip([Fraction(1, 4)] * 40), 2**-39)

    def test_the_page_test_takes_each_page_as_one_cluster(self):
        items = [(f"p{i // 5}", ["r1:W:0"]) for i in range(15)]
        self.assertEqual(scoring.page_test(items, ("vault", "P"), RUNS), 0.25)

    # #944
    def test_a_critic_run_fewer_times_is_paired_with_every_run_of_the_rest(self):
        runs = {"P": 2, "W": 2, "G": 1}
        self.assertEqual(scoring.rate("vault", ["r2:W:0"], runs), 0.5)
        self.assertEqual(scoring.rate("vault", ["r1:G:a"], runs), 1)

    def test_the_last_vault_keeps_the_critics_that_have_not_changed(self):
        runs = {"P": 2, "W": 2, "last-W": 2, "G": 2}
        self.assertEqual(scoring.members("last", runs), ["last-W", "G"])
        self.assertEqual(scoring.members("vault", runs), ["W", "G"])
        self.assertEqual(scoring.current(runs), {"P": 2, "W": 2, "G": 2})

    def regression(self, now, last, plain, *, held=20):
        runs = {"P": 1, "W": 1, "last-W": 1}
        pages = [f"p{i:02}" for i in range(20)]
        fixes = [
            (page, [src])
            for src, named in (
                ("r1:W:0", now),
                ("r1:last-W:0", last),
                ("r1:P:0", plain),
            )
            for page in (pages[named] if isinstance(named, slice) else pages[:named])
        ]
        subject = {p: p for p in pages}
        return scoring.regression(fixes, (pages, pages[:held]), runs, subject)

    def test_the_vault_fails_below_one_plain_run(self):
        self.assertEqual(self.regression(9, 9, 10)["failed"], ["one plain run"])
        self.assertEqual(self.regression(10, 10, 10)["failed"], [])

    def test_the_vault_fails_only_where_clearly_below_its_last_score(self):
        self.assertEqual(self.regression(15, 20, 10)["failed"], [])
        self.assertEqual(
            self.regression(14, 20, 10)["failed"], ["the last scored vault"]
        )
        self.assertEqual(self.regression(20, 14, 10)["failed"], [])

    def test_a_page_the_last_vault_never_saw_is_left_out_of_its_test(self):
        got = self.regression(20, 14, 10, held=14)["fix a page"]
        self.assertEqual((got["vault on those"], got["last vault on those"]), (1, 1))
        self.assertEqual(self.regression(0, 0, 0, held=0)["failed"], [])
        only_new = self.regression(slice(6, 20), 14, 10, held=14)
        self.assertEqual(only_new["failed"], ["the last scored vault"])

    def test_the_versions_of_one_page_share_its_path(self):
        a, b = {"repo": "r", "path": "a"}, {"repo": "s", "path": "a"}
        pages = [{"id": "h01"} | a, {"id": "h02"} | a, {"id": "h03"} | b, {"id": "p01"}]
        want = {"h01": "r/a", "h02": "r/a", "h03": "s/a", "p01": "p01"}
        self.assertEqual(scoring.subjects(pages), want)

    def test_judge_agreement_weighs_a_fault_by_the_judges_who_named_it(self):
        rows = [
            {"id": "a", "page": "p01", "judges": ["x", "y"]},
            {"id": "b", "page": "p01", "judges": ["x"]},
        ]
        levels = {"a": {"r1:W:0": 2}, "b": {}}
        got = scoring.judge_agreement(rows, levels, RUNS, {"p01": 5})
        self.assertEqual(got["judge faults"], 3)
        self.assertEqual(got["one other judge"], 0.167)
        self.assertEqual(got["W"], {"full": 0.667, "full or part": 0.667})


if __name__ == "__main__":
    unittest.main()
