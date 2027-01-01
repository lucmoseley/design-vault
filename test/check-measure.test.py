import argparse
import contextlib
import datetime
import io
import os
import pathlib
import re
import sys
import tempfile
import typing
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402
from progress_lines import counted, ticks  # noqa: E402
import localhost  # noqa: E402
import two_origins  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-measure.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "measure")
SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

measure = siblings.load(SCRIPTS, "check-measure.py")
sheets = siblings.load(SCRIPTS, "sheets.py")
RUN_TIMEOUT_S = 180  # guess, #501


def run(page, *args):
    return child.run(
        [sys.executable, SCRIPT, os.path.join(FIXTURES, page), *args],
        timeout=RUN_TIMEOUT_S,
    )


class Lines(unittest.TestCase):
    def test_full_lines_in_range_pass_and_the_rest_is_not_running_text_86(self):
        proc = run("ok.html")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            "\n320px: 59 characters, 25 full lines in 5 block(s) — all in range",
            proc.stdout,
        )
        self.assertIn(
            "\n2560px: 59 characters, 25 full lines in 5 block(s) — all in range",
            proc.stdout,
        )
        lines = ticks(proc.stderr, "measure")
        self.assertTrue(lines, proc.stderr)
        self.assertEqual(
            [line.removeprefix("measure: width ") for line in lines],
            counted(len(lines)),
        )
        self.assertEqual(ticks(proc.stdout, "measure"), [])

    def test_a_line_that_is_not_full_still_fails_over_the_maximum(self):
        proc = run("one-line.html", "--widths", "1920")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(
            "\n1920px: no full line of running text — 2 block(s) out of range\n"
            "  p:nth-of-type(1) (16px): 1 line(s) at 99 characters",
            proc.stdout,
        )

    def test_lines_too_long_fail_and_are_quoted(self):
        proc = run("wide.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(
            "\n320px: 89 characters, 3 full lines in 1 block(s) — 1 block(s) out of range\n  p (16px): 3 line(s) at 89 characters\n    89: “abcd abcd",
            proc.stdout,
        )

    def test_lines_too_short_fail_and_the_rest_are_counted(self):
        proc = run("narrow.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("  p (16px): 10 line(s) at 29 characters\n", proc.stdout)
        self.assertIn("\n    and 7 more\n", proc.stdout)

    def test_a_full_body_line_passes_at_45_characters_and_fails_at_44(self):  # #1041
        proc = run("floor.html", "--widths", "1280")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("range 45–75 characters", proc.stdout)
        self.assertIn(
            "p:nth-of-type(2) (16px): 4 line(s) at 44 characters", proc.stdout
        )
        self.assertNotIn("p:nth-of-type(1)", proc.stdout)

    def test_the_range_is_set_by_min_and_max(self):
        proc = run("wide.html", "--max", "90")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("range 45–90 characters", proc.stdout)

    def test_a_soft_hyphen_within_a_line_is_not_a_character(self):
        proc = run("shy-within.html", "--widths", "1440")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            "\n1440px: 59 characters, 5 full lines in 1 block(s)", proc.stdout
        )

    def test_a_line_broken_at_a_soft_hyphen_ends_with_it_and_keeps_its_letters(self):
        proc = run("shy-break.html", "--widths", "1440", "--max", "63")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            "\n1440px: 62–63 characters, 4 full lines in 1 block(s)", proc.stdout
        )

    def test_phone_widths_count_the_lines_a_touch_screen_sets_230(self):
        proc = run("touch.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 768px\n", proc.stdout)
        for w in (320, 767):
            self.assertIn(
                f"\n{w}px: 29 characters, 10 full lines in 1 block(s) — 1 block(s) out of range\n"
                "  div > p (32px): 10 line(s) at 29 characters\n",
                proc.stdout,
            )
        for w in (768, 2560):
            self.assertIn(
                f"\n{w}px: 59 characters, 5 full lines in 1 block(s) — all in range",
                proc.stdout,
            )

    def test_a_page_with_no_running_text_says_to_skip_the_lens(self):
        proc = run("none.html")
        self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
        self.assertIn(
            "\n320px: no full line of running text\n2560px: no full line of running text\n",
            proc.stdout,
        )
        self.assertIn("skip the Measure lens, and say so", proc.stdout)


