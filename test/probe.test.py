import contextlib
import functools
import io
import itertools
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time
import unittest
import unittest.mock
import urllib.parse

import numpy as np
from playwright.sync_api import Error as PlaywrightError

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402
import roomy  # noqa: E402
from progress_lines import counted, ticks  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "probe.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "probe")
RUNNER = os.path.join(FIXTURES, "runner.html")
TABLE = os.path.join(FIXTURES, "runner.table")
CASCADE = pathlib.Path(FIXTURES, "cascade.html").resolve().as_uri()
WIDTHS = pathlib.Path(FIXTURES, "cascade-widths.html").resolve().as_uri()
SCRIPTED = pathlib.Path(FIXTURES, "cascade-script.html").resolve().as_uri()
PREFILTER = pathlib.Path(FIXTURES, "cascade-prefilter.html").resolve().as_uri()
BREAKPOINTS = pathlib.Path(FIXTURES, "cascade-breakpoints.html").resolve().as_uri()
PSEUDO = pathlib.Path(FIXTURES, "cascade-pseudo.html").resolve().as_uri()
SHADOW_ROOT = pathlib.Path(FIXTURES, "shadow-root.html").resolve().as_uri()
HOST = pathlib.Path(FIXTURES, "cascade-host.html").resolve().as_uri()
ALIKE = pathlib.Path(FIXTURES, "cascade-alike.html").resolve().as_uri()
HOST_SCRIPT = pathlib.Path(FIXTURES, "cascade-host-script.html").resolve().as_uri()
NESTED = pathlib.Path(FIXTURES, "cascade-nested.html").resolve().as_uri()
LABELS = pathlib.Path(FIXTURES, "labels.html").resolve().as_uri()
CONTAINER = pathlib.Path(FIXTURES, "cascade-container.html").resolve().as_uri()
QUERIES = pathlib.Path(FIXTURES, "cascade-queries.html").resolve().as_uri()
CONTAINERS = pathlib.Path(FIXTURES, "cascade-containers.html").resolve().as_uri()
NAMES = pathlib.Path(FIXTURES, "cascade-names.html").resolve().as_uri()
ATTRIBUTE = pathlib.Path(FIXTURES, "cascade-attribute.html").resolve().as_uri()
LINKED = pathlib.Path(FIXTURES, "cascade-linked.html").resolve().as_uri()
ODD = pathlib.Path(FIXTURES, "cascade-linked-odd.html").resolve().as_uri()
POLICY = pathlib.Path(FIXTURES, "cascade-policy.html").resolve().as_uri()
QUIRKS = pathlib.Path(FIXTURES, "cascade-linked-quirks.html").resolve().as_uri()
CONDITIONS = (
    pathlib.Path(HERE, "fixtures", "drivers", "conditions.html").resolve().as_uri()
)
SWEEP = ["--widths", "320-1920", "--step", "400"]


SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

probe = siblings.load(SCRIPTS, "probe.py")
runner = siblings.load(SCRIPTS, "runner.py")
conditions = siblings.load(SCRIPTS, "conditions.py")
page_reading = siblings.load(SCRIPTS, "page-reading.py")
browser = child.per_process(runner.chromium)


RUN_TIMEOUT_S = 120  # guess, #300


def run(*args):
    return child.run([sys.executable, SCRIPT, *args], timeout=RUN_TIMEOUT_S)


def declaring(out):

    def run_at(text, *args):
        given = []
        if text is not None:
            path = os.path.join(out, "parts-declared.json")
            pathlib.Path(path).write_text(text, encoding="utf8")
            given = ["--parts", path]
        return run(RUNNER, "--table", TABLE, "--out", out, *given, *args, *SWEEP)

    return run_at


def results(url, table, parts=None):
    page = browser().new_page()
    try:
        page.goto(url)
        conditions.settle(page)
        return probe.read(page, probe.parse(table), parts)
    finally:
        page.close()


def values(url, table, parts=None):
    return [
        {s.subject: (s.value, s.verdict) for s in r.subjects}
        for r in results(url, table, parts)
    ]


class OneCopy(unittest.TestCase):
    def test_probe_and_this_suite_share_one_page_reading_and_conditions(self):  # #562
        self.assertIs(probe.page_reading, page_reading)
        self.assertIs(probe.conditions, conditions)


class TheTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp()
        cls.addClassCleanup(shutil.rmtree, cls.out)
        cls.r = run(
            RUNNER, "--table", TABLE, "--out", cls.out, "--part", "hero=.hero", *SWEEP
        )
        with open(os.path.join(cls.out, "probe.json"), encoding="utf8") as fh:
            cls.got = json.load(fh)

    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(
            list(self.got),
            [
                "url",
                "run_at",
                "gating",
                "step",
                "devices",
                "span",
                "heights",
                "parts",
                "looping_animations",
                "answers",
                "findings",
                "widths",
            ],
        )

    def test_each_width_prints_one_stderr_line_834(self):
        self.assertEqual(
            ticks(self.r.stderr, "probe"),
            [f"probe: width {n}" for n in counted(len(self.got["widths"]))],
        )
        self.assertEqual(ticks(self.r.stdout, "probe"), [])

    def test_names_exactly_the_planted_misses_300(self):
        misses = {
            (f["id"], m["subject"], m["value"], m["from"], m["to"])
            for f in self.got["findings"]
            for m in f["misses"]
        }
        self.assertEqual(
            misses,
            {
                ("T-SIZE", "p#fine", "14px", 320, 720),
                ("T-SIZE", "p#gappy", "14px", 320, 320),
                ("T-SIZE", "p#gappy", "14px", 1520, 1920),
                ("T-CAPS", "span#tight", "normal", 320, 1920),
                ("T-CAPS", "span#edge", "0.5px", 320, 1920),
                ("T-NAV", "css:nav a", 5, 720, 1920),
                ("T-PWD", "input#saved-pwd", "hunter2", 320, 1920),
                ("T-ROLE", "div#chip", "16px", 320, 1920),
                ("T-FONT", "Blocking normal normal", "block", 320, 1920),
                ("T-XH", "p#xh-low", 0.3, 320, 1920),
                ("T-SHADOW", "css:.card", 3, 320, 1920),
                ("T-INK", "p#loud", 0.2026, 320, 1920),
                ("T-AUTH", "p#raw", "12px", 320, 1920),
                ("T-PART", "h1#hero", "400", 320, 1920),
            },
        )

    def test_answers_one_finding_per_record_id(self):
        self.assertEqual(
            self.got["answers"],
            {
                **{
                    i: "fail"
                    for i in (
                        "T-SIZE",
                        "T-CAPS",
                        "T-NAV",
                        "T-PWD",
                        "T-ROLE",
                        "T-FONT",
                        "T-XH",
                        "T-SHADOW",
                        "T-INK",
                        "T-AUTH",
                        "T-PART",
                    )
                },
                "T-META": "pass",
                "T-VAR": "pass",
                "T-NONE": "no match",
            },
        )
        self.assertFalse(any(f["unjudged"] for f in self.got["findings"]))

    def test_exits_1_and_prints_each_miss_with_its_widths(self):
        self.assertEqual(self.r.returncode, 1, self.r.stderr)
        self.assertIn(
            "T-SIZE: fail\n  miss, 320–720 px: p#fine style:font-size 14px: not >= 16px (at 320 px)",
            self.r.stdout,
        )
        self.assertIn("T-NONE: no match", self.r.stdout)
        self.assertIn("NOT A GATING SWEEP", self.r.stdout)
        self.assertEqual(
            [w["width"] for w in self.got["widths"]], [320, 720, 1120, 1520, 1920]
        )
        self.assertFalse(self.got["gating"])

    def test_a_table_the_page_meets_exits_0(self):
        with tempfile.TemporaryDirectory() as out:
            table = os.path.join(out, "pass.table")
            with open(table, "w", encoding="utf8") as fh:
                fh.write("T-VAR | css:.gap | style:margin-top | = 12px\n")
            r = run(RUNNER, "--table", table, "--out", out, *SWEEP)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("T-VAR: pass", r.stdout)


