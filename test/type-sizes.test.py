import contextlib
import json
import os
import pathlib
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

style = siblings.load(SCRIPTS, "check-style.py")
sizes = style.type_sizes
runner = siblings.load(SCRIPTS, "runner.py")
conditions = siblings.load(SCRIPTS, "conditions.py")

with open(style.TABLE, encoding="utf8") as fh:
    (BLOCK,) = [b for b in style.parse(fh.read()) if b.kind == "sizes"]
OPEN = contextlib.ExitStack()
BROWSER = None
PHONE, DESKTOP = conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH
# guess, #795
CLI_TIMEOUT_S = 300
PROSE = "<p>Quiet rooms a short walk from the harbour, with breakfast until noon.</p>"
FLUID = """
h1 { font-size: 2rem } h2 { font-size: 1.3125rem } h3 { font-size: 1.125rem }
@media (min-width: 40em) { h1 { font-size: 3rem } h2 { font-size: 1.5rem } }
"""
OUTLINE = (
    f"<h1>Rooms by the sea</h1>{PROSE}<h2>Our rooms</h2>{PROSE}<h3>Garden</h3>{PROSE}"
)


def setUpModule():
    global BROWSER
    BROWSER = OPEN.enter_context(runner.chromium())


def tearDownModule():
    OPEN.close()


def paged(body, css=""):
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Rooms</title><style>body {{ margin: 0 }} {css}</style><body>{body}"
    )


def judged(rid, body, css="", *, parts=None, brief=None, devices=None):
    with tempfile.TemporaryDirectory() as folder:
        page = pathlib.Path(folder, "page.html")
        page.write_text(paged(body, css), encoding="utf8")
        found, _ = style.run(
            BROWSER,
            page.as_uri(),
            [BLOCK],
            widths=[],
            heights=conditions.HEIGHTS,
            parts=parts or {},
            brief=brief or {},
            timeout=runner.LOAD_TIMEOUT_MS,
            one_page=True,
            devices=devices or (conditions.LOW, conditions.HIGH),
        )
    return next(f for f in found[0][1] if f["id"] == f"vault.{rid}")


class Case(unittest.TestCase):
    def gives(self, answer, rid, body, css="", **given):
        got = judged(rid, body, css, **given)
        self.assertEqual(got["answer"], answer, got)
        return got["misses"] or got["unjudged"]


class SizeCount(Case):
    @staticmethod
    def spread(count, gap="0"):
        return "".join(
            f'<div style="font-size: {12 + 2 * n}px; margin-bottom: {gap}">Rooms by the sea</div>'
            for n in range(count)
        )

    def test_nine_sizes_a_site_pass_and_ten_fail(self):
        self.gives("pass", "size-count", self.spread(9, "100vh"))
        misses = self.gives("fail", "size-count", self.spread(10, "100vh"))
        self.assertEqual({m["read"] for m in misses}, {"site-sizes"})
        self.assertEqual({m["value"] for m in misses}, {10})

    def test_five_sizes_a_screen_pass_and_six_fail(self):
        self.gives("pass", "size-count", self.spread(5))
        misses = self.gives("fail", "size-count", self.spread(6))
        self.assertEqual({m["read"] for m in misses}, {"screen-sizes"})

    def test_a_fixed_bars_size_counts_on_every_screen(self):
        bar = '<div style="position: fixed; bottom: 0; font-size: 30px">Book</div>'
        body = f'<div style="height: 200vh"></div>{self.spread(5)}<div style="height: 200vh"></div>'
        self.gives("pass", "size-count", body)
        self.gives("fail", "size-count", bar + body)

    def test_a_logo_hidden_text_and_text_in_a_drawing_are_not_counted(self):
        extra = (
            '<header><span class="logo" style="font-size: 40px">Harbour</span></header>'
            '<div style="font-size: 41px; visibility: hidden">Gone</div>'
            '<svg width="90" height="50"><text y="40" font-size="42">Map</text></svg>'
        )
        self.gives("pass", "size-count", extra + self.spread(5))
        named = '<b id="mark" style="font-size: 40px">Harbour</b>'
        self.gives("fail", "size-count", named + self.spread(5))
        self.gives(
            "pass", "size-count", named + self.spread(5), parts={"logo": "#mark"}
        )