class Breakpoints(unittest.TestCase):
    def test_both_sides_of_a_min_width_breakpoint_are_rendered(self):
        proc = run("breakpoint.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 1000px\n", proc.stdout)
        self.assertIn(
            "\n999px: 59 characters, 5 full lines in 1 block(s) — all in range",
            proc.stdout,
        )
        self.assertIn(
            "\n1000px: 89 characters, 3 full lines in 1 block(s) — 1 block(s) out of range",
            proc.stdout,
        )

    def test_a_range_query_in_em_is_read(self):
        proc = run("range.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 640px\n", proc.stdout)
        self.assertIn("\n639px: 29 characters", proc.stdout)
        self.assertIn("\n640px: 59 characters", proc.stdout)

    def test_a_linked_stylesheets_breakpoints_are_read(self):
        proc = run("linked.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 800px\n", proc.stdout)
        self.assertNotIn("UNREAD", proc.stdout)
        self.assertIn("\n799px: 29 characters", proc.stdout)

    def test_a_sheet_from_another_site_is_fetched_for_its_breakpoints_687(self):
        with two_origins.serve(FIXTURES) as (page, _):
            proc = child.run(
                [sys.executable, SCRIPT, f"{page}/cross-site.html"],
                timeout=RUN_TIMEOUT_S,
            )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 800px\n", proc.stdout)
        self.assertNotIn("UNREAD", proc.stdout)

    def test_a_sheet_another_site_sheet_imports_is_read_for_its_breakpoints_687(self):
        with two_origins.serve(FIXTURES) as (page, _):
            proc = child.run(
                [sys.executable, SCRIPT, f"{page}/cross-site-import.html"],
                timeout=RUN_TIMEOUT_S,
            )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 800px\n", proc.stdout)
        self.assertNotIn("UNREAD", proc.stdout)

    def test_a_sheet_from_another_site_is_read_on_a_page_that_refuses_added_styles_939(
        self,
    ):
        with two_origins.serve(FIXTURES) as (page, _):
            proc = child.run(
                [sys.executable, SCRIPT, f"{page}/cross-site-policy.html"],
                timeout=RUN_TIMEOUT_S,
            )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("breakpoints: 800px\n", proc.stdout)
        self.assertNotIn("UNREAD", proc.stdout)

    def test_a_sheet_from_another_site_that_refuses_the_fetch_is_named_687(self):
        with two_origins.serve(FIXTURES, refuse_fetch=True) as (page, other):
            proc = child.run(
                [sys.executable, SCRIPT, f"{page}/cross-site.html"],
                timeout=RUN_TIMEOUT_S,
            )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(
            f"\n  UNREAD stylesheet {other}/linked.css: its breakpoints are unknown\n",
            proc.stdout,
        )
        self.assertNotIn("breakpoints: 800px", proc.stdout)

    def test_widths_given_replace_the_breakpoints(self):
        proc = run("breakpoint.html", "--widths", "1440,390")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("widths given: 390, 1440\n", proc.stdout)
        self.assertIn("\n390px: 59 characters", proc.stdout)
        self.assertNotIn("\n320px", proc.stdout)

    def test_each_query_form_starts_its_range_where_it_applies(self):
        self.assertEqual(
            measure.range_starts(
                [
                    "(min-width: 600px)",
                    "(max-width: 799.98px)",
                    "screen and (min-width: 62.5em)",
                    "(width >= 300px)",
                    "(width > 400px)",
                    "(width < 500px)",
                    "(width <= 700px)",
                    "(900px <= width)",
                    "(1100px < width)",
                    "(1200px > width)",
                    "(1300px >= width)",
                    "(min-width: 30rem)",
                    "print",
                    "(min-height: 999px)",
                    "(max-width: 1023px)",
                    "(min-device-width: 1400px)",
                ]
            ),
            {
                600,
                800,
                1000,
                300,
                401,
                500,
                701,
                900,
                1101,
                1200,
                1301,
                480,
                1024,
                1400,
            },
        )

    def test_widths_are_both_ends_of_each_range_within_320_to_2560(self):
        self.assertEqual(
            measure.widths({1000, 640, 200, 2600, 2560}),
            [320, 639, 640, 999, 1000, 2559, 2560],
        )
        self.assertEqual(measure.widths(set()), [320, 2560])

    def test_a_sheet_that_cannot_be_fetched_is_named(self):
        missing = pathlib.Path(FIXTURES, "missing.css").resolve().as_uri()
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(sheets.read(None, missing, ""), ([], [missing]))
        self.assertRegex(
            err.getvalue(),
            rf"^fail-open: {re.escape(missing)} is left unread: FileNotFoundError: ",
        )
        at = argparse.Namespace(
            url="u", min=50, max=75, widths=None, shown="2026-12-20"
        )
        out = measure.report(
            at,
            {"starts": set(), "unread": ["https://cdn.example/site.css"]},
            [],
        )
        self.assertTrue(
            out.endswith(
                "\n  UNREAD stylesheet https://cdn.example/site.css: its breakpoints are unknown"
            ),
            out,
        )