class Reads(unittest.TestCase):
    def test_a_resolved_read_beside_other_selections_reads_as_alone_866(self):
        page = (
            "data:text/html,<style>:root{--m:40rem}p{max-width:var(--m)}</style>"
            "<p id=a>a</p><a>b</a><b>c</b>"
        )
        alone = "A | css:p | resolved:max-width | = 40rem\n"
        others = "B | css:a | tag | = a\nC | css:b | tag | = b\n"
        (got,) = values(page, alone)
        self.assertEqual(got, {"p#a": ("40rem", "pass")})
        self.assertEqual(values(page, alone + others)[0], got)

    def test_the_line_under_a_text_is_read_however_it_is_drawn_960(self):
        links = {
            "own": "",
            "bold": "text-decoration-color: #ccc",
            "atomic": "",
            "border": "text-decoration: none; border-bottom: 2px dotted #ccc",
            "row": "text-decoration: none; border-bottom: 2px solid; display: block",
            "after": "text-decoration: none; position: relative",
            "grown": "text-decoration: none; position: relative",
            "none": "text-decoration: none",
        }
        inner = {
            "bold": "<b>guide</b>",
            "atomic": '<span style="display: inline-block">guide</span>',
        }
        page = "data:text/html," + urllib.parse.quote(
            "<style>body { font: 20px sans-serif; color: #000 } a { color: #767676 }"
            '#after::after, #grown::after { content: ""; position: absolute; left: 0; bottom: 0; width: 100%; height: 1px; background: red }'
            "#grown::after { transform: scaleX(0) }</style>"
            + "".join(
                f'<p>See <a id="{k}" href="#x" style="{css}">{inner.get(k, "guide")}</a></p>'
                for k, css in links.items()
            )
        )
        drawn, weight, line, contrast, around = (
            {k.removeprefix("a#"): v for k, (v, _) in got.items()}
            for got in values(
                page,
                "A | css:a | underline:drawn | present\n"
                "B | css:a | underline:weight | present\n"
                "C | css:a | underline:line | present\n"
                "D | css:a | underline:contrast | present\n"
                "E | css:a | around-contrast | present\n",
            )
        )
        self.assertEqual(
            drawn,
            {
                "own": 1,
                "bold": 1,
                "atomic": 0,
                "border": 1,
                "row": 0,
                "after": None,
                "grown": 0,
                "none": 0,
            },
        )
        self.assertEqual((weight["own"], weight["border"]), ("2px", "2px"))
        self.assertEqual((line["own"], line["border"]), ("solid", "dotted"))
        self.assertAlmostEqual(contrast["own"], 4.54, 2)
        self.assertAlmostEqual(contrast["bold"], 1.61, 2)
        self.assertAlmostEqual(around["own"], 4.62, 2)

    def test_a_var_reads_resolved_and_authored_reads_the_sheet(self):
        style, authored = values(
            CASCADE,
            "A | css:#inline-wins, #var-short | style:margin-top | = 0px\n"
            "B | css:#inline-wins, #var-short | authored:margin-top | = x\n",
        )
        self.assertEqual(style["p#inline-wins"][0], "20px")
        self.assertEqual(style["p#var-short"][0], "12px")
        self.assertEqual(authored["p#var-short"][0], "var(--gap) 0")

    def test_a_shorthand_reads_as_the_sheet_sets_it_whatever_else_is_read_975(self):
        line = "A | css:#var-short, #long-after | authored:margin | present\n"
        beside = "B | css:p | authored:margin-top | present\n"
        for table in (line, line + beside):
            self.assertEqual(
                values(CASCADE, table)[0],
                {
                    "p#var-short": ("var(--gap) 0", "pass"),
                    "p#long-after": ("var(--gap) 0", "pass"),
                },
                table,
            )

    def test_authored_takes_the_declaration_the_cascade_picks(self):
        got = values(
            CASCADE,
            "A | css:#layered, #imp, #inherits | authored:color | = x\n"
            "B | css:#spec, #plain-short | authored:padding-top | = x\n"
            "C | css:#inline-wins, #important, #ua | authored:margin-top | = x\n"
            "D | css:#plain-short | authored:padding-left | = x\n"
            "E | css:#ua | authored:display | = x\n",
        )
        self.assertEqual(
            [{k: v[0] for k, v in line.items()} for line in got],
            [
                {
                    "p#layered": "rgb(1, 2, 3)",
                    "p#imp": "rgb(9, 9, 9)",
                    "p#inherits": "",
                },
                {"p#spec": "8px", "p#plain-short": "4px"},
                {"p#inline-wins": "20px", "p#important": "var(--gap)", "p#ua": ""},
                {"p#plain-short": "8px"},
                {"p#ua": ""},
            ],
        )

    def test_an_authored_read_leaves_the_page_as_it_found_it(self):
        page = browser().new_page()
        try:
            page.goto(CASCADE)
            probe.read(page, probe.parse("A | css:p | authored:color | = x"))
            self.assertFalse(page.evaluate(f"'{probe.STASH}' in window"))
        finally:
            page.close()

    def test_the_x_height_ruler_leaves_every_label_as_a_read_without_it_833(self):
        (measured,) = values(LABELS, "A | css:p | xheight | present")
        (plain,) = values(LABELS, "A | css:p | text | present")
        self.assertEqual(
            (list(measured), list(plain)),
            (["div.wrap > p:nth-of-type(1)", "div.wrap > p:nth-of-type(2)"],) * 2,
        )

    def test_line_reads_count_the_whole_element_or_its_own_text_874(self):
        page = (
            "data:text/html,<style>li{width:9em;font:16px monospace}</style>"
            "<ul><li id=own>one<p>two<br>three</p></li><li id=none><p>four</p></li></ul>"
        )
        got = values(
            page,
            "A | css:li | lines | >= 1\n"
            "B | css:li | own-lines | >= 1\n"
            "C | css:li | measure | present\n",
        )
        self.assertEqual(
            got,
            [
                {"li#own": (3, "pass"), "li#none": (1, "pass")},
                {"li#own": (1, "pass"), "li#none": (0, "miss")},
                {"li#own": (None, "miss"), "li#none": (None, "miss")},
            ],
        )

    def test_a_letters_read_counts_letters_of_any_script_and_no_digit_or_sign_891(self):
        (got,) = values(
            "data:text/html;charset=utf-8,<p id=area>85 m² <b>net</b>, 7½ + Ⅳ</p>"
            "<p id=meal>朝食は7時</p><p id=none>£12.50</p>",
            "A | css:p | letters | >= 1\n",
        )
        self.assertEqual(
            got, {"p#area": (4, "pass"), "p#meal": (4, "pass"), "p#none": (0, "miss")}
        )

    def test_a_letters_read_leaves_out_a_hidden_label_1101(self):
        (got,) = values(
            "data:text/html;charset=utf-8,<style>.vh{position:absolute;width:1px;height:1px;"
            "overflow:hidden;clip-path:inset(50%)}</style><p id=labelled>"
            "<span class=vh>Price per night: </span>£12.50</p><p id=drawn>Price per night</p>"
            "<p id=unrevealed><span style=opacity:0>Price per night</span></p>"
            "<p id=picked><select><option>Alpha room</option><option>Bo</option></select></p>"
            "<p id=listed><select multiple><option>Alpha</option><option>Bo</option></select></p>"
            "<p id=typed><textarea>Alpha room</textarea></p>",
            "A | css:p | letters | >= 1\n",
        )
        self.assertEqual(
            got,
            {
                "p#labelled": (0, "miss"),
                "p#drawn": (13, "pass"),
                "p#unrevealed": (13, "pass"),
                "p#picked": (9, "pass"),
                "p#listed": (7, "pass"),
                "p#typed": (9, "pass"),
            },
        )

    def test_a_written_width_is_the_page_s_own_not_the_drawn_one_1101(self):
        styles = {
            "half": "border-left: 1.5px solid",
            "token": "border-left: var(--w) solid red",
            "logical": "border-inline-start: 1.5px solid",
            "turned": "direction: rtl; border-inline-end: 1.5px solid",
            "em": "font-size: 15px; border-left: 0.1em solid",
            "zoomed": "zoom: .9; border: 1px solid",
            "thin": "border: thin solid",
            "bare": "border-style: solid",
            "none": "border: 2px none",
            "sum": "border-left: calc( 2px - .5px ) solid",
            "coloured": "border-left: var(--c) var(--w) solid",
            "outranked": "",
            "over": "border: 1px solid; border-inline-start: 2px solid",
            "reset": "border-width: 0; border-style: solid; border-inline-width: 1px",
            "sides": "border: solid; border-width: 1px 1px 1px var(--two)",
        }
        (got,) = values(
            "data:text/html,<style>:root{--w:1.5px;--c:rgb(0 0 0);--two:2px}"
            "@layer a{[id=outranked]{border-left:5px solid!important}}"
            "[id=outranked]{border-left-width:1px!important}</style>"
            + "".join(f"<div id={k} style='{v}'>a</div>" for k, v in styles.items()),
            "A | css:div | written:border-left-width | present\n",
        )
        self.assertEqual(
            {k.removeprefix("div#"): v for k, (v, _) in got.items()},
            {
                "half": "1.5px",
                "token": "1.5px",
                "logical": "1.5px",
                "turned": "1.5px",
                "em": "1.5px",
                "zoomed": "1px",
                "thin": "1px",
                "bare": "3px",
                "none": "0px",
                "sum": "1.5px",
                "coloured": "1.5px",
                "outranked": "5px",
                "over": "2px",
                "reset": "1px",
                "sides": "2px",
            },
        )

    def test_the_sheet_and_cascade_reads_follow_each_import_once_1101(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, css in (
                (
                    "a",
                    '@import "b.css";\n@import "gone.css";\n#a { color: rgb(1, 2, 3); }',
                ),
                (
                    "b",
                    '@import "a.css";\n@import "c.css";\n#b { color: rgb(4, 5, 6); }',
                ),
                ("c", "#c { color: rgb(7, 8, 9); }"),
            ):
                pathlib.Path(folder, f"{name}.css").write_text(css, encoding="utf8")
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>@import url(a.css) (min-width: 1px);</style>"
                '<p id="a">Text</p><p id="b">Text</p><p id="c">Text</p>',
                encoding="utf8",
            )
            table = "A | sheet | decl:color | present\nB | css:p | authored:color | present\n"
            with localhost.served(directory=folder) as base:
                for url in (page.as_uri(), f"{base}/p.html"):
                    with (
                        self.subTest(url),
                        contextlib.redirect_stderr(io.StringIO()) as said,
                    ):
                        sheet, cascade = results(url, table)
                        self.assertEqual(
                            sorted((s.subject, s.value) for s in sheet.subjects),
                            [
                                (f"#{n} @ (min-width: 1px)", f"rgb({rgb})")
                                for n, rgb in zip(
                                    "abc",
                                    ("1, 2, 3", "4, 5, 6", "7, 8, 9"),
                                    strict=True,
                                )
                            ],
                        )
                        self.assertEqual(
                            {s.subject: s.value for s in cascade.subjects},
                            {
                                "p#a": "rgb(1, 2, 3)",
                                "p#b": "rgb(4, 5, 6)",
                                "p#c": "rgb(7, 8, 9)",
                            },
                        )
                        if url.startswith("file:"):
                            self.assertIn("gone.css is left out", said.getvalue())

    def test_only_an_open_details_counts_the_lines_under_its_summary_874(self):
        for state, want in (("", 2), (" open", 4)):
            with self.subTest(state):
                (got,) = values(
                    f"data:text/html,<div id=w>one<details{state}><summary>two</summary>"
                    "<div><h3>three</h3>four</div></details></div>",
                    "A | css:#w | lines | >= 1",
                )
                self.assertEqual(got, {"div#w": (want, "pass")})

    def test_a_measure_counts_only_lines_whose_text_runs_on_874(self):
        wraps = "aaaa bbbb cccc dddd"
        style = "div,p{width:10ch;margin:0;font:16px monospace}"
        for name, body, want in (
            ("one paragraph", wraps, 10),
            ("one-line blocks", "<div>aa</div><div>bb</div><div>cc</div>", None),
            (
                "short blocks around a wrapped one",
                f"<div>a</div><div>{wraps}</div><div>b</div>",
                10,
            ),
            ("a run cut by a nested paragraph", "aa<p>long</p>bb<p>long</p>cc", None),
            ("an inline child", "aaaa <b>bbbb</b> cccc dddd", 9),
            *(
                (name, f"aaaa bbbb<i style='{css}'></i> cccc dddd", 9)
                for name, css in (
                    ("a hidden child", "display:none"),
                    ("a child with no box", "display:contents"),
                    ("an inline block", "display:inline-block"),
                    ("a floated child", "float:right"),
                    ("an absolute child", "position:absolute"),
                    ("a fixed child", "position:fixed"),
                )
            ),
            *(
                (name, f"aaaa bbbb<{tag} style='{css}'>x</{tag}> cccc dddd", 9)
                for name, tag, css in (
                    ("a hidden paragraph", "p", "display:none"),
                    ("a floated paragraph", "p", "float:right;width:0"),
                    ("an absolute quotation", "blockquote", "position:absolute"),
                )
            ),
            ("lines ended by br", "aa<br>bb<br>cc", None),
            ("a br that is not drawn", "aaaa bbbb<br style='display:none'> cccc", 9),
            (
                "a badge after a word",
                "aa<i style='position:absolute;top:99px'>bb</i>",
                None,
            ),
            ("a floated word", "aa<i style='float:left;margin-top:40px'>bb</i>", None),
            ("ruby text", "aaaa <ruby>bbbb</ruby> cccc dddd", 9),
            ("a word above a block", "aa<div>bb</div>", None),
            ("a br in an inline child", "aaaa <b>bb<br>cc</b> dddd", None),
            *(
                (
                    f"words clipped by {clip}",
                    f"aa<i style='position:absolute;width:10ch;{clip}'>{wraps}</i>",
                    None,
                )
                for clip in ("clip:rect(0,0,0,0)", "clip-path:inset(50%25)")
            ),
            ("a raised last word", "aaaa bbbb cccc <sup>dd</sup>", 10),
        ):
            with self.subTest(name):
                (got,) = values(
                    f"data:text/html,<style>{style}</style><div id=w>{body}</div>",
                    "A | css:#w | measure | present",
                )
                self.assertEqual(got["div#w"][0], want)

    def test_a_passage_is_the_longest_text_a_block_sets_itself_932(self):
        wraps = "aaaa bbbb cccc dddd eeee"
        style = "div{width:10ch;font:16px monospace}section,i{width:10ch}i{display:inline-block}"
        style += "q{float:left}q::before,q::after{content:none}"
        for name, body, lines, text in (
            ("its own text", wraps, 3, wraps),
            ("text in an inline child", f"<b>{wraps}</b>", 3, wraps),
            ("text in a block", f"<section>{wraps}</section>", None, None),
            ("text in an inline block", f"<i>{wraps}</i>", None, None),
            ("its own beside a block's", f"aa<section>{wraps}</section>", 1, "aa"),
            ("the longer of two", f"aa<br>{wraps}", 3, wraps),
            ("lines ended by br", "aa<br>bb<br>cc", 1, "aa"),
            (
                "text on either side of a float",
                "aaaa <q>b</q>cccc dddd eeee",
                2,
                "aaaa cccc dddd eeee",
            ),
            ("a nested paragraph", f"<p>{wraps}</p>", None, None),
        ):
            with self.subTest(name):
                got = values(
                    f"data:text/html,<style>{style}</style><div id=w>{body}</div>",
                    "A | css:#w | passage-lines | >= 0\nB | css:#w | passage-text | present",
                )
                self.assertEqual([g["div#w"][0] for g in got], [lines, text])

    def test_an_inline_element_sets_no_passage_932(self):
        (got,) = values(
            "data:text/html,<div>aa <b id=w>bb</b></div>",
            "A | css:#w | passage-lines | >= 0",
        )
        self.assertIsNone(got["b#w"][0])

    def test_text_that_does_not_run_level_is_no_passage_932(self):
        for style, want in (
            ("transform:translateX(4px)", 3),
            ("writing-mode:vertical-rl", None),
            ("transform:rotate(-90deg)", None),
            ("rotate:-90deg", None),
        ):
            for name, body in (
                ("on it", "<div id=w style='width:10ch;%s'>%s</div>"),
                (
                    "around it",
                    "<div style='%s'><div id=w style='width:10ch'>%s</div></div>",
                ),
            ):
                with self.subTest(style, where=name):
                    (got,) = values(
                        "data:text/html,<body style='font:16px monospace'>"
                        + body % (style, "aaaa bbbb cccc dddd eeee"),
                        "A | css:#w | passage-lines | >= 0",
                    )
                    self.assertEqual(got["div#w"][0], want)

    def test_a_small_word_beside_a_large_one_is_on_its_line_932(self):
        small = "<small style='font-size:12px'>a night</small>"
        cap = "<style>div{width:10ch}div::first-letter{float:left;font-size:60px;line-height:1}</style>"
        for name, body, passage, own in (
            ("beside", f"<b style='font-size:28px'>90</b> {small}", 1, 2),
            ("under", f"<b style='font-size:28px'>90</b> <div>{small}</div>", 1, 2),
            ("lines beside a drop cap", f"{cap}aaaa bbb ccc ddd eee fff ggg", 6, 6),
            (
                "lines closer than their letters are tall",
                "aaaaaaaa bbbbbbbb cccccccc",
                3,
                3,
            ),
        ):
            with self.subTest(name):
                got = values(
                    "data:text/html,<style>div{font:16px/0.8 monospace;width:14ch}</style>"
                    f"<div id=w>{body}</div>",
                    "A | css:#w | passage-lines | >= 1\nB | css:#w | own-lines | >= 1",
                )
                self.assertEqual([g["div#w"][0] for g in got], [passage, own])

    def test_a_line_read_of_the_parent_is_not_the_elements_own_874(self):
        for read in ("lines", "own-lines"):
            with self.subTest(read):
                got = values(
                    "data:text/html,<div>one<br>two<br><b id=b>three</b></div>",
                    f"A | css:b | {read} | = 1\n"
                    f"B | css:b where {read} = 1 | parent {read} | = 3",
                )
                self.assertEqual(got, [{"b#b": (1, "pass")}, {"b#b": (3, "pass")}])

    def test_a_value_it_cannot_compare_is_not_judged(self):
        (got,) = values(CASCADE, "A | css:#var-short | style:margin | >= 4px\n")
        self.assertEqual(got["p#var-short"], ("12px 0px", "unjudged"))
        (units,) = values(CASCADE, "A | css:#ua | style:margin-top | >= 4ms\n")
        self.assertEqual(units["p#ua"][1], "unjudged")
        (colour,) = values(CASCADE, "A | css:#ua | style:margin-top as alpha | <= 1\n")
        self.assertEqual(colour["p#ua"][1], "unjudged")
        (word,) = values(CASCADE, "A | css:#ua | count | = one\n")
        self.assertEqual(word["css:#ua"], (1, "unjudged"))

    def test_an_element_counts_as_drawn_unless_its_inset_clip_leaves_nothing_684(self):
        page = (
            "data:text/html,<body>"
            "<a id=half style='clip-path:inset(50%25 0 0 0)'>half</a>"
            "<a id=gone style='clip-path:inset(50%25)'>gone</a>"
            "<a id=px style='display:inline-block;width:20px;clip-path:inset(0 0 0 20px)'>px</a>"
            "</body>"
        )
        (got,) = values(page, "A | css:a | count | = 1\n")
        self.assertEqual(got["css:a"], (1, "pass"))

    def test_an_element_is_drawn_only_where_no_ancestor_clips_it_to_nothing_866(self):
        px = "width:1px;height:1px;overflow:hidden"
        gone = "clip-path:inset(50%25)"
        for name, body, drawn in (
            ("under clip-path", f"<div style='{gone}'><div><p>a</div></div>", 0),
            (
                "fixed under clip-path",
                f"<div style='{gone}'><p style='position:fixed'>a</div>",
                0,
            ),
            (
                "under clip",
                "<div style='position:absolute;clip:rect(0,0,0,0)'><p>a</div>",
                0,
            ),
            ("under a 1 px box", f"<div style='{px}'><div><p>a</div></div>", 0),
            (
                "under a shut panel",
                "<div style='height:0;overflow:hidden'><div><p>a</div></div>",
                0,
            ),
            ("under no width", "<div style='width:0;overflow:hidden'><p>a</div>", 0),
            (
                "under no height, only its width clipped",
                "<div style='height:0;overflow-x:clip'><p>a</div>",
                1,
            ),
            (
                "absolute in a positioned 1 px box",
                f"<div style='{px};position:relative'><p style='position:absolute'>a</div>",
                0,
            ),
            (
                "fixed in a transformed 1 px box",
                f"<div style='{px};transform:scale(1)'><p style='position:fixed'>a</div>",
                0,
            ),
            (
                "in an absolute box a positioned 1 px box holds",
                f"<div style='{px};position:relative'>"
                "<div style='position:absolute'><p>a</div></div>",
                0,
            ),
            (
                "absolute out of a 1 px box",
                f"<div style='{px}'><p style='position:absolute'>a</div>",
                1,
            ),
            (
                "in an absolute box out of a 1 px box",
                f"<div style='{px}'><div style='position:absolute'><p>a</div></div>",
                1,
            ),
            (
                "fixed out of a positioned 1 px box",
                f"<div style='{px};position:relative'><p style='position:fixed'>a</div>",
                1,
            ),
            (
                "under a box display: contents takes away",
                f"<div style='{px};{gone};display:contents'><p>a</div>",
                1,
            ),
            (
                "in the top layer",
                f"<div style='{gone}'><dialog id=d><p>a</dialog></div>"
                "<script>d.showModal()</script>",
                1,
            ),
            (
                "a popover in the top layer",
                f"<div style='{gone}'><div popover id=d><p>a</div></div>"
                "<script>d.showPopover()</script>",
                1,
            ),
            (
                "slotted into a 1 px box",
                "<x-a><template shadowrootmode=open>"
                f"<div style='{px}'><slot></slot></div></template><p>a</x-a>",
                0,
            ),
            (
                "in a shadow tree whose host is clipped",
                f"<x-a style='display:block;{gone}'><template shadowrootmode=open>"
                "<p>a</template></x-a>",
                0,
            ),
            (
                "in an inline wrapper, which overflow does not reach",
                "<span style='overflow:hidden;position:relative'><p style='position:absolute'>a</span>",
                1,
            ),
            *(
                (
                    f"absolute in an empty {part}, which overflow does not reach",
                    f"<div style='display:table'><div style='display:{part};overflow:hidden;"
                    "position:relative'><p style='position:absolute'>a</div></div>",
                    1,
                )
                for part in (
                    "table-row",
                    "table-row-group",
                    "table-header-group",
                    "table-footer-group",
                )
            ),
            ("under half a clip", "<div style='clip-path:inset(20%25)'><p>a</div>", 1),
        ):
            with self.subTest(name):
                page = f"data:text/html,<!doctype html><body>{body}</body>"
                (got,) = values(page, "A | css:p | count | = 1\n")
                self.assertEqual(got["css:p"][0], drawn)

    def test_a_root_or_body_of_no_height_clips_nothing_as_its_overflow_is_the_page_s_866(
        self,
    ):
        shut = "style='overflow:hidden;height:0'"
        for name, page in (
            ("html", f"<html {shut}><body><p>a"),
            ("body", f"<body {shut}><p>a"),
        ):
            with self.subTest(name):
                (got,) = values(
                    f"data:text/html,<!doctype html>{page}", "A | css:p | count | = 1\n"
                )
                self.assertEqual(got["css:p"][0], 1)

    def test_an_inline_image_a_pixel_wide_is_not_drawn_nor_what_it_holds_866(self):
        for size, drawn in ((1, 0), (40, 1)):
            for select, body in (
                ("img", f"<img alt='' width={size} height={size}>"),
                ("text", f"<svg width={size} height={size}><text y=20>a</text></svg>"),
            ):
                with self.subTest(select, size=size):
                    (got,) = values(
                        f"data:text/html,<!doctype html><body>{body}",
                        f"A | css:{select} | count | = 1\n",
                    )
                    self.assertEqual(got[f"css:{select}"][0], drawn)

    def test_a_fixed_or_absolute_element_is_clipped_by_each_box_that_holds_it_866(self):
        for held, styles in (
            (
                0,
                (
                    "transform:scale(1)",
                    "translate:0px",
                    "scale:1",
                    "rotate:0deg",
                    "perspective:100px",
                    "filter:blur(0)",
                    "backdrop-filter:blur(1px)",
                    "transform-style:preserve-3d",
                    "contain:paint",
                    "contain:layout",
                    "contain:strict",
                    "contain:content",
                    "content-visibility:auto",
                    "will-change:transform",
                    "will-change:filter",
                    "will-change:contain",
                ),
            ),
            (1, ("contain:size", "container-type:size", "will-change:opacity")),
        ):
            for css, position in itertools.product(styles, ("fixed", "absolute")):
                with self.subTest(css, position=position):
                    page = (
                        "data:text/html,<!doctype html><body><div style='width:1px;"
                        f"height:1px;overflow:hidden;{css}'><p style='position:{position}'>a</div>"
                    )
                    (got,) = values(page, "A | css:p | count | = 1\n")
                    self.assertEqual(got["css:p"][0], held)

    def test_prev_and_next_read_the_element_siblings_either_side(self):
        page = (
            "data:text/html,<body><div style='border:1px solid'>a</div>"
            "<hr id=between><div>b</div><hr id=last></body>"
        )
        before, after = values(
            page,
            "A | css:hr | prev style:border-bottom-width | = 1px\n"
            "B | css:hr | next style:border-top-width | = 0px\n",
        )
        self.assertEqual(before["hr#between"], ("1px", "pass"))
        self.assertEqual(before["hr#last"], ("0px", "miss"))
        self.assertEqual(after["hr#between"], ("0px", "pass"))
        self.assertEqual(after["hr#last"][0], None)

    def test_on_sets_a_rule_colour_on_its_box_over_black_and_white(self):
        page = (
            "data:text/html,<style>"
            "video::cue { color: %23fff; background-color: rgba(0, 0, 0, 0.8) }"
            "video.dim::cue { color: yellow; background-color: rgba(0, 0, 0, 0.3) }"
            "video.token::cue { color: var(--caption); background-color: %23000 }"
            "p { color: %23fff }</style><video></video>"
        )
        on, light = values(
            page,
            "A | sheet where selector matches ::cue | decl:color on decl:background-color | >= 4.5\n"
            "B | sheet where selector matches ::cue | decl:color as luminance | >= 0.9\n",
        )
        self.assertEqual(on["video::cue"], (12.6347, "pass"))
        self.assertEqual(on["video.dim::cue"][1], "miss")
        self.assertNotIn("p", on)
        self.assertEqual(on["video.token::cue"][1], "unjudged")
        self.assertEqual(light["video::cue"], (1.0, "pass"))
        self.assertEqual(light["video.dim::cue"][1], "pass")

    def test_a_ground_composites_each_fill_up_to_the_first_opaque_one_847(self):
        page = (
            "data:text/html,<body style='margin:0'><p id='bare'>a</p>"
            "<div style='background:rgb(0, 0, 255)'>"
            "<div style='background:rgba(255, 0, 0, 0.5)'><p id='half'>b</p>"
            "<div style='background:rgb(0, 255, 0)'>"
            "<div style='background:rgba(0, 0, 0, 0.25)'><p id='quarter'>c</p>"
            "</div></div></div></div>"
        )
        ground, laid = values(
            page, "G | css:p | ground | present\nS | css:p | ground-set | present\n"
        )
        self.assertEqual(
            {k: v for k, (v, _) in ground.items()},
            {
                "p#bare": "rgb(255, 255, 255)",
                "p#half": "rgb(128, 0, 127)",
                "p#quarter": "rgb(0, 191, 0)",
            },
        )
        self.assertEqual(
            {k: v for k, (v, _) in laid.items()},
            {"p#bare": 0, "p#half": 1, "p#quarter": 1},
        )

    def test_each_comparison_passes_or_misses_by_its_bound(self):
        (got,) = values(
            CASCADE,
            "A | css:#ua | style:margin-top | between 15px and 1em\n",
        )
        self.assertEqual(got["p#ua"], ("16px", "pass"))
        cases = {
            "<= 15px": "miss",
            "< 16px": "miss",
            "> 15.5px": "pass",
            "!= 16px": "miss",
            "between 1rem and 2rem": "pass",
            "in 16px or 2px": "pass",
            "not in 16px or 2px": "miss",
            "matches ^1\\dpx$": "pass",
            "present": "pass",
        }
        table = "".join(
            f"{n} | css:#ua | style:margin-top | {m}\n" for n, m in enumerate(cases)
        )
        got = values(CASCADE, table)
        self.assertEqual([line["p#ua"][1] for line in got], list(cases.values()))
        one, unset = values(
            CASCADE,
            "N | css:#ua | count | != 1\nU | css:#ua | attr:title | = x\n",
        )
        self.assertEqual(one["css:#ua"], (1, "miss"))
        self.assertEqual(unset["p#ua"], (None, "miss"))

    def test_a_face_descriptor_and_a_numeric_attribute(self):
        size, level, low = values(
            CASCADE,
            "A | fonts | face:size-adjust | = 90%\n"
            "B | css:#ua | attr:tabindex | >= 2\n"
            "C | css:#ua | attr:tabindex | <= 2\n",
        )
        self.assertEqual(size["Adjusted normal normal"], ("90%", "pass"))
        self.assertEqual(level["p#ua"], ("3", "pass"))
        self.assertEqual(low["p#ua"], ("3", "miss"))

    def test_a_part_reads_through_the_selector_declared_for_it(self):
        (got,) = values(
            CASCADE,
            "A | part:lead | style:margin-top | = 20px",
            {"lead": "#inline-wins"},
        )
        self.assertEqual(got, {"p#inline-wins": ("20px", "pass")})
        with self.assertRaisesRegex(probe.ProbeError, "no part named 'lead'"):
            values(CASCADE, "A | part:lead | style:margin-top | = 20px")
        with self.assertRaisesRegex(probe.ProbeError, "not a selector"):
            values(CASCADE, "A | css:p[ | style:margin-top | = 20px")


