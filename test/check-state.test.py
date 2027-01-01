import contextlib
import functools
import io
import json
import os
import pathlib
import re
import sys
import tempfile
import time
import types
import typing
import unittest
import urllib.parse
from unittest import mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path
import localhost  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-state.py"
)


SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

state = siblings.load(SCRIPTS, "check-state.py")
FIXTURES = pathlib.Path(HERE, "fixtures", "state").resolve()
FAULT = FIXTURES / "tier01-fault.html"
CLEAN = FIXTURES / "tier01-clean.html"
EXEMPT = FIXTURES / "tier01-exempt.html"
MENUS = pathlib.Path(HERE, "fixtures", "drivers", "overlay-redrawn.html")
REDRAWN = MENUS.resolve().as_uri()
with open(state.TABLE, encoding="utf8") as fh:
    TABLE_TEXT = fh.read()
TABLE = state.parse(TABLE_TEXT)
RECORDS = list(dict.fromkeys(line.id for line in TABLE))
PARTS = {
    "editable-value": ".editable",
    "video": ".player",
    "zoomable": ".zoomable",
    "select-all": ".select-all",
    "toast": ".toast",
}
PAGE_FAULTS = {"vault.time-limit"}
# guess, #312
CLI_TIMEOUT_S = 2400
# guess, #1109: five times the 60 s the self-swapping page took
HANG_TIMEOUT_S = 300
# measured, #737: the longest third took 115 s, inside the 169 s the file took
SHARES = 3


def command(page, out, *extra):
    argv = [sys.executable, SCRIPT, str(page), "--out", str(out), *map(str, extra)]
    for name, selector in PARTS.items():
        argv += ["--part", f"{name}={selector}"]
    return argv


def table_for(records):
    lines = TABLE_TEXT.splitlines()
    return "".join(f"{x}\n" for x in lines if x.split("|")[0].strip() in records)


EXPANDED_LINE = table_for({"vault.expanded-state"}).strip()


def marked(page):
    return set(re.findall(r'data-fault="([^"]+)"', page.read_text()))


def on(record):
    def mark(test):
        test.record = record
        return test

    return mark