@contextlib.contextmanager
def sheet_read_once(css):
    served = []

    class Once(localhost.Quiet):
        @typing.override
        def do_GET(self):
            ok = not served
            served.append(self.path)
            self.send_response(200 if ok else 500)
            self.send_header("Content-Type", "text/css")
            self.end_headers()
            if ok:
                self.wfile.write(css.encode())

    with localhost.served(Once) as origin:
        yield f"{origin}/site.css"


class UnreadSheet(unittest.TestCase):
    def page(self, href):
        body = pathlib.Path(FIXTURES, "linked.html").read_text(encoding="utf8")
        page = pathlib.Path(
            self.enterContext(tempfile.TemporaryDirectory()), "page.html"
        )
        page.write_text(
            body.replace('href="linked.css"', f'href="{href}"'), encoding="utf8"
        )
        return str(page)

    def check(self, *args):
        with sheet_read_once(
            "@media (min-width: 800px) and (max-width: 999px) { p { width: 90ch } }"
        ) as href:
            page = self.page(href)
            return child.run(
                [sys.executable, SCRIPT, page, *args], timeout=RUN_TIMEOUT_S
            ), href

    def test_an_unread_sheet_with_no_widths_given_cannot_be_measured_639(self):
        proc, href = self.check()
        self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
        self.assertIn(
            f"\n  UNREAD stylesheet {href}: its breakpoints are unknown\n", proc.stdout
        )
        self.assertIn(
            f"\nThe Measure lens is unjudged: {href} went unread, so the widths between"
            " its breakpoints were never rendered; run again with --widths set to both"
            " sides of each of its breakpoints.\n",
            proc.stdout,
        )

    def test_widths_given_for_an_unread_sheet_find_the_lines_it_hid(self):
        proc, _ = self.check("--widths", "799,800,999,1000")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("\n800px: 89 characters", proc.stdout)
        self.assertNotIn("unjudged", proc.stdout)

    def test_widths_given_in_range_pass_though_a_sheet_went_unread(self):
        proc, _ = self.check("--widths", "390,1440")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            "\n1440px: 59 characters, 5 full lines in 1 block(s) — all in range",
            proc.stdout,
        )
        self.assertNotIn("unjudged", proc.stdout)

    def test_a_line_out_of_range_fails_even_where_a_sheet_went_unread(self):
        proc, _ = self.check("--max", "55")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(
            "\n320px: 59 characters, 5 full lines in 1 block(s) — 1 block(s) out of range",
            proc.stdout,
        )
        self.assertNotIn("unjudged", proc.stdout)


def today():
    return datetime.datetime.now(datetime.UTC).astimezone().date().isoformat()