class Sweep(unittest.TestCase):
    def test_every_width_of_a_print_read_is_read_in_print(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>p { width: 100px }"
                " @media print { p { width: 50px } }</style><p>One</p>",
                encoding="utf8",
            )
            swept, _ = probe.sweep(
                browser(),
                page.as_uri(),
                probe.parse("print-width | css:p | style:width | = 50px"),
                widths=[600, 1200, 1400],
                print_media=True,
            )
        self.assertEqual(
            [s.verdict for _, (first,) in swept for s in first.subjects], ["pass"] * 3
        )

    def test_what_is_read_after_a_written_style_is_still_read_in_print(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>button { width: 100px }"
                " @media print { button { width: 50px } }</style><button>One</button>",
                encoding="utf8",
            )
            with conditions.open_page(
                browser(),
                page.as_uri(),
                width=600,
                timeout=runner.LOAD_TIMEOUT_MS,
                print_media=True,
            ) as opened:
                conditions.sheets.attached(opened)
                self.assertTrue(opened.evaluate("matchMedia('print').matches"))

    def test_conditions_reach_the_page_and_phone_widths_touch(self):
        rules = probe.parse(
            "BG | css:body | style:background-color | = rgb(17, 17, 17)\n"
            "TOUCH | css:#target | style:height | = 44px\n"
        )
        ticked = []
        dark, _ = probe.sweep(
            browser(),
            CONDITIONS,
            rules,
            widths=[320, 1024],
            scheme="dark",
            tick=lambda **units: ticked.append(units),
        )
        self.assertEqual(ticked, [{"width": (1, 2)}, {"width": (2, 2)}])
        light, _ = probe.sweep(
            browser(), CONDITIONS, rules, widths=[320], scheme="light"
        )

        def verdict(swept, i):
            return [r.subjects[0].verdict for r in swept[i][1]]

        self.assertEqual(verdict(dark, 0), ["pass", "pass"])
        self.assertEqual(verdict(dark, 1), ["pass", "miss"])
        self.assertEqual(verdict(light, 0), ["miss", "pass"])

    def asked(self, url, table, widths):
        # #833
        probe._cascades.clear()
        winning, calls = probe._winning, []
        probe._winning = lambda matched, name: (
            calls.append(name) or winning(matched, name)
        )
        try:
            swept, _ = probe.sweep(browser(), url, probe.parse(table), widths=widths)
        finally:
            probe._winning = winning
        return [
            [{s.subject: s.value for s in r.subjects} for r in results]
            for _, results in swept
        ], len(calls)

    def test_an_authored_read_follows_a_media_query_across_widths(self):
        got, _ = self.asked(
            WIDTHS, "A | css:p | authored:color | present", [320, 700, 320]
        )
        self.assertEqual(
            [line[0] for line in got],
            [
                {"p#media": "rgb(0, 0, 255)"},
                {"p#media": "rgb(255, 0, 0)"},
                {"p#media": "rgb(0, 0, 255)"},
            ],
        )

    def test_a_breakpoint_asks_again_only_for_what_its_rules_set_847(self):
        got, calls = self.asked(
            BREAKPOINTS, "A | css:p | authored:color | present", [320, 700, 900, 320]
        )
        self.assertEqual(
            [line[0] for line in got],
            [
                {
                    "p#steady": "rgb(1, 2, 3)",
                    "p#media": "rgb(0, 0, 255)",
                    "p#nested": "rgb(0, 0, 1)",
                },
                {
                    "p#steady": "rgb(1, 2, 3)",
                    "p#media": "rgb(255, 0, 0)",
                    "p#nested": "rgb(9, 9, 9)",
                },
                {
                    "p#steady": "rgb(1, 2, 3)",
                    "p#media": "rgb(255, 0, 0)",
                    "p#nested": "rgb(0, 0, 1)",
                },
                {
                    "p#steady": "rgb(1, 2, 3)",
                    "p#media": "rgb(0, 0, 255)",
                    "p#nested": "rgb(0, 0, 1)",
                },
            ],
        )
        self.assertEqual(calls, 5)

    def test_a_pseudo_element_rule_keys_only_the_elements_it_sets_847(self):
        got, calls = self.asked(
            PSEUDO, "A | css:p | authored:color | present", [320, 700, 900]
        )
        self.assertEqual(
            [line[0] for line in got],
            [
                {"p#pseudo": "rgb(0, 0, 255)", "p#other": "rgb(0, 0, 255)"},
                {"p#pseudo": "rgb(255, 0, 0)", "p#other": "rgb(0, 0, 255)"},
                {"p#pseudo": "rgb(255, 0, 0)", "p#other": "rgb(0, 128, 0)"},
            ],
        )
        self.assertEqual(calls, 3)

    def test_an_authored_read_beside_a_shadow_host_rule_follows_each_query_847(self):
        got, _ = self.asked(
            HOST, "A | css:p | authored:color | present", [320, 700, 320]
        )
        self.assertEqual(
            [line[0] for line in got],
            [
                {"p#held": "rgb(0, 0, 255)"},
                {"p#held": "rgb(255, 0, 0)"},
                {"p#held": "rgb(0, 0, 255)"},
            ],
        )

    def test_an_authored_read_beside_a_shadow_host_rule_follows_the_page_847(self):
        got, _ = self.asked(
            HOST_SCRIPT, "A | css:p | authored:color | present", [320, 700, 320]
        )
        self.assertEqual(
            [line[0] for line in got],
            [
                {"p#picked": "rgb(0, 0, 255)"},
                {"p#picked": "rgb(0, 128, 0)"},
                {"p#picked": "rgb(0, 0, 255)"},
            ],
        )

    def test_elements_set_by_the_same_rules_ask_the_cascade_once_847(self):
        got, calls = self.asked(ALIKE, "A | css:p | authored:color | present", [320])
        self.assertEqual(
            got[0][0],
            {
                "p#own": "rgb(7, 8, 9)",
                "p#first": "rgb(0, 0, 255)",
                "p#second": "rgb(0, 0, 255)",
            },
        )
        self.assertEqual(calls, 2)

    def test_an_authored_read_follows_a_script_across_widths(self):
        got, _ = self.asked(
            SCRIPTED, "A | css:p | authored:color | present", [320, 700, 320]
        )
        self.assertEqual(
            [line[0] for line in got],
            [{"p#script": ""}, {"p#script": "rgb(0, 128, 0)"}, {"p#script": ""}],
        )

    def test_an_authored_read_follows_an_attribute_a_rule_names(self):
        got, _ = self.asked(
            f"{ATTRIBUTE}?named",
            "A | css:#named | authored:color | present",
            [320, 700, 320],
        )
        self.assertEqual(
            [line[0] for line in got],
            [
                {"p#named": "rgb(1, 2, 3)"},
                {"p#named": "rgb(0, 128, 0)"},
                {"p#named": "rgb(1, 2, 3)"},
            ],
        )

    def test_an_authored_read_follows_text_a_parent_and_a_field_a_script_changes(self):
        for subject, wide in (
            ("p#filled", "rgb(1, 2, 3)"),
            ("p#moved", "rgb(5, 5, 5)"),
            ("input#field", "rgb(1, 2, 3)"),
            ("label#ticked", "rgb(7, 7, 7)"),
        ):
            name = subject.split("#")[1]
            got, _ = self.asked(
                f"{ATTRIBUTE}?{name}",
                f"A | css:#{name} | authored:color | present",
                [320, 700],
            )
            self.assertEqual(got[1][0], {subject: wide}, subject)

    def test_an_attribute_no_rule_names_keeps_the_cascade_asked_once(self):
        table = "A | css:#unnamed | authored:color | present\n"
        _, one = self.asked(ATTRIBUTE, table, [320])
        _, two = self.asked(ATTRIBUTE, table, [320, 330])
        self.assertEqual((one, two), (1, 1))

    def test_two_browsers_give_each_width_in_the_order_asked_833(self):
        rules = probe.parse("A | css:p | authored:color | present")
        widths = [320, 700, 320, 700, 320]
        one, _ = probe.sweep(browser(), SCRIPTED, rules, widths=widths)
        roomy.browsers(self)
        two, _ = probe.sweep(browser(), SCRIPTED, rules, widths=widths, jobs=2)
        self.assertEqual([w for w, _ in two], widths)
        self.assertEqual(
            [[s.value for s in r.subjects] for _, (r,) in two],
            [[s.value for s in r.subjects] for _, (r,) in one],
        )

    def test_every_sweep_of_a_run_is_shared_by_the_same_browsers_924(self):
        roomy.browsers(self)
        seen, said = set(), []

        def answer(page, width):
            seen.add(page.context.browser)
            return page.evaluate(
                "() => matchMedia('(prefers-color-scheme: dark)').matches"
            )

        swept, _ = probe.sweep_all(
            browser(),
            SCRIPTED,
            [
                probe.Sweep([1300, 1400, 1500], {"scheme": "light"}, answer),
                probe.Sweep([1400, 1500], {"scheme": "dark"}, answer),
            ],
            heights=probe.conditions.HEIGHTS,
            timeout=30000,
            tick=lambda sweep, width: said.append((sweep, width)),
            jobs=2,
        )
        self.assertEqual(
            swept,
            [
                [(1300, False), (1400, False), (1500, False)],
                [(1400, True), (1500, True)],
            ],
        )
        self.assertEqual(len(seen), 2)
        self.assertEqual(
            said,
            [((1, 2), (n, 3)) for n in (1, 2, 3)] + [((2, 2), (n, 2)) for n in (1, 2)],
        )

    def test_the_cascade_is_asked_once_per_element_while_its_inputs_hold(self):
        table = (
            "A | css:p | authored:color | present\n"
            "B | css:p where authored:margin-top matches . | authored:padding-top | present\n"
        )
        _, one = self.asked(CASCADE, table, [320])
        _, three = self.asked(CASCADE, table, [320, 330, 340])
        self.assertGreater(one, 0)
        self.assertEqual(three, one)

    def test_only_an_element_a_rule_or_its_own_style_may_set_is_asked(self):
        got, calls = self.asked(
            PREFILTER, "A | css:p | authored:color | present", [320]
        )
        self.assertEqual(
            got[0][0],
            {"p#bare": "", "p#set": "rgb(1, 2, 3)", "p#inline": "rgb(7, 8, 9)"},
        )
        self.assertEqual(calls, 2)

    def test_a_nested_rule_asks_for_every_element(self):
        got, _ = self.asked(NESTED, "A | css:p | authored:color | present", [320])
        self.assertEqual(got[0][0], {"p#nested": "rgb(4, 5, 6)"})

    def test_a_container_query_asks_the_cascade_once_for_each_side_of_it_924(self):
        got, calls = self.asked(
            CONTAINER,
            "A | css:p | authored:color | present",
            [320, 330, 700, 710, 320],
        )
        narrow, wide = {"p#held": "rgb(0, 0, 255)"}, {"p#held": "rgb(255, 0, 0)"}
        self.assertEqual(
            [line[0] for line in got], [narrow, narrow, wide, wide, narrow]
        )
        self.assertEqual(calls, 2)

    def test_every_form_of_container_query_reads_as_drawn_from_the_cache_924(self):
        table = (
            "A | css:p | authored:color | present\nB | css:p | style:color | present"
        )
        widths = [320, 700, 1100, 1700, 320, 700, 1100, 1700]
        got, calls = self.asked(QUERIES, table, widths)
        for width, (authored, drawn) in zip(widths, got, strict=True):
            self.assertEqual(authored, drawn, width)
        self.assertEqual(
            [authored["p#nested"] for authored, _ in got[:4]],
            ["rgb(0, 0, 1)", "rgb(0, 0, 1)", "rgb(0, 0, 4)", "rgb(0, 0, 4)"],
        )
        _, once = self.asked(QUERIES, table, widths[:4])
        self.assertEqual(calls, once)

    def test_an_authored_read_leaves_the_page_s_own_sheets_as_they_were_924(self):
        with probe.conditions.open_page(browser(), CONTAINER, width=700) as page:
            page.evaluate(
                "() => { window.own = new CSSStyleSheet(); document.adoptedStyleSheets = [window.own]; }"
            )
            probe._cascades.clear()
            probe.read(page, probe.parse("A | css:p | authored:color | present"))
            self.assertEqual(
                page.evaluate(
                    "() => [document.adoptedStyleSheets.length, document.adoptedStyleSheets[0] === window.own,"
                    " getComputedStyle(document.querySelector('p')).getPropertyValue('--vault-query-0')]"
                ),
                [1, True, ""],
            )

    def test_a_container_query_that_cannot_be_marked_asks_at_every_load_924(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>main { container-type: inline-size; } p { color: rgb(0, 0, 255); }"
                "@container (min-width: 600px) { p { color: rgb(255, 0, 0); } }</style>"
                "<script>Object.defineProperty(CSSContainerRule.prototype, 'conditionText', { value: 'none' });</script>"
                '<main><p id="held">Text</p></main>',
                encoding="utf8",
            )
            got, calls = self.asked(
                page.as_uri(), "A | css:p | authored:color | present", [320, 700, 700]
            )
        self.assertEqual(
            [line[0]["p#held"] for line in got],
            ["rgb(0, 0, 255)", "rgb(255, 0, 0)", "rgb(255, 0, 0)"],
        )
        self.assertEqual(calls, 3)

    def test_a_nested_rule_on_a_container_page_asks_at_every_load_924(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>main { container-type: inline-size; & p { color: rgb(0, 0, 255); } }"
                "@container (min-width: 600px) { main p { color: rgb(255, 0, 0); } }</style>"
                '<main><p id="held">Text</p></main>',
                encoding="utf8",
            )
            got, calls = self.asked(
                page.as_uri(), "A | css:p | authored:color | present", [320, 700, 700]
            )
        self.assertEqual(
            [line[0]["p#held"] for line in got],
            ["rgb(0, 0, 255)", "rgb(255, 0, 0)", "rgb(255, 0, 0)"],
        )
        self.assertEqual(calls, 3)

    def test_a_linked_sheet_reads_from_a_file_as_over_http_850(self):
        table = "A | css:p | authored:color | present"
        widths = [320, 330, 700, 710]
        from_file, calls = self.asked(LINKED, table, widths)
        with localhost.served(directory=FIXTURES) as base:
            served = self.asked(f"{base}/cascade-linked.html", table, widths)
        self.assertEqual((from_file, calls), served)
        colours = {
            "p#bare": "",
            "p#linked": "rgb(1, 2, 3)",
            "p#media": "rgb(0, 0, 255)",
            "p#wide": "",
            "p#deep": "rgb(7, 8, 9)",
            "p#inline": "rgb(9, 9, 9)",
        }
        wide = {**colours, "p#media": "rgb(255, 0, 0)", "p#wide": "rgb(4, 5, 6)"}
        self.assertEqual(
            [line[0] for line in from_file], [colours, colours, wide, wide]
        )

    def test_a_linked_sheet_in_quirks_mode_reads_as_over_http_850(self):
        table = "A | css:p | authored:margin-top | present"
        from_file = self.asked(QUIRKS, table, [320, 330])
        with localhost.served(directory=FIXTURES) as base:
            served = self.asked(f"{base}/cascade-linked-quirks.html", table, [320, 330])
        self.assertEqual(from_file, served)
        self.assertEqual(from_file[0][0][0], {"p#bare": "", "p#unitless": "20px"})

    def test_a_linked_sheet_reads_from_a_file_that_refuses_added_styles_939(self):
        table = "A | css:p | authored:color | present\nB | sheet where selector matches #wide | decl:color | present"
        for text in table.splitlines():
            with self.subTest(text):
                from_file = self.asked(POLICY, text, [320, 330])
                with localhost.served(directory=FIXTURES) as base:
                    served = self.asked(f"{base}/cascade-policy.html", text, [320, 330])
                self.assertEqual(from_file, served)
                self.assertTrue(from_file[0][0][0])

    def test_a_linked_sheet_with_an_odd_address_reads_as_over_http_850(self):
        table = "A | css:p | authored:color | present\nB | sheet | decl:color | present"
        from_file, _ = self.asked(ODD, table, [320, 330])
        self.assertEqual(
            from_file,
            [
                [
                    {"p#beside": "rgb(1, 2, 3)", "p#renamed": "rgb(4, 5, 6)"},
                    {"#beside": "rgb(1, 2, 3)", "#renamed": "rgb(4, 5, 6)"},
                ]
            ]
            * 2,
        )

    def test_a_linked_sheet_edited_between_loads_reads_as_drawn_850(self):
        with tempfile.TemporaryDirectory() as folder:
            page, sheet = pathlib.Path(folder, "p.html"), pathlib.Path(folder, "p.css")
            page.write_text(
                '<!doctype html><meta charset="utf-8">'
                '<link rel="stylesheet" href="p.css"><p id="a">Text</p>',
                encoding="utf8",
            )
            sheet.write_text("#a { color: rgb(255, 0, 0); }", encoding="utf8")
            load, loads = conditions.load, []

            def edited(*args, **options):
                got = load(*args, **options)
                loads.append(got)
                if len(loads) == 1:
                    sheet.write_text("#a { color: rgb(0, 128, 0); }", encoding="utf8")
                return got

            conditions.load = edited
            try:
                got, _ = self.asked(
                    page.as_uri(),
                    "A | css:p | authored:color | present\nB | css:p | style:color | present",
                    [320, 330, 340],
                )
            finally:
                conditions.load = load
        self.assertEqual(got[0][0], got[0][1])
        self.assertEqual(
            got[1:], [[{"p#a": "rgb(0, 128, 0)"}, {"p#a": "rgb(0, 128, 0)"}]] * 2
        )

    def test_a_linked_sheet_s_encoding_is_the_browser_s_850(self):
        for name, charset, sheet in (
            ("marked", '<meta charset="utf-8">', "\ufeff.a { color: rgb(1, 2, 3); }"),
            (
                "inherited",
                '<meta charset="windows-1252">',
                ".é { color: rgb(1, 2, 3); }",
            ),
        ):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                page = pathlib.Path(folder, "p.html")
                page.write_text(
                    f"<!doctype html>{charset}"
                    '<link rel="stylesheet" href="p.css"><p class="a é">Text</p>',
                    encoding="utf8",
                )
                pathlib.Path(folder, "p.css").write_text(sheet, encoding="utf8")
                got, _ = self.asked(
                    page.as_uri(),
                    "A | css:p | authored:color | present\nB | css:p | style:color | present",
                    [320],
                )
                self.assertEqual(
                    [list(line.values()) for line in got[0]], [["rgb(1, 2, 3)"]] * 2
                )

    def test_a_sheet_the_sheet_reads_leave_out_is_reported_once_850(self):
        said = io.StringIO()
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(said):
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                '<!doctype html><link rel="stylesheet" href="gone.css"><p>Text</p>',
                encoding="utf8",
            )
            for _ in range(2):
                values(page.as_uri(), "A | sheet | decl:color | present")
        self.assertEqual(said.getvalue().count("gone.css is left out"), 1)

    def test_a_linked_sheet_with_an_import_reads_where_the_page_refuses_added_styles_939_1101(
        self,
    ):
        with tempfile.TemporaryDirectory() as folder:
            for name, css in (
                ("p", '@import "q.css";\n#a { color: rgb(1, 2, 3); }'),
                ("q", "#b { color: rgb(4, 5, 6); }"),
            ):
                pathlib.Path(folder, f"{name}.css").write_text(css, encoding="utf8")
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                '<!doctype html><meta http-equiv="Content-Security-Policy" content="style-src file:">'
                '<link rel="stylesheet" href="p.css"><p id="a">Text</p><p id="b">Text</p>',
                encoding="utf8",
            )
            with contextlib.redirect_stderr(io.StringIO()) as said:
                sheet, _ = self.asked(
                    page.as_uri(), "A | sheet | decl:color | present", [320]
                )
            authored, _ = self.asked(
                page.as_uri(), "A | css:p | authored:color | present", [320]
            )
        self.assertRegex(said.getvalue(), r"an @import of \S+p\.css is left out")
        self.assertEqual(sheet, [[{"#a": "rgb(1, 2, 3)"}]])
        self.assertEqual(authored, [[{"p#a": "rgb(1, 2, 3)", "p#b": "rgb(4, 5, 6)"}]])

    def test_a_linked_sheet_s_rules_are_selected_from_a_file_850(self):
        table = "A | sheet where decl:src matches local | decl:size-adjust | present"
        (from_file,) = values(LINKED, table)
        with localhost.served(directory=FIXTURES) as base:
            (served,) = values(f"{base}/cascade-linked.html", table)
        self.assertEqual(from_file, served)
        self.assertEqual(list(from_file.values()), [("90%", "pass")])

    def test_elements_in_two_containers_read_each_its_own_847(self):
        got, _ = self.asked(CONTAINERS, "A | css:p | authored:color | present", [1024])
        self.assertEqual(
            got[0][0],
            {"p#in-narrow": "rgb(0, 0, 255)", "p#in-wide": "rgb(255, 0, 0)"},
        )

    def test_reads_of_different_properties_keep_their_own_answers_847(self):
        got, _ = self.asked(
            NAMES,
            "A | css:div | authored:color | present\n"
            "B | css:div | authored:background-color | present\n"
            "C | css:p | authored:color | present\n",
            [320],
        )
        self.assertEqual(
            got[0],
            [
                {"div#ground": ""},
                {"div#ground": "rgb(255, 0, 0)"},
                {"p#ink": "rgb(0, 0, 255)"},
            ],
        )

    def test_an_over_image_read_leaves_the_page_where_it_was_scrolled_924(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>nav { display: flex; overflow-x: auto; }"
                " nav a { flex: none; width: 300px; } footer { margin-top: 3000px; }</style>"
                '<nav><a id="first">One</a><a>Two</a><a>Three</a><a id="last">Four</a></nav>'
                "<footer><a>Five</a></footer>",
                encoding="utf8",
            )
            with probe.conditions.open_page(browser(), page.as_uri(), width=320) as at:
                over, first = probe.read(
                    at,
                    probe.parse(
                        "A | css:a | over-image | = 0\nB | css:#first | style:width | = 300px"
                    ),
                )
                scrolled = at.evaluate(
                    "() => [scrollX, scrollY, document.querySelector('nav').scrollLeft]"
                )
        self.assertEqual(len(over.subjects), 5)
        self.assertEqual([s.value for s in first.subjects], ["300px"])
        self.assertEqual(scrolled, [0, 0, 0])

    def test_a_batch_measures_each_link_once_however_many_records_ask_833(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><p>Two <a>rooms</a> and <a>beds</a></p>",
                encoding="utf8",
            )
            with probe.conditions.open_page(browser(), page.as_uri(), width=320) as at:
                at.evaluate("""() => {
                  const own = { hit: document.elementsFromPoint, matches: Element.prototype.matches };
                  window.asked = { hits: 0, clips: 0 };
                  document.elementsFromPoint = function (...at) {
                    asked.hits += 1;
                    return own.hit.apply(this, at);
                  };
                  Element.prototype.matches = function (selector) {
                    if (selector.includes(':popover-open') && this.tagName === 'A') asked.clips += 1;
                    return own.matches.call(this, selector);
                  };
                }""")
                one = "A | css:a | over-image | = 0"
                once = self.work_done(at, one)
                more = self.work_done(at, f"{one}\nB | css:p a | over-image | = 0")
        # #833
        self.assertEqual(once, {"hits": 2, "clips": 2})
        self.assertEqual(more, once)

    def test_a_picture_taken_in_bands_counts_every_band_833(self):
        colours = ("#102030", "#405060", "#708090")
        whole = {"x": 0, "y": 0, "width": 320, "height": 300}
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>body { margin: 0 } div { height: 100px }</style>"
                + "".join(f'<div style="background: {c}"></div>' for c in colours),
                encoding="utf8",
            )
            with probe.conditions.open_page(browser(), page.as_uri(), width=320) as at:
                banded = functools.partial(probe.page_shot.tiles, tile_pixels=320 * 70)
                with unittest.mock.patch.object(probe.page_shot, "tiles", banded):
                    seen, counts = probe._shot(at, whole.values())
                    bands = len(list(banded(at, whole)))
        self.assertGreater(bands, 2)
        self.assertEqual(
            dict(zip(seen.tolist(), counts.tolist(), strict=True)),
            {int(c[1:], 16): 320 * 100 for c in colours},
        )

    def work_done(self, at, rules):
        at.evaluate("Object.assign(asked, { hits: 0, clips: 0 })")
        probe.read(at, probe.parse(rules))
        return at.evaluate("asked")

    PHOTO = (
        "background-image: url(data:image/gif;base64,R0lGODlhAQABAAAAACwAAAAAAQABAAA=)"
    )

    def over_image(self, body):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(f"<!doctype html>{body}", encoding="utf8")
            with probe.conditions.open_page(browser(), page.as_uri(), width=320) as at:
                (got,) = probe.read(at, probe.parse("A | css:.at | over-image | = 1"))
                scrolled = at.evaluate("() => [scrollX, scrollY]")
        self.assertEqual(scrolled, [0, 0])
        return [s.value for s in got.subjects]

    def test_a_centre_no_scroll_brings_on_screen_is_over_no_image_903(self):
        for name, body in (
            (
                "clipped",
                f'<div style="overflow: clip; width: 300px; {self.PHOTO}">'
                '<svg class="at" width="3000" height="50" style="display: block"></svg></div>',
            ),
            (
                "fixed",
                f'<body style="{self.PHOTO}"><div class="at" style="position: fixed;'
                ' left: -200px; width: 300px; height: 50px"></div><p style="height: 3000px">',
            ),
        ):
            with self.subTest(name):
                self.assertEqual(self.over_image(body), [0])

    def test_a_smooth_scrolling_page_is_read_at_the_scrolled_centre_903(self):
        self.assertEqual(
            self.over_image(
                "<style>html { scroll-behavior: smooth }</style>"
                f'<div style="margin-top: 3000px; {self.PHOTO}"><a class="at">One</a></div>'
                '<div><a class="at">Two</a></div>'
            ),
            [1, 0],
        )

    def test_an_over_image_read_puts_a_slotted_scroller_back_924(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>a { flex: none; width: 300px; }</style>"
                '<div id="host"><template shadowrootmode="open">'
                '<div style="display: flex; overflow-x: auto"><slot></slot></div></template>'
                "<a>One</a><a>Two</a><a>Three</a></div>",
                encoding="utf8",
            )
            with probe.conditions.open_page(browser(), page.as_uri(), width=320) as at:
                probe.read(at, probe.parse("A | css:a | over-image | = 0"))
                scrolled = at.evaluate(
                    "() => document.querySelector('#host').shadowRoot.firstChild.scrollLeft"
                )
        self.assertEqual(scrolled, 0)

    def calls(self, table):
        page = browser().new_page()
        self.addCleanup(page.close)
        page.goto(CASCADE)
        rules = probe.parse(table)
        probe.read(page, rules)
        with (
            unittest.mock.patch.object(page, "evaluate", wraps=page.evaluate) as asked,
            unittest.mock.patch.object(page, "locator", wraps=page.locator) as located,
        ):
            got = probe.read(page, rules)
        return len(got), asked.call_count, located.call_count

    def test_rules_that_select_alike_read_the_page_once(self):
        # #833
        self.assertEqual(
            self.calls(
                "A | css:p | style:color | present\n"
                "B | css:p where style:margin-top >= 1px | text | present\n"
                "C | css:p | count | >= 1\n"
            ),
            (3, 1, 1),
        )

    def changed_mid_read(self, changes_at, change, reads, before=""):
        page = f"""<!doctype html>
<style>main * {{ width: 200px; font-size: 14px; color: #000 }}
.dark {{ background: #000 }} .dark p {{ color: #fff }}</style>
<body><main><p id="clock">10</p><p id="still">Text</p></main>
<script>
  const found = document.querySelectorAll;
  let due = true;
  document.querySelectorAll = function (selector) {{
    if (due && selector === '{changes_at}') {{
      due = false;
      queueMicrotask(() => {{ {change} }});
    }}
    return found.call(this, selector);
  }};
</script>"""
        probe._cascades.clear()
        table = "\n".join(f"R{n} | {read} | present" for n, read in enumerate(reads))
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "p.html")
            path.write_text(page, encoding="utf8")
            with probe.conditions.open_page(browser(), path.as_uri(), width=320) as at:
                at.evaluate(f"() => {{ {before} }}")
                results = probe.read(at, probe.parse(table))
                self.assertFalse(at.evaluate("due"))
                self.assertFalse(at.evaluate(f"'{probe.STASH}' in window"))
        return [s.value for found in results for s in found.subjects]

    def test_a_node_the_page_swaps_mid_read_is_read_as_it_then_stands_975(self):
        for elements in (["p"], ["#clock", "#still"]):
            with self.subTest(elements):
                self.assertEqual(
                    self.changed_mid_read(
                        "main *",
                        "window.clock.outerHTML = window.clock.outerHTML;",
                        [f"css:{at} | authored:font-size" for at in elements],
                    ),
                    ["14px", "14px"],
                )

    def test_a_role_read_again_finds_the_nodes_the_page_wrote_since_975(self):
        self.assertEqual(
            self.changed_mid_read(
                ".dark p",
                "document.querySelector('main').innerHTML += '';"
                "document.body.className = 'dark';",
                ["role:paragraph | authored:color"],
                before="window.__vaultUnread = new Map([[document.body, 'never shown']]);",
            ),
            ["rgb(255, 255, 255)"] * 2,
        )

    def test_a_node_gone_as_the_browser_is_asked_is_read_again_975(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "p.html")
            path.write_text(
                "<!doctype html><style>p { font-size: 14px }</style><p>Text</p>",
                encoding="utf8",
            )
            with probe.conditions.open_page(browser(), path.as_uri(), width=320) as at:
                swaps = ["document.body.innerHTML += ''"]
                send_all = probe.runner.send_all

                def asked(session, method, params):
                    if method == "CSS.getMatchedStylesForNode" and swaps:
                        at.evaluate(swaps.pop())
                    return send_all(session, method, params)

                probe._cascades.clear()
                with unittest.mock.patch.object(probe.runner, "send_all", asked):
                    results = probe.read(
                        at, probe.parse("R | css:p | authored:font-size | present")
                    )
        self.assertEqual(swaps, [])
        self.assertEqual([s.value for s in results[0].subjects], ["14px"])

    def test_a_page_that_recolours_mid_read_is_read_in_one_of_its_states_975(self):
        white_ink = "css:p where authored:color matches 255 | ground as oklch-l"
        others = ["css:main | tag", "css:body | tag"]
        for name, changes_at, read, wanted in (
            (
                "in a read with others",
                "p",
                "css:p where ground as oklch-l = 1 | contrast",
                [21, 21],
            ),
            ("before the cascade", "main", white_ink, [0, 0]),
            ("within the cascade", ".dark p", white_ink, [0, 0]),
        ):
            with self.subTest(name):
                self.assertEqual(
                    self.changed_mid_read(
                        changes_at,
                        "document.body.className = 'dark';",
                        [read, *others],
                    ),
                    [*wanted, "main", "body"],
                )

    def test_the_same_length_is_judged_against_each_elements_own_text_size_975(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                '<!doctype html><p id="small" style="font-size: 10px; margin: 15px">One</p>'
                '<p id="large" style="font-size: 20px; margin: 15px">Two</p>',
                encoding="utf8",
            )
            judged, kept = values(
                page.as_uri(),
                "A | css:p | style:margin-top | <= 1em\n"
                "B | css:p where style:margin-top <= 1em | style:margin-top | present",
            )
        self.assertEqual(
            judged, {"p#small": ("15px", "miss"), "p#large": ("15px", "pass")}
        )
        self.assertEqual(set(kept), {"p#large"})

    def test_selections_read_together_read_as_each_does_alone_924(self):
        lines = [
            "A | css:p where style:margin-top >= 0px | style:color | present",
            "B | css:body * | distinct style:color within parent | <= 99",
            "C | css:p, div | contrast | >= 1",
            "D | all css:* | tag | present",
            "E | css:* | tag | present",
            "F | css:p where authored:color matches . | resolved:color | present",
            "G | css:p, div where text matches \\S where resolved:color matches . | authored:color | present",
        ]
        for url in (CASCADE, SHADOW_ROOT):
            self.assertEqual(
                values(url, "\n".join(lines)),
                [values(url, line)[0] for line in lines],
                url,
            )

    def test_a_selector_that_names_a_pseudo_element_is_refused_924(self):
        for table in (
            "A | css:p::before | style:content | = none",
            "A | css:p | style:color | present\nB | css:p::before | style:content | = none",
        ):
            with self.assertRaisesRegex(probe.ProbeError, "names a pseudo-element"):
                values(CASCADE, table)

    def test_a_cell_that_is_not_drawn_is_in_no_column_904(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                '<!doctype html><table id="t"><tr><td hidden>Sea</td><td>Twin</td></tr></table>',
                encoding="utf8",
            )
            (found,) = values(
                page.as_uri(), "A | all css:td | distinct text within column | <= 1"
            )
        self.assertEqual(set(found), {"(none)", "table#t column 1"})

    def test_a_scroller_no_script_can_reach_hides_no_later_selection_924(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                "<!doctype html><style>div { width: 320px; } a { flex: none; width: 300px; }</style>"
                '<div><template shadowrootmode="closed">'
                '<div style="display: flex; overflow-x: auto"><slot></slot></div></template>'
                "<a>One</a><a>Two</a><a>Three</a><a>Four</a><a>Five</a><a>Six</a></div>",
                encoding="utf8",
            )
            _, found = values(
                page.as_uri(),
                "A | css:a | over-image | = 0\nB | css:div > a | tag | present",
            )
        self.assertEqual(len(found), 6)

    def test_two_selections_take_one_call_to_the_page_924(self):
        self.assertEqual(
            self.calls(
                "A | css:p | style:color | present\nB | css:div | style:color | present"
            ),
            (2, 2, 0),
        )

    def test_rules_that_share_a_selection_keep_their_own_filters_847(self):
        got = values(
            CASCADE,
            "A | css:p where style:margin-top >= 20px | style:color | present\n"
            "B | css:p where style:margin-top < 20px | style:color | present\n"
            "C | css:p where style:margin-top >= 20px where style:margin-top >= 0px | style:color | present\n"
            "D | css:p where style:margin-top < 20px where style:margin-top >= 0px | style:color | present\n"
            "E | css:p | style:color | present\n",
        )
        high, low, high_again, low_again, every = (set(g) for g in got)
        self.assertTrue(high and low)
        self.assertEqual((high_again, low_again), (high, low))
        self.assertEqual((high | low, high & low), (every, set()))

    def test_selections_that_share_a_filter_keep_their_own_rows_847(self):
        first, second = (
            set(g)
            for g in values(
                CASCADE,
                "A | css:p where style:margin-top >= 0px | style:color | present\n"
                "B | css:div where style:margin-top >= 0px | style:color | present\n",
            )
        )
        self.assertTrue(first and second)
        self.assertEqual(first & second, set())

    def test_a_selector_the_browser_refuses_is_refused_at_every_read_847(self):
        for _ in range(2):
            with self.assertRaisesRegex(probe.ProbeError, "not a selector"):
                values(CASCADE, "A | css:p:nope( | style:color | present")

    def test_it_reads_once_entrance_animations_finish(self):
        rules = probe.parse("GROW | css:#grow | style:font-size | = 20px")
        swept, _ = probe.sweep(browser(), CASCADE, rules, widths=[1024])
        self.assertEqual(swept[0][1][0].subjects[0].value, "20px")


