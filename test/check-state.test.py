import os
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import child
from check_state import (
    CLI_TIMEOUT_S,
    EXPANDED_LINE,
    FAULT,
    FIXTURES,
    TABLE_TEXT,
    PageRun,
    SCRIPT,
    run_line,
    state,
    written,
)

CLEAN = FIXTURES / "tier01-clean.html"


EXEMPT = FIXTURES / "tier01-exempt.html"


TABLE = state.parse(TABLE_TEXT)


RECORDS = list(dict.fromkeys(line.id for line in TABLE))


def marked(page):
    return set(re.findall(r'data-fault="([^"]+)"', page.read_text()))


def on(record):
    def mark(test):
        test.record = record
        return test

    return mark


PAGE_FAULTS = {"vault.time-limit"}
# measured, #737: the longest third took 115 s, inside the 169 s the file took
SHARES = 3


class OnTheFaultPage:
    page = FAULT
    stale = True

    def test_every_record_fails_on_the_fault_page_naming_its_own_plant_312(self):
        for record in self.records:
            with self.subTest(record):
                f = self.found[record]
                self.assertEqual(f["answer"], "fail", f)
                own = record if record not in PAGE_FAULTS else None
                self.assertIn(own, [m["fault"] for m in f["misses"]], f["misses"])

    def test_the_fault_page_exits_1_and_replaces_an_earlier_run_s_findings(self):
        self.assertEqual(self.code, 1)
        self.assertEqual(self.written["answers"], dict.fromkeys(self.records, "fail"))
        self.assertEqual(self.written["url"], FAULT.as_uri())
        for record in self.records:
            self.assertIn(f"{record}: fail", self.printed)

    @on("vault.act-on-release")
    def test_an_undo_that_restores_nothing_fails_the_press_it_follows(self):
        # #423
        misses = self.found["vault.act-on-release"]["misses"]
        self.assertIn(
            'pressing the button "Undo" it shows does not undo it',
            " ".join(m["what"] for m in misses if "#discard" in str(m["where"])),
            misses,
        )

    @on("vault.answers-reload")
    def test_a_reload_fails_each_form_that_loses_keeps_a_secret_or_never_clears_721(
        self,
    ):
        misses = {
            (m["where"].split('"')[1], m["what"])
            for m in self.found["vault.answers-reload"]["misses"]
        }
        self.assertEqual(
            misses,
            {
                (
                    "Name What went well Send",
                    "loses #f-name, #f-note when the page reloads before it is sent",
                ),
                (
                    "Email Password Card number Join",
                    "brings #j-pass, #j-card back after a reload",
                ),
                (
                    "Email Password Card number Join",
                    "still brings #j-email, #j-pass, #j-card back once it is sent",
                ),
            },
        )

    @on("vault.answers-reload")
    def test_a_form_whose_send_never_goes_through_leaves_the_clear_not_judged_721(
        self,
    ):
        self.assertIn(
            (
                "Card number PIN Check balance",
                "no send went through to read the clear after",
            ),
            [
                (u["where"].split('"')[1], u["what"])
                for u in self.found["vault.answers-reload"]["unjudged"]
            ],
        )

    @on("vault.slider-wheel")
    def test_a_wheel_turn_that_moves_the_slider_and_not_the_page_fails_721(self):
        self.assertEqual(
            [m["what"] for m in self.found["vault.slider-wheel"]["misses"]],
            [
                "a wheel turn over it changes its value (unfocused and focused)",
                "a wheel turn over it does not scroll what lies beneath (unfocused and focused)",
            ],
        )

    @on("vault.time-limit")
    def test_the_page_s_own_timer_fails_with_no_warning(self):
        (miss,) = self.found["vault.time-limit"]["misses"]
        self.assertEqual(miss["where"], None)
        self.assertRegex(
            miss["what"], r"leaves itself 1800 s after load, with no warning"
        )