class Dates(unittest.TestCase):
    def test_the_page_is_shown_on_the_date_given_and_the_report_prints_it_870(self):
        for date, code in (("2026-12-20", 0), ("2026-12-21", 1)):
            with self.subTest(date):
                proc = run("dated.html", "--widths", "390,1440", "--date", date)
                self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
                self.assertIn(f"\n  shown on {date};", proc.stdout)

    def test_with_no_date_given_the_report_prints_todays_870(self):
        before = today()
        proc = run("ok.html", "--widths", "1440")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        days = {before, today()}
        shown = re.search(r"\n  shown on (\S+);", proc.stdout)
        self.assertIsNotNone(shown, proc.stdout)
        self.assertIn(shown[1], days)

    def test_the_pages_clock_runs_on_from_the_date_given_870(self):
        proc = run(
            *("waits.html", "--widths", "1440", "--date", "2026-12-20"),
            *("--wait", "p", "--timeout", str(LOAD_MS)),
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            "\n1440px: 59 characters, 5 full lines in 1 block(s) — all in range",
            proc.stdout,
        )


LOAD_MS = 10000  # guess, #870
FILL_MS = 150  # measured: a wait of two frames missed it, #870
WIDEN_MS = 500  # guess: longer than the quiet the wait asks for, #870
WORDS = "abcd " * 72
OPENED = ", in a <details> the check opened\n"


def para(chars):
    return f'<p style="width:{chars}ch">{WORDS}</p>'


IN_RANGE, TOO_LONG = para(60), para(90)
FULL_LINES = 5
FILL_JS = (
    "<script>const fill = (left) => setTimeout(() => {"
    f" late.insertAdjacentHTML('beforeend', '{IN_RANGE}');"
    f" if (left > 1) fill(left - 1); }}, {FILL_MS});"
    " late.addEventListener('toggle', () => fill(%d), { once: true })</script>"
)
SHUT_OTHERS_JS = (
    "<script>const all = [...document.querySelectorAll('details')];"
    "for (const d of all) d.addEventListener('toggle', () => {"
    " if (d.open) for (const o of all) if (o !== d) o.open = false; });</script>"
)


SHUT_SIBLINGS_JS = SHUT_OTHERS_JS.replace(
    "o !== d)", "o !== d && o.parentNode === d.parentNode)"
)
SHUT_ITSELF_JS = (
    "<script>const d = document.querySelector('details');"
    "d.addEventListener('toggle', () => { d.open = false; })</script>"
)
GROW_S = 60  # guess: past the 3 s a settle waits, #870
ADDED = 24  # guess, #870
LINE_READS_MOST = 330  # measured 319, #975


TALL = '<div style="height: 1500px"></div>'
TOO_LONG_LATE = (
    "<style>.late { visibility: hidden } .late.in { visibility: visible }</style>"
    f'<p class="late" style="width:90ch">{WORDS}</p>'
)
REVEAL = "for (const s of seen) if (s.isIntersecting) s.target.classList.add('in');"


def reveal_js(on_seen):
    return (
        "<script>const o = new IntersectionObserver((seen) => {"
        f" {on_seen} }}); o.observe(document.querySelector('.late'))</script>"
    )


def details(inner, *, summary="<summary>More</summary>", attrs=""):
    return f"<details {attrs}>{summary}{inner}</details>"


def in_page(folder, body):
    page = pathlib.Path(folder, "page.html")
    page.write_text(
        '<!doctype html><meta charset="utf-8">'
        "<style>body { margin: 8px; font: 16px/1.5 monospace }</style>" + body,
        encoding="utf8",
    )
    return page