def revealing(body, script, css=""):
    return (
        "<!doctype html><style>section { margin-top: 1500px; height: 300px }"
        f" .late {{ opacity: 0 }} .late.in {{ opacity: 1 }} {css}</style>"
        f"<p id='top'>Top</p>{body}<script>{script}</script>"
    )


SECTIONS = "".join(
    f'<section class="late"><p id="p{n}">Section {n}</p></section>' for n in (1, 2, 3)
)
OBSERVED_JS = """
const late = new IntersectionObserver((seen) => { for (const s of seen) { %s } });
for (const el of document.querySelectorAll('.late')) late.observe(el);
"""
ONCE_JS = OBSERVED_JS % "if (s.isIntersecting) s.target.classList.add('in');"
WHILE_SEEN_JS = OBSERVED_JS % "s.target.classList.toggle('in', s.isIntersecting);"
SHOW_JS = (
    "const show = () => { for (const el of document.querySelectorAll('.late'))"
    " if (el.getBoundingClientRect().top < innerHeight) el.classList.add('in'); };"
)
PAST_DUE_MS = 150  # measured 150: 0 of 5 loads scrolled on the due-time wait #1102
UNSEEN_CSS = ".late { visibility: hidden } .late.in { visibility: visible }"
EVERY_P = "A | css:p | style:display | = block"
ALL_PASS = {"p#top": "pass", "p#p1": "pass", "p#p2": "pass", "p#p3": "pass"}


