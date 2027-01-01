import functools
import os
import pathlib
import sys
import tempfile
import time
import types
import typing
import unittest
import urllib.parse
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import child  # noqa: E402
import localhost  # noqa: E402
from check_state import (  # noqa: E402
    CLI_TIMEOUT_S,
    FAULT,
    FIXTURES,
    HANG_TIMEOUT_S,
    LEAVE_TIMEOUT_MS,
    command,
    run_line,
    state,
    table_for,
)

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
    def judged(self, query, exits=0):
        code, printed, err = run_line(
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
        code, printed, err = run_line(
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


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