class DetailsCounted(unittest.TestCase):
    @classmethod
    @typing.override
    def setUpClass(cls):
        cls.browser = cls.enterClassContext(measure.runner.chromium())

    def counted(self, body):
        with (
            tempfile.TemporaryDirectory() as folder,
            measure.reveal.open_watched(
                self.browser,
                in_page(folder, body).as_uri(),
                width=1440,
                timeout=LOAD_MS,
            ) as page,
        ):
            return measure.count(page, 50, 75)

    def full_lines(self, body):
        got = self.counted(body)
        self.assertEqual((got["out"], got["unread"]), ([], []))
        return got["lines"]

    def test_text_revealed_on_scroll_in_a_closed_details_is_counted_1076(self):
        got = self.counted(details(TALL + TOO_LONG_LATE) + reveal_js(REVEAL))
        self.assertEqual([b["opened"] for b in got["out"]], [True])
        self.assertEqual(got["not_judged"], [])

    def test_text_never_revealed_in_a_closed_details_is_listed_1076(self):
        got = self.counted(details(TALL + TOO_LONG_LATE) + reveal_js(""))
        self.assertEqual(
            got["not_judged"], [["details > p.late", measure.reveal.STILL_HIDDEN]]
        )
        code, why = measure.verdict(None, {"unread": []}, [(390, got)])
        self.assertEqual(code, 6, why)

    def test_the_page_s_own_scroll_revealed_text_is_counted_or_listed_1076(self):
        got = self.counted(TALL + TOO_LONG_LATE + reveal_js(REVEAL))
        self.assertEqual([b["opened"] for b in got["out"]], [False])
        got = self.counted(TALL + TOO_LONG_LATE + reveal_js(""))
        self.assertEqual([subject for subject, _ in got["not_judged"]], ["p.late"])

    def test_only_running_text_left_uncounted_is_listed_1076(self):
        faded = (
            "<style>.late { opacity: 0 } .late.in { opacity: 1 }</style>"
            f'{TALL}<p class="late" style="width:60ch">{WORDS}</p>'
            + reveal_js(
                "for (const s of seen) s.target.classList.toggle('in', s.isIntersecting);"
            )
        )
        hidden_nav = (
            "<style>.late { visibility: hidden }</style>"
            f'{TALL}<nav><a class="late" href="#a">Home</a></nav>' + reveal_js("")
        )
        for name, body in (("faded", faded), ("nav", hidden_nav)):
            with self.subTest(name):
                self.assertEqual(self.counted(body)["not_judged"], [])

    def test_a_details_the_page_shuts_on_scroll_is_still_counted_1076(self):
        shuts = (
            "<script>addEventListener('scroll', () =>"
            " { document.querySelector('details').open = false; })</script>"
        )
        got = self.counted(details(TALL + TOO_LONG) + shuts)
        self.assertEqual([b["opened"] for b in got["out"]], [True])

    def lines_and_measurements(self, body, setup="() => {}"):
        with (
            tempfile.TemporaryDirectory() as folder,
            measure.conditions.open_page(
                self.browser, in_page(folder, body).as_uri(), width=1440
            ) as page,
        ):
            page.evaluate("""() => {
              const own = Range.prototype.getClientRects;
              window.measured = 0;
              Range.prototype.getClientRects = function () { measured++; return own.call(this); };
            }""")
            page.evaluate(setup)
            blocks = page.evaluate(measure.LINES_JS, None)
            return [
                [line["text"] for line in b["lines"]] for b in blocks
            ], page.evaluate("measured")

    def test_each_line_is_read_as_it_is_drawn_975(self):
        cases = (
            (
                "wrapped",
                "",
                "one two three four five",
                ["one two", "three four", "five"],
            ),
            (
                "a long word",
                "overflow-wrap: anywhere",
                "abcdefghijklmno pq",
                ["abcdefghij", "klmno pq"],
            ),
            ("a br", "", "one<br>two", ["one", "two"]),
            ("spaces", "", "  one \n\t two  ", ["one two"]),
            (
                "kept spaces",
                "white-space: break-spaces",
                "one   two  three",
                ["one two", "three"],
            ),
            (
                "inline",
                "",
                "on<b>e tw</b>o <u>three</u> for",
                ["one two", "three for"],
            ),
            (
                "raised",
                "line-height: 3",
                "one <sup>2</sup> three",
                ["one 2", "three"],
            ),
            ("soft hyphen", "", "seven\u00adteen up", ["seventeen", "up"]),
            ("broken at it", "", "abcdefg\u00adhijklm", ["abcdefg-", "hijklm"]),
            ("marks", "", "e\u0301a o\u0308b", ["e\u0301a o\u0308b"]),
            ("both ways", "", "ab \u05d0\u05d1 cd", ["ab \u05d0\u05d1 cd"]),
        )
        got, _ = self.lines_and_measurements(
            "".join(
                f'<p style="font: 20px monospace; width: 10ch; {style}">{text}</p>'
                for _, style, text, _ in cases
            )
        )
        self.assertEqual(
            dict(zip([name for name, *_ in cases], got, strict=True)),
            {name: want for name, _, _, want in cases},
        )

    def test_text_down_the_page_is_read_as_its_letters_are_one_at_a_time_975(self):
        body = '<p style="font: 20px monospace; writing-mode: vertical-rl">one two</p>'
        split = """() => {
          let letters = document.querySelector('p').firstChild;
          while (letters.length > 1) letters = letters.splitText(1);
        }"""
        self.assertEqual(
            self.lines_and_measurements(body)[0],
            self.lines_and_measurements(body, split)[0],
        )

    def test_a_line_is_measured_whole_and_not_letter_by_letter_975(self):
        words = "word " * 200
        (lines,), measured = self.lines_and_measurements(
            f'<p style="font: 20px monospace; width: 60ch">{words}</p>'
        )
        self.assertEqual(len(lines), 17)
        self.assertLess(measured, LINE_READS_MOST)

    def test_what_a_closed_details_holds_is_counted_once_870(self):
        self.assertEqual(self.full_lines(IN_RANGE), FULL_LINES)
        for name, body, blocks in (
            ("one", details(IN_RANGE), 2),
            ("open at load", details(IN_RANGE, attrs="open"), 2),
            ("no summary of its own", details(IN_RANGE, summary=""), 2),
            ("nested", details(IN_RANGE + details(IN_RANGE)), 3),
            (
                "open inside a closed one",
                details(details(IN_RANGE, attrs="open")),
                2,
            ),
            ("bare text", f'<div style="width:60ch">{details(WORDS)}</div>', 2),
            (
                "summary hidden once open",
                "<style>details[open] summary { display: none }</style>"
                + details(IN_RANGE),
                2,
            ),
            (
                "a summary with no box",
                details(
                    IN_RANGE, summary='<summary style="display:contents">More</summary>'
                ),
                2,
            ),
            (
                "below the fold of an inner scroller",
                "<style>body { overflow: hidden } main { height: 80vh; overflow-y: auto }</style>"
                f'<main><div style="height: 2000px"></div>{details(IN_RANGE)}</main>',
                2,
            ),
            (
                "widened by an animation",
                "<style>@keyframes widen { from { width: 20ch } to { width: 60ch } }"
                f" .slow {{ width: 60ch; animation: widen {WIDEN_MS}ms }}</style>"
                + details(f'<div class="slow">{WORDS}</div>'),
                2,
            ),
            ("filled late", details("", attrs="id=late") + FILL_JS % 1, 2),
            ("filled in steps", details("", attrs="id=late") + FILL_JS % 3, 4),
        ):
            with self.subTest(name):
                self.assertEqual(self.full_lines(IN_RANGE + body), blocks * FULL_LINES)

    def test_each_member_of_a_name_group_is_counted_once_870(self):
        for is_open in (None, 0, 1, 2):
            with self.subTest(open_at_load=is_open):
                body = "".join(
                    details(
                        IN_RANGE + details(IN_RANGE),
                        attrs="name=faq" + (" open" if n == is_open else ""),
                    )
                    for n in range(3)
                )
                self.assertEqual(self.full_lines(body), 6 * FULL_LINES)

    def test_a_group_within_a_member_of_another_is_counted_once_870(self):
        inner = details(IN_RANGE, attrs="name=inner") * 3
        for name, attrs in (("open", "name=outer open"), ("closed", "name=outer")):
            with self.subTest(name):
                body = details(inner, attrs=attrs) + details(
                    IN_RANGE, attrs="name=outer"
                )
                self.assertEqual(self.full_lines(body), 4 * FULL_LINES)

    def test_details_a_script_shuts_on_each_other_are_each_counted_870(self):
        self.assertEqual(
            self.full_lines(details(IN_RANGE) * 3 + SHUT_OTHERS_JS), 3 * FULL_LINES
        )

    def test_a_details_another_hides_as_it_opens_is_read_with_that_one_shut_870(self):
        menu = '<details class="menu"><summary>Menu</summary></details>'
        main = f"<main>{details(IN_RANGE) * 2}</main>"
        for name, extra in (
            (
                "display",
                "<style>.menu[open] ~ main { display: none }</style>",
            ),
            (
                "visibility",
                "<style>.menu[open] ~ main { visibility: hidden }</style>",
            ),
            (
                "aria-hidden set by a script",
                "<script>const m = document.querySelector('.menu');"
                "m.addEventListener('toggle', () =>"
                " m.nextElementSibling.setAttribute('aria-hidden', m.open))</script>",
            ),
        ):
            with self.subTest(name):
                self.assertEqual(self.full_lines(menu + main + extra), 2 * FULL_LINES)

    def test_a_details_nested_in_one_a_script_shuts_is_read_870(self):
        nested = details(details(IN_RANGE))
        self.assertEqual(self.full_lines(nested * 2 + SHUT_SIBLINGS_JS), 2 * FULL_LINES)

    def test_a_details_that_cannot_be_read_open_is_named_870(self):
        replace = (
            "<script>const d = document.querySelector('details');"
            "d.addEventListener('toggle', () => d.replaceWith(d.lastChild))</script>"
        )
        for name, body, lines, why in (
            (
                "shut by a script",
                details(TOO_LONG) + SHUT_ITSELF_JS,
                1,
                "was shut or hidden by the page as it opened",
            ),
            (
                "replaced by a script",
                details(TOO_LONG) + replace,
                1,
                "was replaced by the page as it opened",
            ),
            (
                "still changing, beside one that is not",
                "<style>@keyframes grow { from { height: 0 } to { height: 90px } }"
                f" .slow {{ animation: grow {GROW_S}s }}</style>"
                + details(f'<div class="slow"></div>{IN_RANGE}')
                + details(IN_RANGE, summary="<summary>Still</summary>"),
                3,
                "was still changing when the wait for it ran out",
            ),
        ):
            with self.subTest(name):
                got = self.counted(IN_RANGE + body)
                self.assertEqual(got["lines"], lines * FULL_LINES)
                self.assertEqual(
                    got["unread"], [f'<details> with summary "More" {why}']
                )

    def test_a_page_that_rebuilds_its_details_keeps_what_was_counted_outside_870(self):
        got = self.counted(
            TOO_LONG
            + "<main></main><script>const main = document.querySelector('main');"
            f"const build = () => {{ main.innerHTML = `{details(IN_RANGE)}`;"
            " main.firstChild.addEventListener('toggle', build); }; build();</script>"
        )
        self.assertEqual([len(b["bad"]) for b in got["out"]], [4])
        self.assertEqual(
            got["unread"][-1],
            "every <details> not named: the page replaces each as it opens",
        )

    def test_a_page_that_adds_a_details_for_ever_ends_870(self):
        got = self.counted(
            details("") + "<script>addEventListener('toggle', (e) => {"
            " if (e.target.open) e.target.insertAdjacentHTML('beforeend',"
            " '<details><summary>More</summary></details>'); }, true)</script>"
        )
        self.assertEqual(
            got["unread"],
            ["every <details> not named: the page adds more as each opens"],
        )

    def test_a_name_group_a_script_adds_as_one_opens_is_read_870(self):
        group = "".join(details(IN_RANGE, attrs="name=late") for _ in range(ADDED))
        body = (
            details("", attrs="id=late")
            + "<script>late.addEventListener('toggle', () =>"
            f" late.insertAdjacentHTML('beforeend', `{group}`), {{ once: true }})</script>"
        )
        self.assertEqual(self.full_lines(body), ADDED * FULL_LINES)