class ScrollReveals(unittest.TestCase):  # #929
    def asked(self, html, table=EVERY_P):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(html, encoding="utf8")
            swept, _ = probe.sweep(
                browser(), page.as_uri(), probe.parse(table), widths=[320, 1200]
            )
        return [
            {s.subject.split(" ")[-1].split(":")[0]: s for s in first.subjects}
            for _, (first,) in swept
        ]

    def every_width(self, wanted, html, table=EVERY_P):
        got = [
            {name: s.verdict for name, s in first.items()}
            for first in self.asked(html, table)
        ]
        self.assertEqual(got, [wanted, wanted])

    def test_every_section_an_observer_reveals_is_judged_at_every_width(self):
        self.every_width(ALL_PASS, revealing(SECTIONS, ONCE_JS))

    def test_a_section_revealed_by_a_delayed_transition_is_judged_fully_shown(self):
        self.every_width(
            ALL_PASS,
            revealing(SECTIONS, ONCE_JS, ".late { transition: opacity 2s ease 1s }"),
            "A | css:p | contrast | >= 4.5",
        )

    def test_a_section_a_scroll_listener_reveals_is_judged(self):
        for name, listen in {
            "addEventListener": "addEventListener('scroll', show)",
            "onscroll": "onscroll = show",
            "a slow poll": "setInterval(show, 90)",
            "a poll of how far the page is scrolled": "setInterval(() => {"
            " if (scrollY > 0) document.querySelectorAll('.late').forEach("
            "(el) => el.classList.add('in')); }, 90)",
            "a poll at every frame": "(function poll() { show(); requestAnimationFrame(poll); })()",
            "after a throttle": "let t; addEventListener('scroll', () => {"
            " t ??= setTimeout(() => { t = null; show(); }, 100); })",
        }.items():
            with self.subTest(name):
                self.every_width(
                    ALL_PASS,
                    revealing(
                        SECTIONS,
                        SHOW_JS + listen,
                    ),
                )

    def test_a_section_a_short_timer_reveals_is_judged(self):
        self.every_width(
            ALL_PASS,
            revealing(
                SECTIONS,
                OBSERVED_JS
                % "if (s.isIntersecting) setTimeout(() => s.target.classList.add('in'), 800);",
            ),
        )

    def test_a_section_a_poll_reveals_only_while_in_view_is_judged(self):
        self.every_width(
            ALL_PASS,
            revealing(
                SECTIONS,
                OBSERVED_JS
                % (
                    "if (s.isIntersecting) setInterval(() => { const at = s.target.getBoundingClientRect();"
                    " if (at.top < innerHeight && at.bottom > 0) s.target.classList.add('in'); }, 100);"
                ),
            ),
        )

    def test_a_section_missed_on_a_page_that_reveals_others_is_listed(self):
        in_view = (
            "const seen = () => { for (const el of document.querySelectorAll('.late')) {"
            " const at = el.getBoundingClientRect();"
            " if (at.top < innerHeight && at.bottom > 0) el.classList.add('in'); } };"
        )
        for name, script in {
            "a debounce": "let t; addEventListener('scroll', () => {"
            " clearTimeout(t); t = setTimeout(seen, 150); })",
            "a slow poll": "setInterval(seen, 250)",
        }.items():
            with self.subTest(name):
                for first in self.asked(revealing(SECTIONS, in_view + script)):
                    self.assertEqual(set(first), set(ALL_PASS))
                    self.assertIn("pass", {first[p].verdict for p in ALL_PASS})
                    self.assertIn(
                        probe.reveal.STILL_HIDDEN, {s.why for s in first.values()}
                    )

    def test_a_section_a_timer_that_sets_itself_again_reveals_is_judged(self):
        self.every_width(
            ALL_PASS,
            revealing(
                SECTIONS,
                SHOW_JS
                + "const poll = () => { show(); setTimeout(poll, 100); }; poll();",
            ),
        )

    def test_a_poll_already_late_when_the_page_is_asked_about_is_waited_for_1102(self):
        for (name, start), busy in itertools.product(
            {
                "an interval": "setInterval(show, 90)",
                "a chain": "setTimeout(function poll() { show(); setTimeout(poll, 100); }, 100)",
                "a poll a timer starts": "setTimeout(() => setInterval(show, 90), 0)",
            }.items(),
            (0, PAST_DUE_MS),
        ):
            asked = (
                "async (args) => { window.startPoll();"
                f" const end = performance.now() + {busy}; while (performance.now() < end);"
                f" return ({probe.reveal.WATCHED_JS})(args); }}"
            )
            with (
                self.subTest(name, busy=busy),
                unittest.mock.patch.object(probe.reveal, "WATCHED_JS", asked),
            ):
                self.every_width(
                    ALL_PASS,
                    revealing(SECTIONS, f"{SHOW_JS}window.startPoll = () => {start};"),
                )

    def test_a_section_a_timer_over_a_second_reveals_is_judged(self):
        self.every_width(
            ALL_PASS,
            revealing(
                SECTIONS,
                OBSERVED_JS
                % "if (s.isIntersecting) setTimeout(() => s.target.classList.add('in'), 1500);",
            ),
        )

    def test_a_section_an_observer_reveals_only_at_mid_screen_is_judged(self):
        for name, options, css in (
            (
                "a line",
                "{ rootMargin: '-50% 0px -50% 0px' }",
                "section { height: 40px }",
            ),
            ("most of it", "{ threshold: 0.9 }", "section { height: 600px }"),
        ):
            with self.subTest(name):
                self.every_width(
                    ALL_PASS,
                    revealing(
                        SECTIONS + "<section></section>",
                        ONCE_JS.replace("} });", f"}} }}, {options});"),
                        css,
                    ),
                )

    def test_a_section_drawn_frame_by_frame_is_read_once_it_stops(self):
        for name, late in {"at once": 0, "after a wait": 600}.items():
            with self.subTest(name):
                self.every_width(
                    ALL_PASS,
                    revealing(
                        SECTIONS,
                        OBSERVED_JS
                        % (
                            "if (!s.isIntersecting || s.target.began) continue;"
                            " const began = s.target.began = performance.now();"
                            " (function grow() { const done = Math.min(1, Math.max(0,"
                            f" (performance.now() - began - {late}) / 700));"
                            " s.target.style.cssText = `opacity: ${done}; transform: scale(${(1 + done) / 2})`;"
                            " if (done < 1) requestAnimationFrame(grow); })();"
                        ),
                        "p { height: 40px }",
                    ),
                    "A | css:p | height | = 40px",
                )

    def test_text_that_never_stops_is_listed_unless_it_moved_from_the_start(self):
        moving = (
            "const move = (el) => { let at = 0; (function on() { el.style.marginLeft ="
            " `${at = (at + 1) % 90}px`; requestAnimationFrame(on); })(); };"
        )
        with unittest.mock.patch.object(probe.reveal, "MOVING_MOST_MS", 200):
            self.every_width(
                {**ALL_PASS, "p#p2": "unjudged"},
                revealing(
                    SECTIONS,
                    ONCE_JS
                    + moving
                    + "move(document.querySelector('#top'));"
                    + "new IntersectionObserver(([s], self) => { if (!s.isIntersecting) return;"
                    " self.disconnect(); move(s.target); }).observe(document.querySelector('#p2'))",
                ),
            )

    def test_text_a_slow_request_brings_is_judged(self):
        class Slow(localhost.Quiet):
            def do_GET(self):  # noqa: N802
                late = self.path == "/late"
                if late:
                    time.sleep(0.4)
                self.send_response(200)
                self.send_header("content-type", "text/html")
                self.end_headers()
                self.wfile.write(b"<p id=p1>Late</p>" if late else html.encode())

        for name, ask in {
            "fetch": "fetch('/late').then((r) => r.text()).then(show)",
            "XMLHttpRequest": "const r = new XMLHttpRequest(); r.open('GET', '/late');"
            " r.onload = () => show(r.responseText); r.send()",
        }.items():
            html = revealing(
                "<section></section>",
                "new IntersectionObserver(([s], self) => { if (!s.isIntersecting) return;"
                f" self.disconnect(); const show = (t) => {{ s.target.innerHTML = t; }}; {ask};"
                " }).observe(document.querySelector('section'))",
            )
            with self.subTest(name), localhost.served(Slow) as url:
                swept, _ = probe.sweep(
                    browser(), url, probe.parse(EVERY_P), widths=[320]
                )
                ((_, (first,)),) = swept
                self.assertEqual(
                    [(s.subject.split(" ")[-1], s.verdict) for s in first.subjects],
                    [("p#top", "pass"), ("p#p1", "pass")],
                )

    def test_text_the_page_removes_once_passed_is_listed(self):
        removes = (
            "addEventListener('scroll', () => { if (scrollY > 900)"
            " document.querySelector('#away')?.remove(); })"
        )
        body = (
            '<main><div id="away"><p id="gone">Gone</p><button id="go">Go</button></div></main>'
            "<section></section><section></section>"
        )
        for table, wanted in {
            EVERY_P: {"p#top": "pass", "p#gone": "unjudged"},
            "A | css:main > #away p | style:display | = none": {"p#gone": "unjudged"},
            "A | css:header p | style:display | = none": {},
            "A | css:p | count | = 2": {"p#gone": "unjudged"},
            "A | role:button | height | > 900px": {"button#go": "unjudged"},
            "A | role:link | height | > 900px": {},
        }.items():
            with self.subTest(table):
                self.every_width(wanted, revealing(body, removes), table)

    def test_text_the_page_draws_again_as_it_was_is_not_listed(self):
        for name, redraw in {
            "at once": "at.innerHTML = at.innerHTML;",
            "after it is emptied": "const was = at.innerHTML; at.replaceChildren(); at.innerHTML = was;",
        }.items():
            with self.subTest(name):
                self.every_width(
                    {"p#top": "pass", "p#again": "pass"},
                    revealing(
                        '<main><p id="again">Again</p></main><section></section>',
                        "addEventListener('scroll', () => {"
                        f" const at = document.querySelector('main'); {redraw} }})",
                    ),
                )

    def test_text_redrawn_with_other_words_is_not_listed(self):
        self.every_width(
            {"p#top": "pass", "p.count": "pass"},
            revealing(
                "<main></main><section></section>",
                "let n = 0; const draw = () => { document.querySelector('main').innerHTML"
                " = `<p class=count>${n++}</p>`; }; draw(); addEventListener('scroll', draw);",
            ),
        )

    def test_removed_text_is_listed_only_under_the_role_it_had(self):
        removes = "addEventListener('scroll', () => document.querySelector('#gone')?.remove())"
        for gone, wanted in {
            '<p id="gone">Gone</p>': "pass",
            '<nav id="gone" role="navigation">Gone</nav>': "unjudged",
        }.items():
            with self.subTest(gone):
                for first in self.asked(
                    revealing(gone + "<section></section>", removes),
                    "A | role:navigation | count | = 0",
                ):
                    self.assertIn(wanted, {s.verdict for s in first.values()})

    def test_a_page_whose_timers_never_read_its_place_is_not_scrolled(self):
        for name, script in {
            "a ticker": "setInterval(() => { document.title = Date.now(); }, 90)",
            "a chain": "(function next() { setTimeout(next, 50); })()",
            "one late measurement": "setTimeout(() => scrollY, 50)",
        }.items():
            with (
                self.subTest(name),
                unittest.mock.patch.object(
                    probe.reveal, "THROUGH_JS", "() => { throw Error('scrolled'); }"
                ),
            ):
                self.every_width({"p#top": "pass"}, revealing("", script))

    def test_text_a_slow_ticker_moves_is_judged(self):
        move = (
            "let x = 0; addEventListener('scroll', () => {}); const move = () => {"
            " x = (x + 1) % 200; document.querySelector('#m').style.translate = `${-x}px`; };"
        )
        for name, tick in {
            "an interval": "setInterval(move, 90)",
            "a chain": "(function next() { move(); setTimeout(next, 90); })()",
        }.items():
            with self.subTest(name):
                self.every_width(
                    {"p#top": "pass", "p#m": "pass"},
                    revealing(
                        '<p id="m">Free delivery</p><section></section>', move + tick
                    ),
                )

    def test_text_added_once_its_place_is_scrolled_to_is_judged(self):
        self.every_width(
            {"p#top": "pass", "p#p1": "pass"},
            revealing(
                "<section></section>",
                "new IntersectionObserver(([s], self) => { if (!s.isIntersecting) return; self.disconnect();"
                " s.target.innerHTML = '<p id=p1>Late</p>'; }).observe(document.querySelector('section'))",
            ),
        )

    def test_sections_revealed_in_a_panel_that_scrolls_are_judged(self):
        for name, css in {
            "down": "#panel { height: 300px; overflow-y: auto }",
            "across": "#panel { display: flex; overflow-x: auto }"
            " section { margin: 0 0 0 3000px; flex: none; width: 200px }",
        }.items():
            with self.subTest(name):
                self.every_width(
                    ALL_PASS,
                    revealing(f'<div id="panel">{SECTIONS}</div>', ONCE_JS, css),
                )

    def test_a_section_a_panels_own_handler_reveals_is_judged(self):
        self.every_width(
            ALL_PASS,
            revealing(
                f'<div id="panel">{SECTIONS}</div>',
                "document.querySelector('#panel').onscroll = () => {"
                " for (const el of document.querySelectorAll('.late'))"
                " if (el.getBoundingClientRect().top < 300) el.classList.add('in'); }",
                "#panel { height: 300px; overflow-y: auto }",
            ),
        )

    def test_a_section_drawn_only_while_in_view_is_listed_as_not_judged(self):
        for name, css in {
            "opacity": "",
            "visibility": UNSEEN_CSS,
            "clip": ".late { opacity: 1; clip-path: inset(100%) } .late.in { clip-path: none }",
            "a delayed fade": ".late.in { transition: opacity 2s ease 1s }",
        }.items():
            with self.subTest(name):
                for first in self.asked(revealing(SECTIONS, WHILE_SEEN_JS, css)):
                    self.assertEqual(first["p#top"].verdict, "pass")
                    for n in (1, 2, 3):
                        held = first[f"p#p{n}"]
                        self.assertEqual(held.verdict, "unjudged")
                        self.assertEqual(held.why, probe.reveal.SEEN_ONCE)

    def test_a_filter_or_a_role_keeps_no_undrawn_section_off_the_list(self):
        buttons = "".join(
            f'<section class="late"><button id="b{n}">Go</button></section>'
            for n in (1, 2)
        )
        for table in (
            "A | css:button where contrast > 20 | height | > 1px",
            "A | role:button | height | > 1px",
            "A | role:button | authored:color | absent",
        ):
            with self.subTest(table):
                self.every_width(
                    {"button#b1": "unjudged", "button#b2": "unjudged"},
                    revealing(buttons, WHILE_SEEN_JS, UNSEEN_CSS),
                    table,
                )

    def test_a_count_a_distinct_and_a_compared_read_list_what_they_missed(self):
        for name, table in {
            "count": "A | css:p | count | = 1",
            "distinct": "A | css:p | distinct style:font-size | <= 1",
            "compared": "A | css:#top | style:font-size | >= all of (css:section p) style:font-size",
        }.items():
            with self.subTest(name):
                for first in self.asked(revealing(SECTIONS, WHILE_SEEN_JS), table):
                    listed = {n for n, s in first.items() if s.verdict == "unjudged"}
                    self.assertEqual(listed, {"p#p1", "p#p2", "p#p3"})

    def test_text_a_timer_leaves_hidden_past_the_scroll_is_listed(self):
        for name, late in {
            "a long timer": "setTimeout(() => s.target.classList.add('in'), 60000)",
            "an interval": "setInterval(() => {}, 50)",
        }.items():
            with self.subTest(name):
                for first in self.asked(
                    revealing(SECTIONS, OBSERVED_JS % f"if (s.isIntersecting) {late};")
                ):
                    self.assertEqual(first["p#p3"].verdict, "unjudged")
                    self.assertEqual(first["p#p3"].why, probe.reveal.STILL_HIDDEN)

    def test_an_observed_section_still_hidden_is_listed(self):
        late = "setTimeout(() => s.target.classList.add('in'), 60000)"
        for name, script, css in (
            (
                "over the page",
                OBSERVED_JS % f"if (s.isIntersecting) {late};",
                "main { position: fixed; inset: 0; overflow-y: auto }",
            ),
            (
                "by a scroll-driven animation",
                "",
                "@keyframes pass { 0%, 100% { opacity: 0 } 50% { opacity: 1 } }"
                " .late { animation: pass linear both; animation-timeline: view() }",
            ),
        ):
            with self.subTest(name):
                for first in self.asked(
                    revealing(f"<main>{SECTIONS}</main>", script, css)
                ):
                    self.assertEqual(first["p#p2"].why, probe.reveal.STILL_HIDDEN)

    def test_a_panel_is_scrolled_only_so_far_and_the_rest_listed(self):
        for screens, judged in {8: {"p#top", "p#p1"}, 1: {"p#top"}}.items():
            with (
                self.subTest(screens=screens),
                unittest.mock.patch.object(probe.reveal, "PANEL_SCREENS_MOST", screens),
            ):
                self.every_width(
                    {p: "pass" if p in judged else "unjudged" for p in ALL_PASS},
                    revealing(
                        f'<div id="panel">{SECTIONS}</div>',
                        "for (const el of document.querySelectorAll('.late')) el.parentElement"
                        ".addEventListener('scroll', () => { if (el.getBoundingClientRect().top"
                        " < innerHeight) setTimeout(() => el.classList.add('in')); });",
                        "#panel { height: 300px; overflow-y: auto }",
                    ),
                )

    def test_a_message_hidden_in_its_place_by_no_scroll_stays_left_out(self):
        for name, script in {
            "a throttled listener": "let t; addEventListener('scroll', () => {"
            " t ??= setTimeout(() => { t = null; }, 100); })",
            "a clock": "addEventListener('scroll', () => {}); setInterval(() => {}, 1000)",
            "a timer the scroll sets again": "let t; addEventListener('scroll', () => {"
            " clearTimeout(t); t = setTimeout(() => {}, 1500); })",
            "a chain of long timers": "addEventListener('scroll', () => {});"
            " const next = () => setTimeout(next, 60000); setTimeout(() => { next();"
            " setInterval(next, 50); }, 0)",
            "a poll slower than any reveal": "addEventListener('scroll', () => {});"
            " setInterval(() => scrollY, 1200); addEventListener('scroll', () => {"
            " setTimeout(() => {}, 1400); })",
            "an observer of the block it is in": "new IntersectionObserver(() => {})"
            ".observe(document.querySelector('form'))",
        }.items():
            with self.subTest(name):
                self.every_width(
                    {"p#top": "pass"},
                    revealing(
                        '<form><p id="error" style="visibility: hidden">No</p></form>'
                        "<section></section><section></section>",
                        script,
                    ),
                )

    def test_text_a_page_with_no_reveal_hides_stays_left_out(self):
        hidden = (
            '<div style="position: absolute; opacity: 0"><p id="menu">Menu</p></div>'
            '<p id="row" style="opacity: 0">Hover</p>'
        )
        for name, script in {
            "no script": "",
            "a scroll listener": "addEventListener('scroll', () => {})",
        }.items():
            with self.subTest(name):
                self.every_width({"p#top": "pass"}, revealing(hidden, script))

    def test_a_menu_laid_over_a_page_with_timers_stays_left_out(self):
        self.every_width(
            {"p#top": "pass"},
            revealing(
                '<div style="position: absolute; opacity: 0"><p id="menu">Menu</p></div>'
                "<section></section>",
                "addEventListener('scroll', () => setTimeout(() => {}, 60000));",
            ),
        )

    def test_an_empty_bar_that_grows_with_the_scroll_is_not_listed(self):
        self.every_width(
            {"p#top": "pass"},
            revealing(
                '<div id="bar" style="height: 4px; width: 0"></div><section></section>',
                "addEventListener('scroll', () => {"
                " document.querySelector('#bar').style.width = scrollY / 10 + 'px'; })",
                "#bar { position: fixed; top: 0; overflow: hidden }",
            ),
            "A | css:p, #bar | height | > 1px",
        )

    def test_the_page_is_read_from_its_top_with_its_panels_where_they_were(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                revealing(
                    f'<div id="panel">{SECTIONS}</div>',
                    ONCE_JS + "document.querySelector('#panel').scrollTop = 40;",
                    "#panel { height: 300px; overflow-y: auto; margin-bottom: 4000px }",
                ),
                encoding="utf8",
            )
            seen = [
                at.evaluate(
                    "() => [scrollY, document.querySelector('#panel').scrollTop]"
                )
                for _, at, _ in probe.pages(
                    browser(),
                    page.as_uri(),
                    widths=[320],
                    heights=conditions.HEIGHTS,
                    timeout=runner.LOAD_TIMEOUT_MS,
                    given={},
                )
            ]
        self.assertEqual(seen, [[0, 40]])

    def test_a_heading_a_throttled_listener_restyles_is_read_as_at_the_top(self):
        self.every_width(
            ALL_PASS,
            revealing(
                SECTIONS,
                ONCE_JS
                + "let t; addEventListener('scroll', () => { t ??= setTimeout(() => {"
                " t = null; document.querySelector('#top').classList.toggle('away', scrollY > 0);"
                " }, 300); });",
                ".away { display: flex }",
            ),
        )

    def test_a_page_that_grows_for_ever_as_it_is_scrolled_is_refused(self):
        grows = revealing(
            "<footer>End</footer>",
            "new IntersectionObserver(([s], self) => { if (!s.isIntersecting) return;"
            " const more = document.createElement('div'); more.style.height = '9000px';"
            " s.target.before(more); self.unobserve(s.target); self.observe(s.target); })"
            ".observe(document.querySelector('footer'))",
        )
        with (
            unittest.mock.patch.object(conditions, "SCREENS_MOST", 20),
            self.assertRaisesRegex(runner.UnmeasurableError, "runs past 20 screens"),
        ):
            self.asked(grows)

    def test_a_long_page_that_ends_is_judged_to_its_end(self):
        with unittest.mock.patch.object(conditions, "SCREENS_MOST", 2):
            self.every_width(ALL_PASS, revealing(SECTIONS, ONCE_JS))

    def test_a_page_opened_unwatched_is_refused(self):
        with (
            conditions.open_page(
                browser(), CASCADE, width=320, timeout=runner.LOAD_TIMEOUT_MS
            ) as page,
            self.assertRaisesRegex(probe.reveal.UnwatchedError, "WATCH_JS") as refused,
        ):
            probe.reveal.through(page)
        self.assertEqual(refused.exception.url, CASCADE)

    def test_a_face_only_revealed_text_asks_for_is_refused_where_it_fails(self):
        with self.assertRaisesRegex(runner.UnmeasurableError, "Gone"):
            self.asked(
                revealing(
                    "<main></main><section></section>",
                    "addEventListener('scroll', () => { document.querySelector('main')"
                    ".innerHTML = '<p style=\"font-family: Gone\">Late</p>'; })",
                    "@font-face { font-family: Gone; src: url(gone.woff2) }",
                )
            )