class PageRun:
    page = None
    records = ()
    stale = False

    @classmethod
    def setUpClass(cls):
        folder = pathlib.Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        table = folder / "share.table"
        table.write_text(table_for(cls.records))
        out = folder / "out" / "state.json"
        out.parent.mkdir()
        if cls.stale:
            out.write_text("{}")
        before = out.stat() if cls.stale else None
        done = child.run(
            command(cls.page, out.parent, "--table", table), timeout=CLI_TIMEOUT_S
        )
        written = child.output_json(done, out, before)
        cls.code, cls.printed, cls.err = done.returncode, done.stdout, done.stderr
        cls.written = written
        cls.found = {f["id"]: f for f in written["findings"]}

    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(list(self.written), ["url", "run_at", "answers", "findings"])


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

    def run_line(self, page, line, *extra, timeout=CLI_TIMEOUT_S):
        with tempfile.TemporaryDirectory() as out:
            table = pathlib.Path(out, "one.table")
            table.write_text(line + "\n")
            done = child.run(
                command(page, out, "--table", table, *extra),
                timeout=timeout,
            )
            return done.returncode, done.stdout, done.stderr

    def test_a_bad_table_exits_2(self):
        code, _, err = self.run_line(CLEAN, "vault.a | hover")
        self.assertEqual(code, 2)
        self.assertIn("no check 'hover'; the checks are reveal, persist,", err)

    def test_a_check_given_a_value_it_does_not_read_exits_2(self):
        code, _, err = self.run_line(CLEAN, "vault.a | toggle | 3")
        self.assertEqual(code, 2)
        self.assertIn("toggle reads no value, got '3'", err)

    def test_a_missing_page_exits_2(self):
        code, _, err = self.run_line(FIXTURES / "nowhere.html", "vault.a | toggle")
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
    run_line = TheCommandLine.run_line

    def test_a_looser_target_fill_passes_the_loud_highlight(self):
        code, printed, _ = self.run_line(
            FAULT, "vault.target-highlight | target | fill contrast <= 1.5"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.target-highlight: pass", printed)

    def test_a_longer_warning_fails_the_minute_s_notice(self):
        code, printed, _ = self.run_line(
            CLEAN,
            "vault.time-limit | time-limit | warn ms >= 70000; horizon ms 72000000",
        )
        self.assertEqual(code, 1, printed)
        self.assertIn("warning only 60 s before", printed)

    def test_a_shorter_horizon_leaves_the_half_hour_limit_unchecked(self):
        code, printed, _ = self.run_line(
            FAULT, "vault.time-limit | time-limit | warn ms >= 20000; horizon ms 60000"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.time-limit: no match", printed)

    def test_a_zoom_ratio_no_spread_reaches_leaves_the_pinch_not_judged(self):
        code, printed, _ = self.run_line(
            FAULT,
            "vault.pinch-anchor | pinch | part zoomable; zoom ratio >= 100; drift px <= 8",
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("a two-finger spread did not zoom it", printed)

    def test_a_dialog_word_list_without_cancel_passes_the_cancel_default(self):
        code, printed, _ = self.run_line(
            FAULT, "vault.dialog-default | default | not close, no"
        )
        self.assertEqual(code, 0, printed)

    def test_a_record_with_no_line_in_the_table_is_not_checked(self):
        code, printed, _ = self.run_line(FAULT, "vault.toggle-state | toggle")
        self.assertEqual(code, 1, printed)
        self.assertEqual(
            re.findall(r"^(vault\.\S+):", printed, re.M), ["vault.toggle-state"]
        )


class TheRulesExemptions(unittest.TestCase):
    run_line = TheCommandLine.run_line

    def test_a_press_the_release_undoes_or_an_undo_it_offers_restores_passes(self):
        code, printed, _ = self.run_line(
            EXEMPT, "vault.act-on-release | release | undone by undo"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.act-on-release: pass", printed)
        self.assertNotIn("button#peek", printed)
        self.assertNotIn("button#delete", printed)

    def test_a_delete_whose_press_adds_an_undo_is_no_disclosure_423(self):
        code, printed, _ = self.run_line(EXEMPT, EXPANDED_LINE)
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.expanded-state: pass", printed)

    def test_a_single_key_a_setting_may_turn_off_is_put_to_review(self):
        code, printed, _ = self.run_line(
            EXEMPT, "vault.key-shortcuts | single-key | turned off by shortcut"
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.key-shortcuts: pass", printed)
        self.assertIn('input#keys "Keyboard shortcuts" may turn it off', printed)

    def test_a_part_the_pointer_cannot_reach_is_not_judged_never_passed(self):
        code, printed, _ = self.run_line(EXEMPT, "vault.hover-reveal | reveal")
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.hover-reveal: not judged", printed)
        self.assertIn('span#covered "Fees": the pointer cannot reach it', printed)

    def test_a_track_click_that_leaves_the_page_fails_and_the_next_slider_is_still_judged_458(
        self,
    ):
        code, printed, _ = self.run_line(EXEMPT, "vault.slider-keys | slider-keys")
        self.assertEqual(code, 1, printed)
        self.assertIn('span "Rooms": a click on its track (leaves the page)', printed)
        self.assertIn('div "Floors": Home, End, ArrowUp', printed)
        self.assertNotIn("the check stopped", printed)

    def test_a_one_field_form_that_is_not_free_text_need_keep_nothing_721(self):
        code, printed, _ = self.run_line(EXEMPT, "vault.answers-reload | reload")
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.answers-reload: no match", printed)

    def test_a_slider_nothing_scrolls_beneath_is_not_asked_about_the_wheel_721(
        self,
    ):
        code, printed, _ = self.run_line(EXEMPT, "vault.slider-wheel | slider-wheel")
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.slider-wheel: no match", printed)

    def test_without_the_setting_s_word_the_single_key_fails(self):
        code, printed, _ = self.run_line(
            EXEMPT, "vault.key-shortcuts | single-key | turned off by hotkey"
        )
        self.assertEqual(code, 1, printed)


LEAVE_TIMEOUT_MS = 5000  # guess, #868
TIME_LINE = table_for({"vault.time-limit"}).strip()


class Answers(localhost.QuietFiles):
    @typing.override
    def do_GET(self):
        if self.path == "/slow":
            time.sleep(LEAVE_TIMEOUT_MS / 1000 + 1)
        if self.path in ("/late", "/late.js"):
            time.sleep(1)
        if self.path == "/export":
            self.send_response(302)
            self.send_header("Location", "/attachment")
            self.send_header("Content-Length", "0")
            return self.end_headers()
        if self.path != "/attachment":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Disposition", "attachment; filename=booking.txt")
        self.send_header("Content-Length", "0")
        self.end_headers()


answers_site = child.per_process(functools.partial(localhost.served, Answers, FIXTURES))


class WhatLeavesThePage(unittest.TestCase):  # #868
    run_line = TheCommandLine.run_line

    def judged(self, query, exits=0):
        code, printed, err = self.run_line(
            f"{answers_site()}/address.html?{query}",
            TIME_LINE,
            "--timeout",
            LEAVE_TIMEOUT_MS,
        )
        self.assertEqual(code, exits, printed + err)
        answer, shown = printed.split("\n", 1)[1].strip().rsplit("\n", 1)
        self.assertRegex(shown, "^shown on ")
        return answer

    def test_a_redirect_fails_at_its_own_time_whatever_the_address_did_before(self):
        for query in (
            "redirect",
            "replace&redirect",
            "tidied",
            "poll",
            "attachment&redirect",
            "submit",
            "landing",
            "onload",
            "soon",
            "redirect&again",
            "saved",
            "returns",
        ):
            with self.subTest(query):
                self.assertEqual(
                    self.judged(query, exits=1),
                    "vault.time-limit: fail\n"
                    "  - [time-limit] the page: the page leaves itself 1800 s after load, with no warning",
                )

    def test_what_keeps_the_document_and_its_view_is_no_match(self):
        for query in (
            "replace",
            "download",
            "attachment",
            "moved",
            "mail",
            "frame",
            "save",
        ):
            with self.subTest(query):
                self.assertEqual(self.judged(query), "vault.time-limit: no match")

    def test_a_page_that_asks_to_leave_and_gets_no_answer_is_not_judged(self):
        for query in ("slow", "slow&again"):
            with self.subTest(query):
                self.assertRegex(
                    self.judged(query),
                    r"^vault\.time-limit: not judged\n"
                    r"  \? \[time-limit\] the page: it asks for \S+/slow 1800 s after load, and nothing came within 5 s$",
                )

    def test_a_load_or_a_leave_the_page_hides_is_not_judged(self):
        for query, said in (
            ("silent", "its load was not seen"),
            ("muted", "it leaves for another page, at a time not seen"),
            ("muted-late", "it leaves for another page, at a time not seen"),
        ):
            with self.subTest(query):
                self.assertEqual(
                    self.judged(query),
                    f"vault.time-limit: not judged\n  ? [time-limit] the page: {said}",
                )

    def test_a_warning_in_a_frame_counts_and_its_button_is_pressed(self):
        self.assertEqual(
            self.judged("warned&redirect", exits=1),
            "vault.time-limit: fail\n"
            "  - [time-limit] the page: no button in the time-limit warning restarts the limit",
        )

    def test_a_warning_s_button_past_an_unloaded_lazy_frame_is_pressed_1109(self):
        code, printed, err = self.run_line(
            f"{answers_site()}/address.html?lazy&restarts",
            TIME_LINE,
            "--timeout",
            LEAVE_TIMEOUT_MS,
            timeout=HANG_TIMEOUT_S,
        )
        self.assertEqual(code, 0, printed + err)
        self.assertIn("vault.time-limit: pass", printed)

    def test_every_timed_change_of_address_is_said_up_to_five(self):
        printed = self.judged("early&push")
        self.assertRegex(printed, r"#home 1 s after load")
        self.assertRegex(printed, r"#signed-out 1800 s after load")
        printed = self.judged("steps")
        for step in (1, 2, 3, 4, 7):
            self.assertIn(f"#step-{step} {step * 1800} s after load", printed)
        self.assertNotIn("#step-5", printed)
        self.assertIn("2 more changes of address come before the last one", printed)

    def test_a_view_change_before_the_page_leaves_hides_neither(self):
        printed = self.judged("intercept&reload", exits=1)
        self.assertIn("signed-out 1800 s after load in the same document", printed)
        self.assertIn("the page leaves itself 3600 s after load", printed)

    def test_a_timed_view_change_goes_to_review_with_its_time(self):
        for query in ("push", "intercept", "replace&push", "back", "throws&push"):
            with self.subTest(query):
                self.assertRegex(
                    self.judged(query),
                    r"^vault\.time-limit: no match\n"
                    r"  ~ \[time-limit\] the page: its address becomes \S+signed-out 1800 s after load",
                )


PORTAL = """<!doctype html><html lang="en"><title>Portal</title>
<button id="file" aria-haspopup="menu" aria-expanded="false">File</button>
<script>
  const file = document.getElementById("file");
  const menu = (html) => {
    const el = document.createElement("div");
    el.setAttribute("role", "menu");
    el.innerHTML = html;
    document.body.append(el);
    return el;
  };
  let open = null;
  const shut = () => {
    open?.remove();
    open = null;
    file.setAttribute("aria-expanded", false);
  };
  file.onclick = () => {
    if (open) return shut();
    file.setAttribute("aria-expanded", true);
    open = menu('<button role="menuitem" aria-haspopup="menu" aria-expanded="false">Share</button>');
    open.firstChild.onclick = () => menu('<button role="menuitem">Mail</button>');
  };
  addEventListener("keydown", (e) => e.key === "Escape" && shut());
</script></html>"""


class TheClockStopsShortOfALeave(unittest.TestCase):  # #1067
    def test_the_second_run_stops_a_second_before_the_leave(self):
        stops = []

        def timed(run, run_for, **again):
            if again:
                stops.extend(again["stops"])
                raise StopIteration
            return dict(load=[5000], leaving={"gone": 1805000})

        line = types.SimpleNamespace(value={"warn": 20000, "horizon": 60000})
        with (
            mock.patch.object(state, "_timed", timed),
            self.assertRaises(StopIteration),
        ):
            state.check_time_limit(None, line, None)
        self.assertEqual(stops, [1799000])


class RedrawnMenus(unittest.TestCase):  # #868
    run_line = TheCommandLine.run_line

    def test_a_menu_that_shuts_its_submenu_passes_however_it_is_redrawn(self):
        for redraws in ("whole", "content", "whole&unnamed&renames"):
            for line in (
                "vault.submenu-close | submenu",
                EXPANDED_LINE,
            ):
                with self.subTest(redraws=redraws, line=line):
                    code, printed, _ = self.run_line(
                        f"{REDRAWN}?redraws={redraws}", line
                    )
                    self.assertEqual(code, 0, printed)
                    self.assertIn(f"{line.split(' ')[0]}: pass", printed)

    def test_a_submenu_that_comes_back_open_fails(self):
        for redraws in ("whole", "content"):
            with self.subTest(redraws):
                code, printed, _ = self.run_line(
                    f"{REDRAWN}?redraws={redraws}&keeps",
                    "vault.submenu-close | submenu",
                )
                self.assertEqual(code, 1, printed)
                self.assertIn("vault.submenu-close: fail", printed)
                self.assertIn(
                    'button#file-share "Share": closing its menu leaves this submenu open',
                    printed,
                )

    def test_a_submenu_left_open_outside_its_menu_fails_though_its_button_moved(self):
        with tempfile.TemporaryDirectory() as out:
            page = pathlib.Path(out, "portal.html")
            page.write_text(PORTAL)
            code, printed, _ = self.run_line(page, "vault.submenu-close | submenu")
        self.assertEqual(code, 1, printed)
        self.assertIn("closing its menu leaves this submenu open", printed)

    def test_a_menu_another_one_takes_away_leaves_the_check_not_judged(self):
        code, printed, _ = self.run_line(
            f"{REDRAWN}?once=other",
            EXPANDED_LINE,
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.expanded-state: not judged", printed)
        self.assertIn(
            '? [expanded] button#edit-trigger "Edit": another menu took it off the page',
            printed,
        )

    def test_a_trigger_lost_as_its_menu_opens_leaves_the_open_state_not_judged(self):
        code, printed, _ = self.run_line(
            f"{REDRAWN}?redraws=whole&unnamed&renames&bare",
            EXPANDED_LINE,
        )
        self.assertEqual(code, 1, printed)
        self.assertIn("shut, it reads aria-expanded None", printed)
        self.assertIn("opening its menu took it off the page", printed)
        self.assertNotIn("open, it reads", printed)

    def test_a_menu_that_does_not_come_back_is_not_judged_and_the_next_one_is(self):
        for once, said in (
            ("trigger", 'button#file-trigger "File" is no longer on the page'),
            ("menu", 'button#file-trigger "File" does not open again once shut'),
            ("never", 'button#file-trigger "File" does not shut'),
            (
                "submenu",
                'button#file-share "Share" is not there when its menu opens again',
            ),
        ):
            with self.subTest(once):
                code, printed, _ = self.run_line(
                    f"{REDRAWN}?redraws=whole&once={once}",
                    "vault.submenu-close | submenu",
                )
                self.assertEqual(code, 1, printed)
                self.assertIn(
                    f'? [submenu] button#file-trigger "File": {said}',
                    printed,
                )
                self.assertIn(
                    'button#edit-share "Share": closing its menu leaves this submenu open',
                    printed,
                )


def undisclosed(*shown):
    return [
        (button, f"shows and hides {panel} with no aria-expanded")
        for button, panel in shown
    ]


class ASecondClickThatEmpties(PageRun, unittest.TestCase):  # #889
    page = FIXTURES / "second-click-empties.html"
    records = ("vault.expanded-state",)

    def test_each_panel_whose_place_is_left_empty_is_a_miss(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [(m["where"], m["what"]) for m in f["misses"]],
            undisclosed(
                ('button "Guides"', 'div#plain "Every guide"'),
                ('button "Library"', 'div#current "Every book"'),
                ('button "Opening hours"', 'div#announced "Nine to five"'),
                ('button#make "Contact"', 'div "Write to us"'),
                ('button#all "Show all moves"', 'li "Row"'),
                ('button#more "Show more stretches"', 'li "Chin tuck"'),
            ),
        )
        self.assertEqual(f["review"], [])


class ASecondClickThatRefills(PageRun, unittest.TestCase):  # #889
    page = FIXTURES / "second-click-refills.html"
    records = ("vault.expanded-state",)

    def test_the_same_text_passes_and_different_text_goes_to_review(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(self.code, 0, self.printed)
        self.assertEqual(f["answer"], "pass")
        self.assertEqual(
            [(r["where"], r["what"]) for r in f["review"]],
            [
                (
                    'button#next "Next tip"',
                    'a second click puts p "Tip three" where p "Tip two" was: '
                    "see whether it shows and hides a panel, which needs aria-expanded",
                )
            ],
        )


class AButtonWithNoFormToSubmit(PageRun, unittest.TestCase):  # #934
    page = FIXTURES / "submits-nothing.html"
    records = ("vault.expanded-state",)

    def test_only_a_button_that_submits_or_leaves_is_passed_over(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [(m["where"], m["what"]) for m in f["misses"]],
            undisclosed(
                ('button "More"', 'div#untyped "Every guide"'),
                ('button "Hours"', 'div#typed "Nine to five"'),
                ('button "Sizes"', 'div#inside "Small and large"'),
            ),
        )


class AToastItsPageLeaves(unittest.TestCase):  # #934
    run_line = TheCommandLine.run_line

    def test_it_goes_too_soon_and_the_next_button_is_still_judged(self):
        code, printed, _ = self.run_line(
            FIXTURES / "toast-leaves.html",
            "vault.status-no-focus | toast | part toast; stays ms >= 4000",
        )
        self.assertEqual(code, 1, printed)
        self.assertEqual(
            re.findall(r"- \[toast\] (.+)", printed),
            [
                'div#paid "Order placed Stay here": it holds an action, '
                "yet goes within 4000 ms, before it is dismissed",
                'div#saved "Saved": it moves focus from button#save "Save" to div#saved "Saved"',
            ],
        )


class ARowWhoseLinkIsNotItsAction(PageRun, unittest.TestCase):  # #899
    page = FIXTURES / "whole-other-rows.html"
    records = ("vault.whole-target",)

    def test_no_row_is_judged_and_the_page_is_no_match(self):
        f = self.found["vault.whole-target"]
        self.assertEqual((f["answer"], f["misses"]), ("no match", []))
        self.assertEqual(self.code, 0, self.printed)


class ARowASmoothScrollingPageHoldsBelowTheFold(PageRun, unittest.TestCase):  # #903
    page = FIXTURES / "whole-smooth-scroll.html"
    records = ("vault.whole-target",)

    def test_a_link_that_fills_its_row_passes_and_one_on_part_of_it_fails(self):
        f = self.found["vault.whole-target"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual([m["where"].split()[0] for m in f["misses"]], ["li#part"])


class ARowWhoseControlIsItsAction(PageRun, unittest.TestCase):  # #899
    page = FIXTURES / "whole-action-rows.html"
    records = ("vault.whole-target",)

    def test_each_row_whose_control_is_only_part_of_it_fails(self):
        f = self.found["vault.whole-target"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [
                (m["where"].split()[0], m["what"].split(": not at ")[0])
                for m in f["misses"]
            ],
            [
                (f"li#{row}", f"only part of it reaches {control}")
                for row, control in (
                    ("label", 'a "Pay rent"'),
                    ("black-border", 'a "Pay rent"'),
                    ("paragraph", 'a "Lisbon"'),
                    ("collection", 'a "Lisbon"'),
                    ("status-after", 'a "Pay rent"'),
                    ("tag-before", 'a "Pay rent"'),
                    ("flex", 'a "Pay"'),
                    ("floated-link", 'a "Pay"'),
                    ("checkbox", 'input "Pay rent"'),
                    ("button", 'button "Pay"'),
                    ("line-break", 'a "Pay rent"'),
                    ("block-between", 'a "Book"'),
                    ("heading-on-its-own-line", 'a "Lisbon"'),
                    ("kept-newline", 'a "Pay rent"'),
                    ("line-break-in-link", 'a "Pay rent"'),
                    ("line-break-in-tag", 'a "Pay rent"'),
                    ("inner-button", 'button "Pay"'),
                    ("other-item-hidden", 'a "Porto"'),
                    ("only-item", 'a "Porto"'),
                    ("number", 'a "Lisbon"'),
                )
            ]
            + [("span#chip", 'only part of it reaches a "Design"')],
        )


class AListLinkThatIsWhatItsItemIsFor(PageRun, unittest.TestCase):  # #918
    page = FIXTURES / "visited-article-links.html"
    records = ("vault.visited-links",)

    def test_each_one_with_no_visited_colour_fails(self):
        f = self.found["vault.visited-links"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [(m["where"].split()[0], m["what"].split(": ")[-1]) for m in f["misses"]],
            [
                (f"a#{link}", "once visited it looks as it did")
                for link in (
                    "alone",
                    "text-after",
                    "date-before",
                    "number-before",
                    "half",
                    "time-before",
                    "line-after",
                    "line-before",
                    "in-strong",
                    "inline-block",
                    "floated",
                    "same-address",
                )
            ],
        )


class AListLinkThatIsAPhraseOfASentence(PageRun, unittest.TestCase):  # #918
    page = FIXTURES / "visited-in-sentences.html"
    records = ("vault.visited-links",)

    def test_none_is_judged_and_the_page_is_no_match(self):
        f = self.found["vault.visited-links"]
        self.assertEqual((f["answer"], f["misses"]), ("no match", []))
        self.assertEqual(self.code, 0, self.printed)


DRAWN = FIXTURES / "drawn-states.html"
SCRIPTED = FIXTURES / "drawn-script.html"


def missed(finding, field="misses"):
    ids = {}
    for m in finding[field]:
        ident = re.search(r"#([\w-]+)", str(m["where"]))
        ids.setdefault(ident[1] if ident else str(m["where"]), []).append(m["what"])
    return ids


class AStateDrawnOffTheControlsOwnStyle(PageRun, unittest.TestCase):  # #806
    page = DRAWN
    records = ("vault.control-states", "vault.editable-cue", "vault.toggle-state")

    def test_only_the_dead_and_the_alike_states_fail(self):
        self.assertEqual(self.code, 1)
        got = missed(self.found["vault.control-states"])
        dead = ["its hover, press state looks as its rest state"]
        alike = ["its press, as hover state looks as its rest state"]
        self.assertEqual(
            got,
            {
                "dead": dead,
                "dead-idle": dead,
                "dead-slow": dead,
                "dead-row": dead,
                "dead-tip": dead,
                "dead-layer": dead,
                "disabled-dead": ["its disabled look is its live look"],
                "hover-late": alike,
                "press-as-hover": alike,
            },
        )

    def test_a_control_off_screen_is_not_judged(self):
        got = missed(self.found["vault.control-states"], "unjudged")
        self.assertEqual(list(got), ["disabled-off"])
        self.assertIn("sits off the screen", got["disabled-off"][0])

    def test_an_editable_value_cued_on_a_pseudo_element_passes(self):
        f = self.found["vault.editable-cue"]
        self.assertEqual(f["answer"], "pass", f)

    def test_a_toggle_passes_on_a_drawn_mark_and_fails_on_colour_alone(self):
        got = missed(self.found["vault.toggle-state"])
        said = ["its on and off states differ only in colour"]
        colour = ("before", "child", "oklch", "spin")
        self.assertEqual(got, {f"colour-{name}": said for name in colour})


class AControlAScriptMoves(PageRun, unittest.TestCase):  # #806
    page = SCRIPTED
    records = ("vault.control-states",)

    def test_it_is_not_judged_on_its_screenshots(self):
        got = missed(self.found["vault.control-states"], "unjudged")
        self.assertEqual(list(got), ["dead-script"])
        self.assertIn("it moves by itself", got["dead-script"][0])


OWN_CHANGES = FIXTURES / "own-changes.html"
OWN_FAULTS = FIXTURES / "own-changes-fault.html"
OWN_RECORDS = (
    "vault.hover-reveal",
    "vault.hover-content",
    "vault.act-on-release",
    "vault.key-shortcuts",
    "vault.expanded-state",
)
LIVE_RECORDS = ("vault.inverse-surface", "vault.status-no-focus")
OWN_CAP_MS = 1000  # guess, #1051


class OwnChangesRun(unittest.TestCase):
    def setUp(self):
        self.browser = self.enterContext(state.runner.chromium())
        self.runs = {}

    def judged(self, page, record, *, cap=OWN_CAP_MS):
        run = self.runs.get(page) or state.Run(
            self.browser,
            page,
            parts=PARTS,
            absent=set(),
            handover=[],
            timeout=LEAVE_TIMEOUT_MS,
        )
        self.runs[page] = run
        table = state.parse(table_for({record}))
        with mock.patch.object(state.pointer, "SETTLE_CAP_MS", cap):
            (found,) = state.gathered(table, [state.judge(run, table, *table)])
        return found

    def found(self, source, record, **how):
        with written(source) as page:
            return self.judged(page, record, **how)

    def clean_source(self, source, record):
        with written(source) as page:
            self.clean(page, record)

    def clean(self, page, record, **how):
        f = self.judged(page, record, **how)
        review = [r for r in f["review"] if not r["what"].startswith("axe ")]
        self.assertEqual(
            (f["answer"], f["misses"], f["unjudged"], review), ("pass", [], [], [])
        )


def per_record(records, verb):
    def add(cls):
        for record in records:
            check = record.removeprefix("vault.").replace("-", "_")

            def case(self, record=record):
                self.held(record)

            setattr(cls, f"test_{check}_{verb}", case)
        return cls

    return add


@per_record(OWN_RECORDS, "passes")
class CorrectControlsBesideALateNotice(OwnChangesRun):  # #1067
    def held(self, record):
        self.clean(f"{OWN_CHANGES.as_uri()}#late", record)


@per_record(OWN_RECORDS, "passes")
class CorrectControlsBesideASwappingQuote(OwnChangesRun):  # #1067
    def held(self, record):
        self.clean(f"{OWN_CHANGES.as_uri()}#swap", record)

    def test_space_plays(self):
        self.clean(
            f"{OWN_CHANGES.as_uri()}#swap",
            "vault.space-plays",
            cap=state.pointer.SETTLE_CAP_MS,
        )


@per_record((*OWN_RECORDS, "vault.space-plays"), "still_fails")
class FaultyControlsBesideASwappingQuote(OwnChangesRun):  # #1067
    def held(self, record):
        f = self.judged(f"{OWN_FAULTS.as_uri()}#swap", record)
        self.assertEqual(f["answer"], "fail", f)


TICKING = """<!doctype html><title>Ticking</title>
<button type=button id=t><span>Tick</span></button>
<script>let n=0;setInterval(()=>{const s=document.createElement('span');
s.textContent='Tick '+(++n);t.replaceChildren(s)},50)</script>"""
UNDONE_BESIDE_A_CLOCK = """<!doctype html><title>Undo</title>
<button type=button id=d>Delete</button><p id=r>Saved room</p><p id=c></p>
<script>let n=0;setInterval(()=>{c.textContent='Tick '+(++n)},50);
d.onpointerdown=()=>{r.hidden=true;if(!window.u){u=document.createElement('button');
u.textContent='Undo';u.onclick=()=>{r.hidden=false};document.body.append(u)}}</script>"""


class AChangeOnThePartItself(OwnChangesRun):  # #1067
    def test_a_dead_button_whose_label_ticks_passes(self):  # #1070
        with written(TICKING) as page:
            self.clean(page, "vault.act-on-release")

    def test_an_undo_is_not_judged_on_a_page_that_never_reads_the_same(self):
        with written(UNDONE_BESIDE_A_CLOCK) as page:
            f = self.judged(page, "vault.act-on-release")
        self.assertEqual(f["misses"], [])
        self.assertEqual([u["where"] for u in f["unjudged"]], ['button#d "Delete"'])


SWAP_MS = 700  # guess, #1067
PANEL_SWAP_MS = 4000  # guess, #1070
PANEL_WATCH_MS = 6000  # guess, #1070
DRIVERS = {
    "interval": "setInterval(step,SWAP)",
    "timeout": "(function go(){setTimeout(()=>{step();go()},SWAP)})()",
    "frames": "let t=performance.now();requestAnimationFrame(function f(now)"
    "{if(now-t>=SWAP){t=now;step()}requestAnimationFrame(f)})",
    "css": "document.body.insertAdjacentHTML('beforeend','<style>@keyframes s{to{opacity:.5}}"
    '</style><i style="animation:s SWAPms infinite">.</i>\');'
    "addEventListener('animationiteration',step)",
    "web": "(function go(){document.body.animate({color:['#000','#111']},SWAP).onfinish="
    "()=>{step();go()}})()",
    "task": "(async()=>{for(;;){await scheduler.postTask(()=>{},{delay:SWAP});step()}})()",
    "frame": "addEventListener('message',step);const f=document.createElement('iframe');"
    "f.srcdoc='<scr'+'ipt>setInterval(()=>parent.postMessage(1,\"*\"),SWAP)</scr'+'ipt>';"
    "document.body.append(f)",
}
DRIVERS = {k: v.replace("SWAP", str(SWAP_MS)) for k, v in DRIVERS.items()}
JUDGED = ("interval", "timeout", "frames", "css", "web")
WORKER = (
    "new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(1),%d)'])))"
    ".onmessage=step" % SWAP_MS
)
QUOTE = """<!doctype html><title>Quote</title>
<button type=button id=b>Next quote</button><p id=q>Quote 0</p>
<script>let k=0;const step=()=>{q.textContent='Quote '+ ++k};%s;%s</script>"""
FAULTS = {
    "vault.key-shortcuts": "addEventListener('keydown',e=>{if(e.key==='n')step()})",
    "vault.act-on-release": "b.onpointerdown=step",
}
LATE_MS = 60  # guess, #1069
POLL_MS = 20  # guess, #1070
LEAVE_AFTER_MS = 1000  # guess, #1070
FAST_PANEL_MS = 900  # measured: a 900 ms timer shuts it before the 1046 ms read, #1071
LATER = {
    "next frame": "b.onpointerdown=()=>requestAnimationFrame(step)",
    "60 ms later": "b.onpointerdown=()=>setTimeout(step,%d)" % LATE_MS,
}
ON_CLICK = "b.onclick=step"
# #1088
ON_WATCH = (
    "const onWatch=f=>Object.defineProperty(window,'%s',"
    "{get:()=>true,set:()=>{setTimeout(f)}});" % state.WATCHED
)
PANEL = """<!doctype html><title>Panel</title>
<button type=button id=b>Guides</button><div id=p hidden>Every guide</div>
<script>const step=()=>{p.hidden=!p.hidden};%s;b.onclick=step</script>"""
THROUGH_A_LOOP = """<!doctype html><title>Loop</title>
<button type=button id=b>Save</button><p id=s>Unsaved</p><p id=q>Quote 0</p>
<script>let k=0,f=0;setInterval(()=>{q.textContent='Quote '+ ++k},%d);
b.onpointerdown=()=>{f=1};setInterval(()=>{if(f){f=0;s.textContent='Saved'}},%d)</script>""" % (
    SWAP_MS,
    POLL_MS,
)


@contextlib.contextmanager
def written(source):
    with tempfile.TemporaryDirectory() as folder:
        page = pathlib.Path(folder, "page.html")
        page.write_text(source)
        yield page.as_uri()


def per_driver(cls):
    for name in JUDGED:
        for record, fault in FAULTS.items():
            check = record.removeprefix("vault.").replace("-", "_")

            def fails(self, name=name, record=record, fault=fault):
                f = self.found(QUOTE % (DRIVERS[name], fault), record)
                self.assertEqual(f["answer"], "fail", f)

            def passes(self, name=name, record=record):
                with written(QUOTE % (DRIVERS[name], ON_CLICK)) as page:
                    self.clean(page, record)

            setattr(cls, f"test_{check}_fails_beside_{name}", fails)
            setattr(cls, f"test_{check}_passes_on_click_beside_{name}", passes)
    return cls


@per_driver
class AnInputOnAPartThePageAlsoChanges(OwnChangesRun):  # #1070
    def test_a_delayed_fault_fails(self):
        for name, fault in LATER.items():
            with self.subTest(name):
                f = self.found(
                    QUOTE % (DRIVERS["interval"], fault), "vault.act-on-release"
                )
                self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_the_page_also_shows_and_hides_fails(self):
        with mock.patch.object(state, "WATCH_MS", PANEL_WATCH_MS):
            f = self.found(
                PANEL % f"setInterval(step,{PANEL_SWAP_MS})", "vault.expanded-state"
            )
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_a_fast_timer_also_shows_and_hides_fails_1071(self):
        f = self.found(
            PANEL % f"setInterval(step,{FAST_PANEL_MS})", "vault.expanded-state"
        )
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_standing_open_as_the_page_is_held_fails_1071(self):
        clock = (
            "const t=document.createElement('p');document.body.append(t);"
            f"setInterval(()=>t.textContent+='.',{SWAP_MS})"
        )
        source = (PANEL % clock).replace("<div id=p hidden>", "<div id=p>")
        f = self.found(source, "vault.expanded-state")
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_standing_open_on_a_still_page_fails_1071(self):
        source = (PANEL % "").replace("<div id=p hidden>", "<div id=p>")
        f = self.found(source, "vault.expanded-state")
        self.assertEqual(f["answer"], "fail", f)

    def test_a_status_line_does_not_stop_the_second_press_1071(self):
        source = (PANEL % "").replace("<div id=p hidden>", "<div id=p>")
        source = source.replace(
            "b.onclick=step",
            "const o=document.createElement('p');o.role='status';document.body.append(o);"
            "b.onclick=()=>{step();o.textContent=p.hidden?'Guides hidden':'Guides shown'}",
        )
        f = self.found(source, "vault.expanded-state")
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_whose_press_starts_its_timer_again_is_not_judged_1071(self):
        restart = (
            "let h=setInterval(step,%d);addEventListener('click',()=>"
            "{clearInterval(h);step();h=setInterval(step,%d)})" % (SWAP_MS, SWAP_MS)
        )
        source = (PANEL % restart).replace(";b.onclick=step", "")
        f = self.found(source, "vault.expanded-state")
        self.assertEqual([u["where"] for u in f["unjudged"]], ['button#b "Guides"'], f)

    def test_a_silent_button_beside_a_worker_is_judged_by_what_may_hide_1071(self):
        marking = QUOTE.replace(
            "q.textContent='Quote '+ ++k", "q.classList.toggle('on')"
        )
        for name, source, unjudged in (
            ("text", QUOTE % (WORKER, ""), []),
            ("attribute", marking % (WORKER, ""), ['button#b "Next quote"']),
        ):
            with self.subTest(name):
                f = self.found(source, "vault.expanded-state")
                self.assertEqual([u["where"] for u in f["unjudged"]], unjudged, f)

    def test_a_worker_s_changes_leave_it_not_judged(self):
        for record, fault in FAULTS.items():
            with self.subTest(record):
                f = self.found(QUOTE % (WORKER, fault), record)
                self.assertEqual(
                    (f["answer"] == "fail", bool(f["unjudged"])), (False, True), f
                )

    def test_a_loop_the_press_starts_again_is_not_judged(self):
        restart = (
            "let h=setInterval(step,%d);b.onpointerdown=()=>{clearInterval(h);"
            "h=setInterval(step,%d)}" % (SWAP_MS, SWAP_MS)
        )
        f = self.found(QUOTE % (restart, ON_CLICK), "vault.act-on-release")
        self.assertEqual((f["misses"], bool(f["unjudged"])), ([], True), f)

    def test_a_press_that_saves_once_and_reverts_fails(self):
        fault = ON_WATCH + (
            "let back;b.onpointerdown=()=>{q.textContent='Saved';"
            "onWatch(()=>{back||=(console.log('reverted'),q.textContent='Quote '+k)})}"
        )
        opened, said = state.conditions.open_page, []

        @contextlib.contextmanager
        def heard(*args, **kwargs):
            with opened(*args, **kwargs) as page:
                page.on("console", lambda message: said.append(message.text))
                yield page

        with mock.patch.object(state.conditions, "open_page", heard):
            f = self.found(QUOTE % (DRIVERS["interval"], fault), "vault.act-on-release")
        self.assertEqual(f["answer"], "fail", f)
        self.assertIn("reverted", said)

    def test_a_page_that_leaves_while_watched_is_still_judged(self):
        fault = (
            "addEventListener('keydown',e=>{if(e.key==='n'){step();"
            "setTimeout(()=>{location.reload()},%d)}})" % LEAVE_AFTER_MS
        )
        f = self.found(QUOTE % (DRIVERS["interval"], fault), "vault.key-shortcuts")
        self.assertNotIn("stopped", str(f), f)

    def test_a_frame_that_goes_while_held_is_passed_over(self):
        from playwright.sync_api import Error as PlaywrightError

        gone, stays = mock.Mock(), mock.Mock()
        gone.evaluate.side_effect = PlaywrightError("Frame was detached")
        gone.is_detached.return_value = True
        state.pointer.hold(mock.Mock(frames=[gone, stays]))
        stays.evaluate.assert_called_once()

    def test_an_input_that_acts_through_the_page_s_loop_still_fails(self):
        f = self.found(THROUGH_A_LOOP, "vault.act-on-release")
        self.assertTrue(f["misses"], f)

    def run_on(self, page):
        return state.Run(
            self.browser,
            page,
            parts=PARTS,
            absent=set(),
            handover=[],
            timeout=LEAVE_TIMEOUT_MS,
        )

    def test_a_held_page_stops_changing(self):
        for name, driver in DRIVERS.items():
            with self.subTest(name), written(QUOTE % (driver, "")) as page:
                self.assertEqual(self.run_on(page).own(hold=True), frozenset())

    def test_a_held_page_stays_held_after_a_reload(self):
        with written(QUOTE % (DRIVERS["interval"], "")) as page:
            run = self.run_on(page)
            with run.page(hold=True) as held:
                state.reload(run, held)
                before = held.inner_text("body")
                held.wait_for_timeout(state.WATCH_MS)
                self.assertEqual(held.inner_text("body"), before)


BANNER = """<!doctype html><title>Banner</title>
<div><button type=button id=n>Delete list</button><p id=o>My list</p></div>
<script>n.onpointerdown=()=>{o.textContent='Gone'};
addEventListener('keydown',e=>{if(e.key==='z')o.textContent+='!'});
setTimeout(()=>document.body.prepend(document.createElement('div')),2500)</script>"""
RIPPLE = """<!doctype html><title>Ripple</title>
<button type=button id=n>Save</button><section id=c><p>Quote</p></section>
<script>let k=0;setInterval(()=>{const p=document.createElement('p');p.textContent='Quote '+k++;
c.replaceChildren(p)},700);n.onpointerdown=()=>{const s=document.createElement('span');n.append(s);
setTimeout(()=>s.remove(),600)}</script>"""
LIVE_PANEL = """<!doctype html><title>Basket</title>
<button type=button id=b>Basket</button><div id=p hidden><div aria-live=polite>Empty</div></div>
<script>b.onclick=()=>{p.hidden=!p.hidden}</script>"""
WRAPPED = """<!doctype html><title>Wrapped</title>
<button type=button id=b>Guides</button>
<div><div id=p hidden>Every guide</div><p id=s role=status></p></div>
<script>b.onclick=()=>{p.hidden=!p.hidden;s.textContent=p.hidden?'Closed':''}</script>"""
LEAVES_ON_SECOND = """<!doctype html><title>Leaves</title>
<button type=button id=go>Go</button><div id=g hidden>Open</div>
<button type=button id=b>Guides</button><div id=p hidden>Every guide</div>
<script>go.onclick=()=>{if(!g.hidden)location.reload();g.hidden=false};
b.onclick=()=>{p.hidden=!p.hidden}</script>"""


BESIDE_A_QUOTE = (
    """<!doctype html><title>Saved</title>
<style>body{background:#fff;color:#000}#s{background:#111;color:#fff}</style>
<button type=button id=b>Save</button><p role=status id=s></p>
<div aria-live=polite id=q><p>Quote 0</p></div>
<script>let k=0;b.onclick=()=>{s.textContent='Saved'};
setInterval(()=>{q.innerHTML='%%s'.replace('N',++k)},%d)</script>"""
    % SWAP_MS
)
QUOTED = "<p>Quote N</p>"
LINKED = "<p><a href=#q>Quote N</a></p>"
TIPPED = (
    """<!doctype html><title>Tip</title>
<style>body{background:#fff;color:#000}</style>
<button type=button id=b aria-describedby=t>Fees</button>
<div aria-live=polite id=q><p role=tooltip id=t>Quote 0</p></div>
<script>let k=0;b.onmouseenter=()=>{};
setInterval(()=>{q.innerHTML='<p role=tooltip id=t>Quote '+ ++k+'</p>'},%d)</script>"""
    % SWAP_MS
)


def offering_undo(after=""):
    return (BESIDE_A_QUOTE % QUOTED).replace(
        "s.textContent='Saved'}",
        "s.innerHTML='Saved <a href=#u>Undo</a>';%s}" % after,
    ) + "<a href=#u>Undo</a>"


GOES_MS = 4000  # guess, #1073
UNDO_GOES = "setTimeout(()=>{s.hidden=true},%d)" % GOES_MS
LIGHT_TIP = (
    "<style>#h{display:none;background:#fff;color:#000}#a:hover+#h{display:block}"
    "</style><button type=button id=a>Rooms</button><p role=tooltip id=h>Six beds</p>"
)


class APageWithAnUnloadedLazyFrame(unittest.TestCase):  # #1109
    run_line = TheCommandLine.run_line

    def test_a_self_swapping_page_is_still_judged(self):
        far = "<iframe loading=lazy src=far.html style=position:absolute;top:30000px></iframe>"
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "far.html").write_text("<p>Far</p>")
            pathlib.Path(folder, "page.html").write_text(
                QUOTE % (DRIVERS["interval"], FAULTS["vault.act-on-release"]) + far
            )
            with localhost.served(directory=folder) as site:
                code, printed, err = self.run_line(
                    f"{site}/page.html",
                    table_for({"vault.act-on-release"}).strip(),
                    timeout=HANG_TIMEOUT_S,
                )
        self.assertEqual(code, 1, printed + err)
        self.assertIn("vault.act-on-release: fail", printed)


class AToastBesideASwappingQuote(OwnChangesRun):
    def test_the_swap_is_no_toast_of_the_pages_own_lightness(self):
        self.clean_source(BESIDE_A_QUOTE % QUOTED, "vault.inverse-surface")

    def test_the_swap_is_no_tooltip(self):
        self.clean_source(TIPPED, "vault.inverse-surface")

    def test_a_swapped_link_is_no_toast_that_goes(self):
        self.clean_source(BESIDE_A_QUOTE % LINKED, "vault.status-no-focus")

    def test_a_swap_no_hold_stops_is_left_not_judged(self):
        source = (
            (BESIDE_A_QUOTE % LINKED)
            .replace("setInterval(()=>{", "const step=()=>{")
            .replace(
                "},%d)</script>" % SWAP_MS,
                "};%sconst w=new Worker(URL.createObjectURL(new Blob("
                "['onmessage=()=>postMessage(1)'])));w.onmessage=step;"
                "onWatch(()=>w.postMessage(1));b.addEventListener('click',step)</script>"
                % ON_WATCH,
            )
        )
        with written(source) as page:
            for record in LIVE_RECORDS:
                with self.subTest(record):
                    f = self.judged(page, record)
                    self.assertEqual(f["misses"], [])
                    self.assertEqual({u["what"] for u in f["unjudged"]}, {state.OWN})

    def test_a_lasting_undo_toast_passes_beside_a_swap(self):
        self.clean_source(offering_undo(), "vault.status-no-focus")

    def test_an_undo_toast_that_goes_still_fails_beside_a_swap(self):
        f = self.found(offering_undo(UNDO_GOES), "vault.status-no-focus")
        self.assertEqual({m["where"].split()[0] for m in f["misses"]}, {"p#s"}, f)

    def test_a_light_tooltip_still_fails_beside_a_swapping_one(self):
        f = self.found(TIPPED + LIGHT_TIP, "vault.inverse-surface")
        self.assertEqual({m["where"].split()[0] for m in f["misses"]}, {"p#h"}, f)

    def test_a_toast_a_swap_took_away_is_not_read(self):
        with self.browser.new_page() as page:
            page.add_init_script(state.TAP_JS)
            page.goto(OWN_CHANGES.as_uri())
            button = page.query_selector("button")
            gone = page.evaluate_handle(
                "() => { const p = document.createElement('p'); p.className = 'toast';"
                " p.textContent = 'Quote'; return p; }"
            ).as_element()
            self.assertEqual(state._wrong_colours(page, [gone], 0.5, "toast")[0], {})
            got = state._toast_faults(page, button, [gone], sel=".toast", ms=0)
        self.assertEqual(got, ({}, 0))

    def test_the_fixtures_pass_still_late_and_swapping(self):
        for fragment in ("", "#late", "#swap"):
            for record in LIVE_RECORDS:
                with self.subTest(record, page=fragment):
                    self.clean(f"{OWN_CHANGES.as_uri()}{fragment}", record)

    def test_a_toast_of_the_pages_own_lightness_still_fails(self):
        f = self.judged(f"{OWN_FAULTS.as_uri()}#swap", "vault.inverse-surface")
        self.assertEqual({m["where"].split()[0] for m in f["misses"]}, {"p#saved"}, f)


class AChangeBesideALateBanner(OwnChangesRun):  # #1067
    def test_a_press_that_acts_is_still_missed(self):
        self.assertTrue(self.found(BANNER, "vault.act-on-release")["misses"])

    def test_a_key_that_acts_is_still_missed(self):
        self.assertTrue(self.found(BANNER, "vault.key-shortcuts")["misses"])

    def test_a_ripple_beside_a_swap_is_no_press_that_acts(self):
        self.assertEqual(self.found(RIPPLE, "vault.act-on-release")["misses"], [])

    def test_a_panel_holding_only_a_live_region_is_still_judged(self):
        self.assertTrue(self.found(LIVE_PANEL, "vault.expanded-state")["misses"])


class AnUndisclosedPanel(unittest.TestCase):  # #1067
    def missed_on(self, source):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text(source)
            table = pathlib.Path(folder, "one.table")
            table.write_text(EXPANDED_LINE + "\n")
            done = child.run(
                command(page, folder, "--table", table), timeout=CLI_TIMEOUT_S
            )
            written = json.loads(pathlib.Path(folder, "state.json").read_text())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        (found,) = written["findings"]
        return [m["where"] for m in found["misses"]]

    def test_a_status_line_beside_the_panel_does_not_hide_that_it_shuts(self):
        self.assertEqual(self.missed_on(WRAPPED), ['button#b "Guides"'])

    def test_a_button_whose_second_click_leaves_does_not_stop_the_next_one(self):
        self.assertEqual(self.missed_on(LEAVES_ON_SECOND), ['button#b "Guides"'])


class OneCheckStopping(unittest.TestCase):
    def test_a_check_that_stops_is_said_as_not_judged_and_printed(self):
        from playwright.sync_api import Error as PlaywrightError

        table = state.parse("vault.a | reveal\n")
        run = types.SimpleNamespace()
        gone = state.overlay.OverlayError(
            types.SimpleNamespace(name="Target"), "closed"
        )
        for error, name in (
            (PlaywrightError("Target closed"), "Error"),
            (gone, "OverlayError"),
        ):
            with self.subTest(name):
                err = io.StringIO()
                stops = mock.Mock(side_effect=error)
                with (
                    mock.patch.dict(state.RUNS, {"reveal": stops}),
                    contextlib.redirect_stderr(err),
                ):
                    (found,) = state.gathered(table, [state.judge(run, table, *table)])
                self.assertIn("the check stopped: Target closed", json.dumps(found))
                self.assertEqual(
                    err.getvalue(),
                    f"fail-open: reveal is said as not judged: {name}: Target closed\n",
                )


def served_late(late_s, ending=".html"):
    class Late(localhost.QuietFiles):
        @typing.override
        def do_GET(self):
            if self.path.endswith(ending):
                time.sleep(late_s)
            super().do_GET()

    return localhost.served(Late, FIXTURES)


# guess, #913
REPORTED_LATE_S = 1.5
EXIT_LINE = table_for({"vault.exit-warning"}).strip()


def late_guard(context, start):
    late = urllib.parse.urljoin(start, "/pages/b.html")
    context.route(
        lambda url: state._off_site(start, url), lambda route: route.continue_(url=late)
    )


class ATabReportedLate(unittest.TestCase):  # #913
    @classmethod
    def setUpClass(cls):
        cls.site = cls.enterClassContext(served_late(REPORTED_LATE_S, "/pages/b.html"))
        cls.enterClassContext(mock.patch.object(state, "guard", late_guard))
        cls.browser = cls.enterClassContext(state.runner.chromium())

    def misses(self, page, line):
        run = state.Run(
            self.browser,
            f"{self.site}/{page}",
            parts={},
            absent=set(),
            handover=[],
            timeout=LEAVE_TIMEOUT_MS,
        )
        table = state.parse(line + "\n")
        (found,) = state.gathered(table, [state.judge(run, table, *table)])
        self.assertEqual(found["unjudged"], [])
        return [(m["where"], m["what"]) for m in found["misses"]]

    def test_only_a_link_that_asks_or_goes_elsewhere_first_fails_the_exit_line(self):
        self.assertEqual(
            self.misses("exit.html", EXIT_LINE),
            [
                (
                    'a#modal "Drawn dialog"',
                    "leaving the site opens a warning dialog",
                ),
                (
                    'a#confirm "Browser dialog"',
                    "leaving the site asks first: a confirm dialog",
                ),
                (
                    'a#first "Same site first"',
                    f"it goes to {self.site}/pages/a.html first, not to http://example.org/first",
                ),
                (
                    'a#first-tab "Same site first, in a new tab"',
                    f"it goes to {self.site}/pages/a.html first, not to http://example.org/first-tab",
                ),
                (
                    'a#notice "A notice that moves on"',
                    f"it goes to {self.site}/leaving.html first, not to http://example.org/notice",
                ),
                (
                    'a#notice-tab "A notice that moves on, in a new tab"',
                    f"it goes to {self.site}/leaving.html?bar first, not to http://example.org/notice-tab",
                ),
                (
                    'a#bar "A moving notice that moves on"',
                    f"it goes to {self.site}/leaving.html?bar first, not to http://example.org/bar",
                ),
                (
                    'a#sheet "Dialog that slides in"',
                    "leaving the site opens a warning dialog",
                ),
                (
                    'a#dead "Goes nowhere"',
                    f"it goes to {self.site}/exit.html?tidied first, not to http://example.org/dead",
                ),
            ],
        )

    def test_a_tab_opened_by_a_press_a_key_focus_or_a_choice_is_seen(self):
        for line, where, what in (
            (
                "vault.act-on-release | release | undone by undo",
                'button#press "Press"',
                "acts on the press, before release: opened a window",
            ),
            (
                "vault.key-shortcuts | single-key | turned off by shortcut",
                None,
                "the key 's', pressed with focus on the page, opened a window",
            ),
            (
                table_for({"vault.on-focus"}).strip(),
                'input#focus "Focus"',
                "taking focus opened a window",
            ),
            (
                table_for({"vault.on-input"}).strip(),
                'select#choose "Choose One Two"',
                "choosing a value opened a window",
            ),
        ):
            with self.subTest(line):
                self.assertEqual(self.misses("tabs.html", line), [(where, what)])


class APageThatDoesNotAnswer(unittest.TestCase):
    def test_only_a_page_that_is_leaving_is_read_as_holding_nothing(self):
        from playwright.sync_api import Error as PlaywrightError

        def page(said):
            return types.SimpleNamespace(
                evaluate=mock.Mock(side_effect=PlaywrightError(said))
            )

        leaving = page("Execution context was destroyed")
        self.assertFalse(state.still_holds(leaving, "() => true"))
        self.assertTrue(state.left_since_mark(leaving))
        with self.assertRaisesRegex(PlaywrightError, "Target crashed"):
            state.left_since_mark(page("Target crashed"))

    def test_a_page_that_was_leaving_is_opened_again(self):  # #934
        from playwright.sync_api import Error as PlaywrightError

        run, page = (
            types.SimpleNamespace(url="http://a.test/", holding=set()),
            mock.Mock(),
        )
        page.goto.side_effect = [PlaywrightError("net::ERR_ABORTED"), None]
        state.reload(run, page)
        self.assertEqual(page.goto.mock_calls, [mock.call(run.url)] * 2)
        page.goto.side_effect = [PlaywrightError("net::ERR_FAILED"), None]
        with self.assertRaisesRegex(PlaywrightError, "ERR_FAILED"):
            state.reload(run, page)

    def test_a_same_site_tab_whose_load_never_ends_is_still_named(self):
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

        page = types.SimpleNamespace(url="http://a.test/")
        tab = types.SimpleNamespace(
            url="http://a.test/leaving",
            wait_for_load_state=mock.Mock(side_effect=PlaywrightTimeoutError("late")),
        )
        page.context = types.SimpleNamespace(pages=[page, tab])
        run = types.SimpleNamespace(timeout=1, opened_since=lambda _: {"tab"})
        self.assertEqual(
            state._kept_from_its_site(
                run,
                page,
                "http://b.test/",
                asked=[],
                tabs=set(),
                url0="http://a.test/",
                navigations=[],
            ),
            "it goes to http://a.test/leaving first, not to http://b.test/",
        )


VISITED_LINE = "vault.visited-links | visited | contrast >= 4.5\n"
# guess, #727
LATE_PAST_ACTION_S = state.overlay.ACTION_TIMEOUT_MS / 1000 + 0.5


class ASlowLoad(unittest.TestCase):
    def visited(self, page, *extra):
        with tempfile.TemporaryDirectory() as out:
            table = pathlib.Path(out, "one.table")
            table.write_text(VISITED_LINE)
            done = child.run(
                command(page, out, "--table", table, *extra),
                timeout=CLI_TIMEOUT_S,
            )
        return done.returncode, done.stdout, done.stdout + done.stderr

    def test_visited_links_waits_out_a_load_past_the_action_timeout_unlike_one_past_timeout_727(
        self,
    ):
        with served_late(LATE_PAST_ACTION_S) as site:
            code, printed, why = self.visited(f"{site}/{FAULT.name}")
        self.assertEqual(code, 1, why)
        self.assertIn(
            'vault.visited-links: fail\n  - [visited] a "Porto in a weekend": once visited it looks as it did\n',
            printed,
            why,
        )

    def test_visited_links_is_not_judged_when_a_load_runs_past_timeout_727(self):
        with served_late(LATE_PAST_ACTION_S, "/pages/a.html") as site:
            code, printed, why = self.visited(
                f"{site}/{FAULT.name}", "--timeout", state.overlay.ACTION_TIMEOUT_MS
            )
        self.assertEqual(code, 0, why)
        self.assertIn("vault.visited-links: not judged\n", printed, why)
        self.assertIn(f"Timeout {state.overlay.ACTION_TIMEOUT_MS}ms exceeded", printed)

    def test_links_that_cannot_visit_this_page_are_left_out_727(self):
        folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        (folder / "b.html").write_text("<!doctype html><title>b</title>")
        page = folder / "a.html"
        page.write_text(
            "<!doctype html><title>a</title>"
            '<main><ul><li><a href="b.html">Go</a></li></ul></main>'
            '<footer><a href="mailto:someone@example.com">Mail</a>'
            '<a href="b.html" target="_blank">New tab</a>'
            '<a href="b.html" download>Get</a></footer>'
        )
        _, printed, why = self.visited(page)
        self.assertNotIn("not judged", printed, why)


class TheUnderlinedLinks(unittest.TestCase):
    def test_an_underline_stands_clear_where_it_marks_alone_and_never_fades_960(self):
        looks = {
            "dull": "color: #222; text-decoration-color: #ccc",
            "apart": "color: #ff8080; text-decoration-color: #ddd",
            "near": "color: #1d4ed8; text-decoration-color: #ccc",
            "gone": "",
            "fade": "",
            "grow": "color: #222; text-decoration-color: #888",
            "plain": "text-decoration: none",
            "dims": "",
            "filled": "background: #eee; text-decoration-color: #ccc",
            "drawn": "",
        }
        hover = {
            "gone": "text-decoration: none",
            "fade": "text-decoration-color: #999",
            "dims": "opacity: .4",
            "drawn": "text-decoration: none; box-shadow: inset 0 -1px 0",
            "grow": "text-decoration-color: #222; transition: text-decoration-color .2s",
        }
        folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        page, lines = folder / "a.html", folder / "one.table"
        page.write_text(
            "<!doctype html><title>a</title><style>body { color: #222 } a { color: #222 }"
            + "".join(f".{k} {{ {css} }}" for k, css in looks.items())
            + "".join(f".{k}:hover {{ {css} }}" for k, css in hover.items())
            + "</style>"
            + "".join(f'<p>See <a class="{k}" href="#x">{k}</a> now</p>' for k in looks)
            + '<nav><p>See <a class="dull" href="#x">menu</a> now</p></nav>'
        )
        lines.write_text(table_for({"vault.link-underline-colour"}))
        done = child.run(command(page, folder, "--table", lines), timeout=CLI_TIMEOUT_S)
        (found,) = json.loads((folder / "state.json").read_text())["findings"]
        self.assertEqual(
            [(m["where"], m["what"].split(",")[0]) for m in found["misses"]],
            [
                ('a "dull"', "its underline is 1.61:1 on its ground"),
                ('a "near"', "its underline is 1.61:1 on its ground"),
                ('a "gone"', "hover takes its underline away"),
                ('a "fade"', "hover fades its underline from 15.91:1 to 2.85:1"),
                ('a "dims"', "hover fades its underline from 15.91:1 to 2.41:1"),
            ],
            done.stdout + done.stderr,
        )
        self.assertEqual(
            [(m["where"], m["what"]) for m in found["unjudged"]],
            [
                (
                    'a "drawn"',
                    "on hover, a gradient, a shadow or a pseudo-element may draw its line",
                )
            ],
        )


class TheTableForm(unittest.TestCase):
    def test_each_value_is_read_into_its_kind(self):
        (line,) = state.parse(
            "vault.a | pinch | part zoomable; zoom ratio >= 1.05; drift px <= 8"
        )
        self.assertEqual(line.value, {"part": "zoomable", "zoom": 1.05, "px": 8.0})
        (line,) = state.parse(
            "vault.a | suggest | type a; axe aria-required-attr aria-valid-attr-value"
        )
        self.assertEqual(
            line.value,
            {"text": "a", "rules": ("aria-required-attr", "aria-valid-attr-value")},
        )
        (line,) = state.parse("vault.a | default | not Cancel, not now")
        self.assertEqual(line.value, {"words": ["cancel", "not now"]})

    def test_a_malformed_line_is_refused(self):
        for text, why in (
            ("vault.a", "want ID | CHECK [| VALUE]"),
            ("vault.a | persist", "persist wants a value like"),
            ("vault.a | persist | stays ms > 3000", "persist wants a value like"),
            ("# only a comment", "the table has no lines"),
        ):
            with self.subTest(text):
                with self.assertRaisesRegex(state.TableError, re.escape(why)):
                    state.parse(text)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