class DetailsReported(unittest.TestCase):
    def measured(self, body, widths="1440"):
        with tempfile.TemporaryDirectory() as folder:
            return run(
                str(in_page(folder, body)),
                *("--timeout", str(LOAD_MS), "--widths", widths),
            )

    def test_a_line_too_long_is_marked_only_where_a_details_was_opened_870(self):
        fault = "  {} (16px): 4 line(s) at 89 characters{}"
        for name, body, line in (
            ("inside", details(TOO_LONG), fault.format("details > p", OPENED)),
            ("outside", TOO_LONG + details(IN_RANGE), fault.format("p", "\n")),
        ):
            with self.subTest(name):
                proc = self.measured(body)
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn(line, proc.stdout)

    def test_a_page_whose_only_text_is_in_a_closed_details_is_measured_870(self):
        proc = self.measured(details(IN_RANGE))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(f"\n1440px: 59 characters, {FULL_LINES} full lines", proc.stdout)

    def test_a_details_nobody_can_open_at_a_width_stays_closed_870(self):
        for rule in ("details", "summary"):
            with self.subTest(rule):
                proc = self.measured(
                    f"<style>@media (min-width: 1000px) {{ {rule} {{ display: none }} }}</style>"
                    + IN_RANGE
                    + details(TOO_LONG),
                    "900,1440",
                )
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn(f"4 line(s) at 89 characters{OPENED}", proc.stdout)
                self.assertIn(
                    f"\n1440px: 59 characters, {FULL_LINES} full lines in 1 block(s) — all in range",
                    proc.stdout,
                )

    def test_every_details_is_put_back_before_the_next_width_870(self):
        body = (
            IN_RANGE
            + details(TOO_LONG)
            + details(TOO_LONG, attrs="name=faq")
            + details(TOO_LONG, attrs="name=faq open")
        )
        sections = []
        for widths in ("1440", "900,1440"):
            proc = self.measured(body, widths)
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            sections.append(proc.stdout[proc.stdout.index("\n1440px: ") :])
        alone, after = sections
        self.assertEqual(alone.count(OPENED), 2, alone)
        self.assertEqual(after, alone)

    def test_a_failed_face_used_only_in_a_closed_details_is_named_870(self):
        proc = self.measured(
            "<style>@font-face { font-family: Gone; src: url(gone.ttf) }"
            " details p { font-family: Gone, monospace }</style>"
            + IN_RANGE
            + details(IN_RANGE)
        )
        self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
        self.assertIn("the web face Gone never loaded", proc.stdout)

    def test_a_details_that_went_unread_leaves_the_lens_unjudged_870(self):
        proc = self.measured(IN_RANGE + details(TOO_LONG) + SHUT_ITSELF_JS)
        self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
        self.assertIn(
            '\n  UNREAD <details> with summary "More" was shut or hidden by the page as it opened\n',
            proc.stdout,
        )
        self.assertIn("The Measure lens is unjudged: a <details>", proc.stdout)


class Arguments(unittest.TestCase):
    def usage(self, *args):
        proc = run(*args)
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        return proc.stderr

    def test_a_missing_file_and_a_bad_range_are_usage_errors_that_name_the_fault(self):
        self.assertIn("no such file: ", self.usage("nothing.html"))
        self.assertIn(
            "--min 80 and --max 70 make no range",
            self.usage("ok.html", "--min", "80", "--max", "70"),
        )
        self.assertIn(
            "--widths wants whole px, e.g. 390,1440 — got 'wide'",
            self.usage("ok.html", "--widths", "wide"),
        )
        self.assertIn(
            "--widths wants widths above 0", self.usage("ok.html", "--widths", "0,390")
        )
        for date in ("2026-13-01", "tomorrow", "20261220"):
            self.assertIn(
                f"--date: wants a day as YYYY-MM-DD, e.g. 2026-12-20 — got {date!r}",
                self.usage("ok.html", "--date", date),
            )


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