class Memory(unittest.TestCase):
    def test_a_sweep_keeps_no_page_it_has_reloaded_833(self):
        kept = []
        for _, page, _ in probe.pages(
            browser(),
            CASCADE,
            widths=range(1000, 1060, 10),
            heights=probe.conditions.HEIGHTS,
            timeout=runner.LOAD_TIMEOUT_MS,
            given={},
        ):
            devtools = page.context.new_cdp_session(page)
            kept.append(devtools.send("Memory.getDOMCounters")["documents"])
        self.assertEqual(kept[1:], kept[:1] * 5)

    def test_a_page_reloaded_uncollected_is_kept_833(self):
        with probe.conditions.open_page(
            browser(), CASCADE, width=1000, timeout=runner.LOAD_TIMEOUT_MS
        ) as page:
            devtools = page.context.new_cdp_session(page)
            kept = []
            for width in range(1000, 1060, 10):
                conditions.load(page, CASCADE, width, probe.conditions.HEIGHTS)
                kept.append(devtools.send("Memory.getDOMCounters")["documents"])
        self.assertGreater(max(kept), kept[0])


class Findings(unittest.TestCase):
    def test_a_miss_outranks_a_value_not_judged_in_the_finding(self):
        rules = probe.parse(
            "U | css:#var-short | style:margin | >= 4px\n"
            "F | css:#var-short | style:margin | >= 4px\n"
            "F | css:#ua | style:margin-top | >= 20px\n"
            "P | css:#ua | style:margin-top | >= 4px\n"
        )
        swept, _ = probe.sweep(browser(), CASCADE, rules, widths=[1024])
        found = probe.findings(rules, swept)
        self.assertEqual(
            [
                (f["id"], f["answer"], len(f["misses"]), len(f["unjudged"]))
                for f in found
            ],
            [("U", "not judged", 0, 1), ("F", "fail", 1, 1), ("P", "pass", 0, 0)],
        )

    def test_results_without_their_passes_keep_the_findings_and_one_pass_847(self):
        rules = probe.parse(
            "P | css:p | style:color | present\n"
            "F | css:p | style:margin-top | >= 20px\n"
            "N | css:#none-such | style:color | present\n"
        )
        whole, _ = probe.sweep(browser(), CASCADE, rules, widths=[1024])
        lean = [(width, probe.unpassed(got)) for width, got in whole]
        self.assertEqual(probe.findings(rules, lean), probe.findings(rules, whole))
        (_, (passed, failed, none)), (_, (all_passed, all_failed, _)) = (
            lean[0],
            whole[0],
        )
        self.assertGreater(len(all_passed.subjects), 1)
        self.assertEqual(passed.subjects, all_passed.subjects[:1])
        self.assertEqual(
            failed.subjects, [s for s in all_failed.subjects if s.verdict != "pass"]
        )
        self.assertEqual(none.subjects, [])