class OnTheCleanPage:
    page = CLEAN

    def test_the_clean_page_passes_every_record_307(self):
        self.assertEqual(
            {r: f["answer"] for r, f in self.found.items()},
            dict.fromkeys(self.records, "pass"),
        )
        for f in self.found.values():
            self.assertEqual((f["misses"], f["unjudged"]), ([], []), f["id"])
            for r in f["review"]:
                self.assertRegex(r["what"], r"^axe \S+ could not decide: ", f["id"])

    def test_the_clean_page_exits_0(self):
        self.assertEqual(self.code, 0, self.printed + self.err)

    @on("vault.expanded-state")
    def test_what_axe_cannot_decide_is_put_to_review_and_the_answer_stays_pass(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(f["answer"], "pass")
        self.assertIn(
            "axe aria-valid-attr-value could not decide",
            " ".join(r["what"] for r in f["review"]),
        )


def shares(on_page, prefix):
    for n in range(SHARES):
        records = tuple(RECORDS[n::SHARES])
        tests = {
            name: test
            for name, test in vars(on_page).items()
            if name.startswith("test_")
            and getattr(test, "record", records[0]) in records
        }
        name = f"{prefix}{n + 1}"
        globals()[name] = type(
            name,
            (PageRun, unittest.TestCase),
            {
                **tests,
                "page": on_page.page,
                "stale": getattr(on_page, "stale", False),
                "records": records,
                "__module__": __name__,
            },
        )


# #737
shares(OnTheFaultPage, "AFaultPageShare")


shares(OnTheCleanPage, "ACleanPageShare")


class TheFixtures(unittest.TestCase):
    def test_the_fault_page_plants_one_fault_for_each_record_the_table_checks(self):
        self.assertEqual(marked(FAULT), set(RECORDS))
        self.assertEqual(marked(CLEAN), set())

    def test_the_shares_run_every_record_once_and_each_record_test_s_record_is_in_the_table(
        self,
    ):
        for on_page in (OnTheFaultPage, OnTheCleanPage):
            runs = [
                c.records
                for c in globals().values()
                if isinstance(c, type)
                and issubclass(c, PageRun)
                and c.page == on_page.page
            ]
            self.assertEqual(sorted(sum(runs, ())), sorted(RECORDS), on_page.page)
            for test in vars(on_page).values():
                if hasattr(test, "record"):
                    self.assertIn(test.record, RECORDS, test.__name__)


class TheCommandLine(unittest.TestCase):
    def test_with_no_table_named_the_shipped_table_is_checked_whole(self):
        with tempfile.TemporaryDirectory() as out:
            _, at = state.parse_args([str(CLEAN), "--out", out])
        self.assertEqual(at.lines, TABLE)

    def test_a_bad_table_exits_2(self):
        code, _, err = run_line(CLEAN, "vault.a | hover")
        self.assertEqual(code, 2)
        self.assertIn("no check 'hover'; the checks are reveal, persist,", err)

    def test_a_check_given_a_value_it_does_not_read_exits_2(self):
        code, _, err = run_line(CLEAN, "vault.a | toggle | 3")
        self.assertEqual(code, 2)
        self.assertIn("toggle reads no value, got '3'", err)

    def test_a_missing_page_exits_2(self):
        code, _, err = run_line(FIXTURES / "nowhere.html", "vault.a | toggle")
        self.assertEqual(code, 2)
        self.assertIn("no such file", err)

    def test_an_undeclared_part_leaves_its_record_not_judged(self):
        with tempfile.TemporaryDirectory() as out:
            table = pathlib.Path(out, "one.table")
            table.write_text("vault.editable-cue | editable | part editable-value\n")
            done = child.run(
                [
                    sys.executable,
                    SCRIPT,
                    str(FAULT),
                    "--out",
                    out,
                    "--table",
                    str(table),
                ],
                timeout=CLI_TIMEOUT_S,
            )
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertIn("vault.editable-cue: not judged", done.stdout)
            self.assertIn(
                "no selector for the part editable-value: declare it in --parts",
                done.stdout,
            )


class TheTableGivesTheValues(unittest.TestCase):
    def test_a_looser_target_fill_passes_the_loud_highlight(self):
        code, printed, _ = run_line(
            FAULT, "vault.target-highlight | target | fill contrast <= 1.5"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.target-highlight: pass", printed)

    def test_a_longer_warning_fails_the_minute_s_notice(self):
        code, printed, _ = run_line(
            CLEAN,
            "vault.time-limit | time-limit | warn ms >= 70000; horizon ms 72000000",
        )
        self.assertEqual(code, 1, printed)
        self.assertIn("warning only 60 s before", printed)

    def test_a_shorter_horizon_leaves_the_half_hour_limit_unchecked(self):
        code, printed, _ = run_line(
            FAULT, "vault.time-limit | time-limit | warn ms >= 20000; horizon ms 60000"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.time-limit: no match", printed)

    def test_a_zoom_ratio_no_spread_reaches_leaves_the_pinch_not_judged(self):
        code, printed, _ = run_line(
            FAULT,
            "vault.pinch-anchor | pinch | part zoomable; zoom ratio >= 100; drift px <= 8",
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("a two-finger spread did not zoom it", printed)

    def test_a_dialog_word_list_without_cancel_passes_the_cancel_default(self):
        code, printed, _ = run_line(
            FAULT, "vault.dialog-default | default | not close, no"
        )
        self.assertEqual(code, 0, printed)

    def test_a_record_with_no_line_in_the_table_is_not_checked(self):
        code, printed, _ = run_line(FAULT, "vault.toggle-state | toggle")
        self.assertEqual(code, 1, printed)
        self.assertEqual(
            re.findall(r"^(vault\.\S+):", printed, re.M), ["vault.toggle-state"]
        )


class TheRulesExemptions(unittest.TestCase):
    def test_a_press_the_release_undoes_or_an_undo_it_offers_restores_passes(self):
        code, printed, _ = run_line(
            EXEMPT, "vault.act-on-release | release | undone by undo"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.act-on-release: pass", printed)
        self.assertNotIn("button#peek", printed)
        self.assertNotIn("button#delete", printed)

    def test_a_delete_whose_press_adds_an_undo_is_no_disclosure_423(self):
        code, printed, _ = run_line(EXEMPT, EXPANDED_LINE)
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.expanded-state: pass", printed)

    def test_a_single_key_a_setting_may_turn_off_is_put_to_review(self):
        code, printed, _ = run_line(
            EXEMPT, "vault.key-shortcuts | single-key | turned off by shortcut"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.key-shortcuts: pass", printed)
        self.assertIn('input#keys "Keyboard shortcuts" may turn it off', printed)

    def test_a_part_the_pointer_cannot_reach_is_not_judged_never_passed(self):
        code, printed, _ = run_line(EXEMPT, "vault.hover-reveal | reveal")
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.hover-reveal: not judged", printed)
        self.assertIn('span#covered "Fees": the pointer cannot reach it', printed)

    def test_a_track_click_that_leaves_the_page_fails_and_the_next_slider_is_still_judged_458(
        self,
    ):
        code, printed, _ = run_line(EXEMPT, "vault.slider-keys | slider-keys")
        self.assertEqual(code, 1, printed)
        self.assertIn('span "Rooms": a click on its track (leaves the page)', printed)
        self.assertIn('div "Floors": Home, End, ArrowUp', printed)
        self.assertNotIn("the check stopped", printed)

    def test_a_one_field_form_that_is_not_free_text_need_keep_nothing_721(self):
        code, printed, _ = run_line(EXEMPT, "vault.answers-reload | reload")
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.answers-reload: no match", printed)

    def test_a_slider_nothing_scrolls_beneath_is_not_asked_about_the_wheel_721(
        self,
    ):
        code, printed, _ = run_line(EXEMPT, "vault.slider-wheel | slider-wheel")
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.slider-wheel: no match", printed)

    def test_without_the_setting_s_word_the_single_key_fails(self):
        code, printed, _ = run_line(
            EXEMPT, "vault.key-shortcuts | single-key | turned off by hotkey"
        )
        self.assertEqual(code, 1, printed)


# guess, #1130: a run on a page that does not hang takes seconds
BUSY_TIMEOUT_S = 600


class BusyWaitingPage(unittest.TestCase):
    def test_1130_the_timed_read_answers_a_page_that_busy_waits_on_the_clock(self):
        with written(
            "<!doctype html><title>busy</title><h1>Busy</h1><script>"
            "setInterval(() => { const t = performance.now();"
            " while (performance.now() - t < 60); }, 500);</script>"
        ) as page:
            code, printed, err = run_line(
                page,
                "vault.time-limit | time-limit | warn ms >= 20000; horizon ms 60000",
                timeout=BUSY_TIMEOUT_S,
            )
        self.assertEqual(code, 0, printed + err)
        self.assertIn("vault.time-limit: no match", printed)

    def test_1130_a_busy_waiting_page_that_leaves_itself_still_fails(self):
        with written(
            "<!doctype html><title>busy</title><h1>Busy</h1><script>"
            "setInterval(() => { const t = performance.now();"
            " while (performance.now() - t < 60); }, 500);"
            "setTimeout(() => location.reload(), 30000);</script>"
        ) as page:
            code, printed, err = run_line(
                page,
                "vault.time-limit | time-limit | warn ms >= 20000; horizon ms 60000",
                timeout=BUSY_TIMEOUT_S,
            )
        self.assertEqual(code, 1, printed + err)
        self.assertIn("leaves itself 30 s after load", printed)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