class HeadingSizes(Case):
    def test_levels_that_step_down_pass(self):
        self.gives("pass", "heading-sizes", OUTLINE, FLUID)

    def test_a_level_larger_than_the_one_over_it_fails(self):
        misses = self.gives(
            "fail", "heading-sizes", OUTLINE, FLUID + "h3 { font-size: 3.5rem }"
        )
        self.assertIn("smaller than h3", misses[0]["why"])

    def test_one_size_needs_a_heavier_upper_level(self):
        same = FLUID + "h2, h3 { font-size: 1.25rem } "
        self.gives("fail", "heading-sizes", OUTLINE, same)
        self.gives("pass", "heading-sizes", OUTLINE, same + "h3 { font-weight: 500 }")

    def test_a_heading_under_its_own_text_fails(self):
        body = f"<h2>Our rooms</h2>{PROSE}"
        self.gives("pass", "heading-sizes", body, "h2 { font-size: 1rem }")
        misses = self.gives("fail", "heading-sizes", body, "h2 { font-size: 0.9rem }")
        self.assertIn("text it heads", misses[0]["why"])

    def test_a_footers_headings_are_an_outline_of_their_own(self):
        body = f"{OUTLINE}<footer><h2>Visit us</h2></footer>"
        self.gives(
            "pass", "heading-sizes", body, FLUID + "footer h2 { font-size: 1rem }"
        )
        body = f"<h2>Rooms</h2>{PROSE}<footer><h3>Visit us</h3></footer>"
        self.gives("pass", "heading-sizes", body, "footer h3 { font-size: 3rem }")

    def test_a_heros_display_line_is_left_out(self):
        body = f'<div class="top"><h1>Rooms</h1></div><h2>Our rooms</h2>{PROSE}'
        css = "h1 { font-size: 1rem } h2 { font-size: 2rem }"
        self.gives("fail", "heading-sizes", body, css)
        self.gives("pass", "heading-sizes", body, css, parts={"hero": ".top"})

    def test_a_page_with_no_heading_is_no_match(self):
        self.gives("no match", "heading-sizes", PROSE)


class LargestAndSpan(Case):
    def test_only_a_single_word_or_a_numeral_goes_over_96_px(self):
        for text, answer in (
            ("Rooms by the sea", "fail"),
            ("Rooms <span>by</span>", "fail"),
            ("Rooms", "pass"),
            ("<span>Ro</span><span>oms</span>", "pass"),
            ("£4 000", "pass"),
        ):
            with self.subTest(text):
                css = "h1 { font-size: 97px }"
                self.gives(answer, "size-ceiling", f"<h1>{text}</h1>{PROSE}", css)
        self.gives(
            "pass",
            "size-ceiling",
            f"<h1>Rooms by the sea</h1>{PROSE}",
            "h1 { font-size: 96px }",
        )

    def test_the_span_is_ten_times_at_most_single_words_aside(self):
        small = "<p class=s>Prices per night</p>"
        css = ".s { font-size: 9px } h1 { font-size: 90px }"
        self.gives("pass", "size-span", f"<h1>Rooms by</h1>{small}", css)
        css = ".s { font-size: 9px } h1 { font-size: 91px }"
        self.gives("fail", "size-span", f"<h1>Rooms by</h1>{small}", css)
        self.gives("pass", "size-span", f"<h1>Rooms</h1>{small}", css)