class Refusals(unittest.TestCase):
    def test_a_bad_table_line_names_its_line(self):
        for line, why in (
            ("A | css:p | style:color", "ID \\| SELECTS"),
            ("A | css:p | style:color | = red | blue", "ID \\| SELECTS"),
            ("A | xpath://p | style:color | = red", "SELECTS wants"),
            ("A | all fonts | face:display | = swap", "drop all"),
            ("A | css:p | face:display | = swap", "face: reads go with fonts"),
            ("A | fonts | style:color | = red", "face: reads go with fonts"),
            ("A | role:Button! | count | = 1", "not an ARIA role"),
            ("A | css:p | colour:x | = red", "READS wants"),
            ("A | css:p | distinct count | = 1", "distinct wants"),
            (
                "A | css:p | attr:href as alpha | = 1",
                "only style, ground, backdrop, decl, paint, switch, footer-ground take as",
            ),
            ("A | css:p | switch-own as hex | = 1", "take as"),
            ("A | css:p | switch:contrast | > 1", "switch: reads on, off"),
            ("A | css:p | paint:glow | present", "paint: reads fill, edge"),
            ("A | css:p | shade:mean | > 1", "shade: reads least, most"),
            ("A | css:p | style:color as hex | > 1", "compares numbers"),
            (
                "A | css:p | style:color on style:background-color | > 1",
                "on sets one decl",
            ),
            ("A | css:p | selector | = p", "read the sheet's rules"),
            ("A | css:p | style:color | ~ red", "MUST wants"),
            ("A | css:p | style:width | >= wide", "not a number"),
            ("A | css:p | authored:width | >= 4px", "compares numbers"),
            ("A | css:p | style:color | matches (", "not a regular expression"),
        ):
            with (
                self.subTest(line=line),
                self.assertRaisesRegex(probe.TableError, "line 2: .*" + why),
            ):
                probe.parse("# a comment\n" + line)
        with self.assertRaisesRegex(probe.TableError, "no rule"):
            probe.parse("# only a comment\n")

    def test_the_program_exits_2_on_a_bad_table_or_an_undeclared_part(self):
        with tempfile.TemporaryDirectory() as out:
            bad = os.path.join(out, "bad.table")
            with open(bad, "w", encoding="utf8") as fh:
                fh.write("A | css:p | style:color\n")
            r = run(RUNNER, "--table", bad, "--out", out, *SWEEP)
            self.assertEqual(r.returncode, 2)
            self.assertIn("line 1", r.stderr)
            stale = os.path.join(out, "probe.json")
            pathlib.Path(stale).write_text("{}", encoding="utf8")
            r = run(RUNNER, "--table", TABLE, "--out", out, *SWEEP)
            self.assertEqual(r.returncode, 2)
            self.assertFalse(
                os.path.exists(stale), "an earlier run's values outlive a failed one"
            )
            self.assertIn("no part named 'hero'", r.stderr)
            r = run(RUNNER, "--table", TABLE, "--out", out, "--part", "hero", *SWEEP)
            self.assertEqual(r.returncode, 2)
            self.assertIn("--part wants NAME=SELECTOR", r.stderr)

    def test_it_refuses_heights_that_are_not_three_numbers_naming_an_example(
        self,
    ):  # #653
        with tempfile.TemporaryDirectory() as out:
            for heights in ("tall,900,700", "900,700"):
                r = run(RUNNER, "--table", TABLE, "--out", out, "--heights", heights)
                self.assertEqual(r.returncode, 2)
                self.assertRegex(
                    r.stderr,
                    r"--heights wants three heights in px, e\.g\. \d+,\d+,\d+\n",
                )

    def t_part(self, *args):
        with tempfile.TemporaryDirectory() as out:
            r = declaring(out)(*args)
            self.assertIn(r.returncode, (0, 1), r.stderr)
            with open(os.path.join(out, "probe.json"), encoding="utf8") as fh:
                got = json.load(fh)
        return r.returncode, got["answers"]["T-PART"], got["parts"]

    def test_the_parts_declaration_maps_part_lines_and_part_overrides_it(self):
        hero = '{"declared": {"hero": ".hero"}}'
        self.assertEqual(self.t_part(hero), self.t_part(None, "--part", "hero=.hero"))
        self.assertEqual(self.t_part(hero)[1], "fail")
        over = self.t_part(hero, "--part", "hero=.nothing")
        self.assertEqual(over[1], "no match")

    def test_a_part_line_on_a_part_declared_null_selects_nothing_933(self):
        names = ["hero", "form", "card", "tag", "badge"]
        null = json.dumps({"declared": dict.fromkeys(names)})
        _, answer, parts = self.t_part(null)
        self.assertEqual((answer, list(parts)), ("no match", names))
        self.assertEqual(self.t_part(null, "--part", "hero=.hero")[1], "fail")

    def test_it_refuses_a_parts_declaration_it_cannot_use_naming_the_way_out(
        self,
    ):
        form = '{"declared": {<part>: <its CSS selector, or null>}}'
        with tempfile.TemporaryDirectory() as out:
            run_at = declaring(out)
            for text, why in (
                ("{", "is not JSON"),
                ('{"parts": []}', 'has no "declared" object'),
                ('{"declared": {"hero": ""}}', "declares hero with neither"),
            ):
                r = run_at(text)
                self.assertEqual(r.returncode, 2, text)
                self.assertIn(why, r.stderr)
                self.assertIn(form, r.stderr)


class Grammar(unittest.TestCase):
    def judge(self, line, got, refs=None):
        rule = probe.parse(line)[0]
        (wanted, *_) = probe.Rows(None, [rule], {}).plan.values()
        row = {
            "subject": "x",
            "uid": 1,
            "groups": {},
            "fontSize": 16,
            "rootSize": 16,
            "by": dict(zip(wanted.specs, got, strict=True)),
        }
        found = probe.judged(rule, [row], refs, {})
        return (found[0].verdict, found[0].value) if found else None

    def test_where_filters_take_the_shortest_read_that_leaves_a_must_309(self):
        rule = probe.parse(
            "A | css:p where style:font-size < 16px where lines >= 2 | text | present"
        )[0]
        self.assertEqual(
            [(r.text, m.text) for r, m in rule.select.where],
            [("style:font-size", "< 16px"), ("lines", ">= 2")],
        )

    def test_a_where_filter_drops_the_elements_it_does_not_hold_for(self):
        line = "A | css:p where style:font-size < 16px | style:color | = rgb(0, 0, 0)"
        black = {"value": "rgb(0, 0, 0)"}
        self.assertEqual(
            self.judge(line, [{"value": "14px"}, black]), ("pass", "rgb(0, 0, 0)")
        )
        self.assertIsNone(self.judge(line, [{"value": "16px"}, black]))

    def test_two_reads_combine(self):
        size, height = {"value": "16px"}, {"value": "24px"}
        self.assertEqual(
            self.judge(
                "A | css:p | style:line-height per style:font-size | between 1.4 and 1.6",
                [height, size],
            ),
            ("pass", 1.5),
        )
        self.assertEqual(
            self.judge(
                "A | css:p | style:font-size times xheight | >= 8.32px",
                [size, {"value": 0.52}],
            ),
            ("pass", "8.32px"),
        )
        self.assertEqual(
            self.judge(
                "A | css:b | style:font-weight minus parent style:font-weight | >= 300",
                [{"value": "700"}, {"value": "600"}],
            ),
            ("miss", 100.0),
        )
        self.assertEqual(
            self.judge(
                "A | css:p | style:font-size per style:width | > 0",
                [size, {"value": "50%"}],
            )[0],
            "unjudged",
        )

    def test_equal_compares_quantities_as_numbers_and_normal_spacing_is_zero(self):
        self.assertEqual(
            self.judge(
                "A | css:p | style:letter-spacing | = 0px", [{"value": "normal"}]
            )[0],
            "pass",
        )
        self.assertEqual(
            self.judge(
                "A | css:p | style:letter-spacing | = 0px", [{"value": "0.32px"}]
            )[0],
            "miss",
        )
        self.assertEqual(
            self.judge(
                "A | css:p | style:color | = rgb(0, 0, 0)", [{"value": "rgb(0,  0, 0)"}]
            )[0],
            "pass",
        )

    def test_multiple_of_a_step(self):
        self.assertEqual(
            self.judge(
                "A | css:p | style:padding-top | multiple of 4px", [{"value": "12px"}]
            )[0],
            "pass",
        )
        self.assertEqual(
            self.judge(
                "A | css:p | style:padding-top | multiple of 4px", [{"value": "10px"}]
            )[0],
            "miss",
        )

    def test_within_a_share_of_another_read(self):
        line = "A | css:code | style:font-size | within 3% of parent style:font-size"
        self.assertEqual(
            self.judge(line, [{"value": "15.6px"}, {"value": "16px"}])[0], "pass"
        )
        self.assertEqual(
            self.judge(line, [{"value": "15px"}, {"value": "16px"}])[0], "miss"
        )

    def test_a_scope_word_alone_is_a_value_not_a_read_520(self):
        must = probe.parse("A | css:input | attr:enterkeyhint | = next")[0].must
        self.assertEqual((must.values, must.ref), (("next",), None))
        must = probe.parse("A | css:p | style:color | = next style:color")[0].must
        self.assertEqual(must.ref.read.scope, "next")

    def test_all_of_holds_against_every_other_element(self):
        line = "A | part:cta | height | > all of (role:button) height"
        others = [(1, "53px", {}), (2, "45px", {})]
        self.assertEqual(self.judge(line, [{"value": "53px"}], others)[0], "pass")
        self.assertEqual(
            self.judge(line, [{"value": "53px"}], [*others, (3, "53px", {})])[0], "miss"
        )

    def test_one_of_holds_against_any_other_element_948(self):
        line = "A | part:cta | height | = one of (role:button) height"
        near, far, unread = (2, "53px", {}), (3, "45px", {}), (4, "5s", {})
        for others, verdict in (
            ([far, near], "pass"),
            ([unread, near], "pass"),
            ([far], "miss"),
            ([], "pass"),
        ):
            with self.subTest(others):
                got = self.judge(line, [{"value": "53px"}], others)
                self.assertEqual(got[0], verdict)

    def test_not_matches_and_a_lens(self):
        self.assertEqual(
            self.judge(
                "A | css:p | style:font-family | not matches (?i)mono",
                [{"value": '"DejaVu Sans Mono"'}],
            )[0],
            "miss",
        )
        white = {"value": "rgb(255, 255, 255)", "rgba": [255, 255, 255, 255]}
        self.assertEqual(
            self.judge("A | css:p | ground as luminance | >= 0.1791", [white]),
            ("pass", 1.0),
        )

    def test_page_tint_is_the_lesser_of_a_grounds_chroma_and_its_distance_893(self):
        navy, grey, amber = [15, 20, 27, 255], [18, 18, 18, 255], [60, 45, 22, 255]
        for name, pair, tinted in (
            ("a wash of another hue", [amber, navy], True),
            ("a wash on a grey page", [amber, grey], True),
            ("a grey on a tinted page", [grey, amber], False),
            (
                "a tint near the page's own",
                [[31, 42, 66, 255], [24, 34, 56, 255]],
                False,
            ),
            ("the page itself", [amber, amber], False),
        ):
            with self.subTest(name):
                self.assertEqual(
                    self.judge("A | css:p | page-tint | >= 0.025", [{"pair": pair}])[0],
                    "pass" if tinted else "miss",
                )

    def test_the_chroma_share_counts_each_drawn_pixel_across_tiles(self):
        tiles = [
            np.array([[[255, 0, 0], [255, 0, 0]], [[0, 0, 255], [0, 0, 0]]], np.uint8),
            np.array([[[255, 0, 0], [0, 0, 0]]], np.uint8),
        ]
        read = probe.parse("A | css:p | pixels:chroma-share 0.05 | present")[0].read
        self.assertEqual(
            probe._pixels(read, probe._histogram(map(probe._counted, tiles))),
            (0.6667, None),
        )

    def test_a_frame_the_page_drops_mid_read_is_skipped_and_any_other_error_is_not_894(
        self,
    ):
        def page(detached):
            frame = unittest.mock.Mock()
            frame.frame_element.side_effect = PlaywrightError("Frame was detached")
            frame.is_detached.return_value = detached
            return unittest.mock.Mock(**{"main_frame.child_frames": [frame]})

        probe._cover_framed_pages(page(detached=True))
        with self.assertRaises(PlaywrightError):
            probe._cover_framed_pages(page(detached=False))

    def test_a_bad_line_is_refused(self):
        for line, why in (
            (
                "A | css:p where distinct style:color <= 2 | text | present",
                "where reads each element",
            ),
            (
                "A | css:p where text = all of (css:a) text | text | present",
                "where compares within",
            ),
            ("A | css:p | text | > all of (css:a text", r"all of \( wants its closing"),
            ("A | css:p | text | = one of (css:a text", r"one of \( wants its closing"),
            ("A | css:p | decl:color | present", "select sheet"),
            ("A | sheet | style:color | present", "sheet takes only"),
            (
                "A | css:p | parent authored:color | present",
                "parent reads another element",
            ),
            (
                "A | css:p | parent resolved:color | present",
                "parent reads another element",
            ),
            ("A | css:p | text of ::marker | present", "goes with a style"),
            ("A | css:p | pixels:chroma-share x | present", "wants a number"),
            ("A | css:p | distinct style:color within grid | <= 1", "within wants"),
            (
                "A | css:p | style:width | within 3% of 16px",
                "within N% of wants a read",
            ),
        ):
            with self.subTest(line):
                self.assertRaisesRegex(probe.TableError, why, probe.parse, line)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