class BodyGrowth(Case):
    def test_body_text_grows_by_a_quarter_at_most_and_never_shrinks(self):
        for wide, answer in (
            ("16", "pass"),
            ("20", "pass"),
            ("20.5", "fail"),
            ("15", "fail"),
        ):
            with self.subTest(wide):
                css = f"p {{ font-size: 16px }} @media (min-width: 40em) {{ p {{ font-size: {wide}px }} }}"
                self.gives(answer, "body-width-size", PROSE, css)

    def test_a_menus_items_are_no_body_text(self):
        menu = f"<nav><ul><li>{'Rooms and prices ' * 20}</li></ul></nav>"
        css = "@media (min-width: 40em) { nav { font-size: 40px } }"
        self.gives("pass", "body-width-size", menu + PROSE, css)
        self.gives("no match", "body-width-size", menu, css)

    def test_growth_is_judged_from_a_phone_to_a_wider_screen_alone(self):
        for devices in ((1300, 1340), (320, 600)):
            with self.subTest(devices):
                self.gives("no match", "body-width-size", PROSE, devices=devices)


class HeadingShrink(Case):
    def test_headings_that_come_down_in_order_pass(self):
        self.gives("pass", "heading-narrow", OUTLINE, FLUID)

    def test_a_heading_that_stays_as_large_fails(self):
        misses = self.gives(
            "fail", "heading-narrow", OUTLINE, FLUID + "h2 { font-size: 1.5rem }"
        )
        self.assertEqual([m["subject"] for m in misses], ["h2"])

    def test_the_largest_is_reduced_most(self):
        css = "h1 { font-size: 40px } h2 { font-size: 21px } @media (min-width: 40em) { h1 { font-size: 48px } h2 { font-size: 36px } }"
        (miss,) = self.gives("fail", "heading-narrow", OUTLINE, css)
        self.assertIn("further than h1", miss["why"])

    def test_a_heading_that_falls_under_a_smaller_one_fails(self):
        css = "h1 { font-size: 20px } h2 { font-size: 26px } @media (min-width: 40em) { h1 { font-size: 48px } h2 { font-size: 30px } }"
        (miss,) = self.gives("fail", "heading-narrow", OUTLINE, css)
        self.assertIn("under h2", miss["why"])

    def test_one_fixed_scale_is_a_tools_alone(self):
        for brief, answer in (
            ({}, "not judged"),
            ({"kind": "app"}, "no match"),
            ({"kind": "site"}, "fail"),
        ):
            with self.subTest(brief):
                self.gives(answer, "heading-narrow", OUTLINE, brief=brief)

    def test_a_heading_near_the_bodys_size_is_left_alone(self):
        css = "h2 { font-size: 20px }"
        self.gives("no match", "heading-narrow", f"<h2>Our rooms</h2>{PROSE}", css)


class Program(unittest.TestCase):
    def test_the_sites_sizes_are_pooled_over_the_pages_it_links(self):
        with tempfile.TemporaryDirectory() as folder:
            table = pathlib.Path(folder, "sizes.table")
            table.write_text("type sizes\nvault.size-count | site-sizes | <= 2\n")
            body = PROSE + '<h2>Rooms</h2><a href="two.html">Two</a>'
            pathlib.Path(folder, "one.html").write_text(paged(body))
            pathlib.Path(folder, "two.html").write_text(
                paged(PROSE + '<h2 id="odd">Odd</h2>', "#odd { font-size: 33px }")
            )
            for flags, code in (([], 1), (["--one-page"], 0)):
                with self.subTest(flags):
                    out = pathlib.Path(folder, f"out-{code}")
                    proc = child.run(
                        [
                            sys.executable,
                            os.path.join(SCRIPTS, "check-style.py"),
                            os.path.join(folder, "one.html"),
                            *("--out", str(out), "--table", str(table), *flags),
                        ],
                        timeout=CLI_TIMEOUT_S,
                    )
                    self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
                    (found,) = json.loads((out / "style.json").read_text())["findings"]
                    for miss in found["misses"]:
                        self.assertEqual(miss["subject"], "2 pages")
                        self.assertIn("33 px (h2#odd on", miss["why"])

    def test_a_bad_type_sizes_line_is_refused_by_its_number(self):
        for bad in (
            "vault.x | span | 10",
            "vault.x | girth | <= 1",
            "vault.x | heading-order | 2",
        ):
            with (
                self.subTest(bad),
                self.assertRaisesRegex(style.TableError, "^line 2: "),
            ):
                style.parse(f"type sizes\n{bad}")


if __name__ == "__main__":
    unittest.main()
