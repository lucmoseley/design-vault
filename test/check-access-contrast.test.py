# #841
import concurrent.futures
import json
import os
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

HERE = os.path.dirname(__file__)
SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-access.py"
)
sys.path.insert(0, HERE)
import child  # noqa: E402
import page_clock  # noqa: E402
import refused_styles  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures", "access")
PARTS = os.path.join(FIXTURES, "contrast-tier01-parts.json")
ABSENT = os.path.join(FIXTURES, "contrast-tier01-absent.json")


SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

contrasts = siblings.load(SCRIPTS, "access-contrast.py")
offview = siblings.load(SCRIPTS, "access-offview.py")
with open(contrasts.TABLE, encoding="utf8") as fh:
    TABLE_TEXT = fh.read()
TABLE = contrasts.parse_table(TABLE_TEXT)

RUN_S, ARGUMENT_RUN_S = 600, 120  # guess, #501
PARALLEL = 4  # guess, #841
SCRATCH = tempfile.TemporaryDirectory()
DONE = child.Fetched(lambda key: runners()[key]())


def run(name, *args, parts=PARTS, key=None, refused=False):
    page = os.path.join(FIXTURES, f"contrast-tier01-{name}.html")
    if refused:
        page = refused_styles.refusing(page, SCRATCH.name)
    out = os.path.join(SCRATCH.name, key or name)
    r = child.run(
        page_clock.clocked_command(
            SCRIPT,
            page,
            "--out",
            out,
            *(("--parts", parts) if parts else ()),
            *args,
        ),
        timeout=RUN_S,
    )
    found = None
    if os.path.exists(os.path.join(out, "access.json")):
        with open(os.path.join(out, "access.json"), encoding="utf8") as fh:
            found = json.load(fh)
    return r.returncode, r.stdout, r.stderr, found


def declared(key, **parts):
    path = os.path.join(SCRATCH.name, f"{key}.json")
    with open(path, "w", encoding="utf8") as fh:
        json.dump({"declared": {"carousel": None, **parts}}, fh)
    return path


UNNEEDED = {
    "unneeded": {
        "chart": "#chart-a, #chart-c, #chart-d, #chart-e",
        "unneeded-mark": ".grid, .slice",
    },
    "unneeded-line": {"chart": "#chart-b", "unneeded-mark": ".grid"},
    "unneeded-undeclared": {"chart": ".chart"},
    "unneeded-unmatched": {"chart": "#chart-e", "unneeded-mark": ".nothing"},
    "unneeded-group": {"chart": "#chart-e", "unneeded-mark": "#axis-e"},
    "unneeded-chartless": {"chart": None, "unneeded-mark": ".grid"},
    "unneeded-patterned": {"chart": "#chart-f", "unneeded-mark": ".band"},
    "unneeded-bad": {"chart": "#chart-a", "unneeded-mark": "path["},
}


def runners():
    return {
        **{
            key: (
                lambda key=key, parts=parts: run(
                    "unneeded", parts=declared(key, **parts), key=key
                )
            )
            for key, parts in UNNEEDED.items()
        },
        "unneeded-schemes": lambda: run(
            "unneeded-schemes",
            parts=declared(
                "unneeded-schemes", **{"chart": ".chart", "unneeded-mark": ".grid"}
            ),
        ),
        "fault": lambda: run("fault"),
        "clean": lambda: run("clean"),
        "refused": lambda: run("fault", key="refused", refused=True),
        "undeclared": lambda: run("clean", parts=None, key="undeclared"),
        "absent": lambda: run("clean", parts=ABSENT, key="absent"),
        "later": lambda: run(
            "later", parts=os.path.join(FIXTURES, "contrast-tier01-later-parts.json")
        ),
    }


def setUpModule():
    runs = runners()
    keys = child.wanted(tuple(runs))
    with concurrent.futures.ThreadPoolExecutor(PARALLEL) as pool:
        DONE.update(zip(keys, pool.map(lambda key: runs[key](), keys), strict=True))


def tearDownModule():
    SCRATCH.cleanup()


def solid(rgb, w=40, h=20):
    return np.full((h, w, 3), rgb, dtype=np.uint8)


class Table(unittest.TestCase):
    def test_every_figure_comes_from_its_line_316(self):
        self.assertEqual(TABLE.floors.body, 4.5)
        self.assertEqual(TABLE.icon, 3)
        self.assertEqual(TABLE.split, 0.179)
        self.assertEqual((TABLE.gap, TABLE.gap_large), (0.5, 0.4))
        self.assertEqual(TABLE.aim[:2], (7, 4.5))
        self.assertEqual(TABLE.hued, 0.05)
        self.assertEqual(TABLE.more, 4.5)
        self.assertEqual(TABLE.pale, 60)

    def test_a_missing_doubled_or_malformed_line_is_refused(self):
        lines = TABLE_TEXT.splitlines()
        icon = next(line for line in lines if "| icon |" in line)
        cases = {
            "no vault.contrast-ladder | icon line": "\n".join(
                line for line in lines if line != icon
            ),
            "a second vault.contrast-ladder | icon": TABLE_TEXT + icon + "\n",
            "wants 1 number(s)": TABLE_TEXT.replace(icon, icon + ", 4"),
            "wants numbers over 0": TABLE_TEXT.replace(
                icon, icon.replace("| 3", "| 0")
            ),
            "want one of": TABLE_TEXT + "vault.contrast | made-up | 3\n",
        }
        more = next(line for line in lines if "| more |" in line)
        cases |= {
            "no vault.contrast-ladder | more line": "\n".join(
                line for line in lines if line != more
            ),
            "| more wants 1 number(s) over 0, got '4.5, 7'": TABLE_TEXT.replace(
                more, more + ", 7"
            ),
            "| more wants numbers over 0": TABLE_TEXT.replace(
                more, more.replace("| 4.5", "| 0")
            ),
            "| more wants 1 number(s) over 0, got 'high'": TABLE_TEXT.replace(
                more, more.replace("| 4.5", "| high")
            ),
        }
        for why, text in cases.items():
            with self.subTest(why), self.assertRaises(contrasts.TableError) as caught:
                contrasts.parse_table(text)
            self.assertIn(why, str(caught.exception))

    def test_more_contrast_raises_every_role_and_dark_keeps_the_floors(self):
        more = contrasts.scheme_table("more contrast", TABLE)
        self.assertEqual((more.floors.body, more.floors.large), (7, 4.5))
        self.assertEqual(
            (more.edge, more.icon, more.state, more.photo, more.mark), (4.5,) * 5
        )
        self.assertEqual(contrasts.scheme_table("dark", TABLE), TABLE)


class Rungs(unittest.TestCase):
    def test_a_rung_is_the_highest_its_role_clears_capped_at_its_top(self):
        cases = {
            ("text", 4.49): None,
            ("text", 4.5): 4.5,
            ("text", 6.99): 4.5,
            ("text", 7): 7,
            ("text", 15): 7,
            ("large text", 2.99): None,
            ("large text", 3): 3,
            ("large text", 4.49): 3,
            ("large text", 4.5): 4.5,
            ("icon", 3): 3,
            ("icon", 4.5): 4.5,
            ("icon", 7): 4.5,
            ("chart mark", 6.99): 4.5,
        }
        for (role, ratio), want in cases.items():
            with self.subTest(role=role, ratio=ratio):
                self.assertEqual(contrasts.rung(ratio, role, TABLE), want)

    def test_a_rung_is_read_from_its_own_role_alone(self):
        table = TABLE._replace(more=6)
        self.assertEqual(contrasts.rung(6.5, "text", table), 4.5)
        self.assertEqual(contrasts.rung(5, "icon", table), 3)

    def test_a_drop_is_reported_and_a_rise_or_a_move_above_the_top_is_not(self):
        light = [
            contrasts.PartReading("p#drop", "text", 7.31),
            contrasts.PartReading("p#rise", "text", 5),
            contrasts.PartReading("p#top", "text", 15),
            contrasts.PartReading("button#icon", "icon", 18),
            contrasts.PartReading("p#light-only", "text", 8),
            contrasts.PartReading("button#share", "contrast on its photo", 5),
        ]
        dark = [
            contrasts.PartReading("p#drop", "text", 4.62),
            contrasts.PartReading("p#drop", "text", 9),
            contrasts.PartReading("p#rise", "text", 8),
            contrasts.PartReading("p#top", "text", 12),
            contrasts.PartReading("button#icon", "icon", 5),
            contrasts.PartReading("p#dark-only", "text", 4.6),
            contrasts.PartReading("button#share", "contrast on its photo", 3.2),
        ]
        fault, photo = contrasts.rung_drops(light, dark, TABLE)
        self.assertEqual(fault["subject"], "p#drop")
        self.assertEqual(
            fault["detail"],
            "in the dark scheme, its text is 4.62:1, down from 7.31:1 on the light page: off the 7:1 rung it holds "
            "there, onto 4.5:1 (vault.contrast-ladder)",
        )
        self.assertEqual(photo["subject"], "button#share")
        self.assertEqual(
            photo["detail"],
            "in the dark scheme, its contrast on its photo is 3.20:1, down from 5.00:1 on the light page: off the 4.5:1 "
            "rung it holds there, onto 3:1 (vault.contrast-ladder)",
        )

    def test_a_part_is_compared_within_its_role(self):
        light = [
            contrasts.PartReading("button#go", "text", 8),
            contrasts.PartReading("button#go", "control edge", 5),
        ]
        dark = [contrasts.PartReading("button#go", "control edge", 8)]
        self.assertEqual(contrasts.rung_drops(light, dark, TABLE), [])

    def test_a_bad_table_stops_the_run_with_exit_2(self):
        with tempfile.NamedTemporaryFile("w", suffix=".table", delete=False) as fh:
            fh.write(TABLE_TEXT.replace("| 0.179", "| x"))
        r = child.run(
            [
                sys.executable,
                SCRIPT,
                os.path.join(FIXTURES, "contrast-tier01-clean.html"),
                "--out",
                os.path.join(SCRATCH.name, "bad"),
                "--contrast-table",
                fh.name,
            ],
            timeout=ARGUMENT_RUN_S,
        )
        os.unlink(fh.name)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("vault.fill-text | split", r.stderr)


class Figures(unittest.TestCase):
    def test_a_glyph_is_read_against_the_ring_next_to_it(self):
        drawn = solid(255)
        drawn[5:15, 15:25] = 0xCC
        glyph = np.zeros((20, 40), dtype=bool)
        glyph[5:15, 15:25] = True
        got = contrasts.glyph_figure(drawn, glyph, [10, 0, 30, 20])
        self.assertAlmostEqual(got.ratio, 1.61, places=2)
        drawn[0:20, 10:30] = 0x22
        drawn[5:15, 15:25] = 0xCC
        self.assertGreater(
            contrasts.glyph_figure(drawn, glyph, [10, 0, 30, 20]).ratio, 3
        )
        self.assertIsNone(
            contrasts.glyph_figure(drawn, np.zeros_like(glyph), [10, 0, 30, 20])
        )

    def test_a_box_is_its_median_fill_against_the_ring_outside_it(self):
        drawn = solid(255, w=60, h=40)
        drawn[10:30, 20:40] = 0xEE
        painted = np.zeros((40, 60), dtype=bool)
        painted[10:30, 20:40] = True
        got = contrasts.box_figure(
            drawn, painted, np.zeros_like(painted), [20, 10, 40, 30]
        )
        self.assertLess(got.ratio, 1.2)
        drawn[10:30, 20:40] = 0x33
        got = contrasts.box_figure(
            drawn, painted, np.zeros_like(painted), [20, 10, 40, 30]
        )
        self.assertGreater(got.ratio, 10)

    def test_a_state_is_the_median_change_over_the_pixels_that_change(self):
        off, on = solid(255), solid(255)
        on[5:15, 5:15] = 0xEE
        self.assertAlmostEqual(
            contrasts.state_figure(on, off, [0, 0, 40, 20]), 1.16, places=2
        )
        self.assertIsNone(contrasts.state_figure(off, off, [0, 0, 40, 20]))


class RepeatedState(unittest.TestCase):  # #841
    def test_a_state_drawn_as_one_already_read_takes_one_shot(self):
        from playwright.sync_api import sync_playwright

        kept = [{"subject": "a#go", "rect": [10, 10, 90, 40], "box": "fill"}]
        kept[0]["why"] = None
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.set_content(
                    '<a data-contrast-glyph data-contrast-box="fill" style="position:absolute;left:10px;top:10px;'
                    'width:80px;height:30px;background:#ccc">go</a>'
                )
                cache = {}

                def shots(photo):
                    with mock.patch.object(
                        page, "screenshot", wraps=page.screenshot
                    ) as taken:
                        got = contrasts._shots(page, photo, cache=cache)
                    return got, taken.call_count  # #841

                first, count = shots(kept)
                self.assertEqual(count, 5)
                again, count = shots(kept)
                self.assertEqual(count, 1)
                self.assertIs(again.glyph, first.glyph)
                for why, change in (
                    ("subject", {"subject": "a#other"}),
                    ("rect", {"rect": [11, 10, 91, 40]}),
                    ("box kind", {"box": "border"}),
                ):
                    with self.subTest(why):
                        self.assertEqual(shots([{**kept[0], **change}])[1], 5)
                page.evaluate("() => (document.body.style.height = '2000px')")
                self.assertEqual(shots(kept)[1], 5)
                page.evaluate(
                    "() => (document.querySelector('a').style.background = '#999')"
                )
                self.assertEqual(shots(kept)[1], 5)
            finally:
                browser.close()

    def test_slides_drawn_alike_are_recoloured_again_only_where_a_box_changes_kind(
        self,
    ):
        from playwright.sync_api import Page

        with mock.patch.object(
            Page, "screenshot", autospec=True, side_effect=Page.screenshot
        ) as taken:
            photo, _ = photo_answer("contrast-tier01-alike.html", ".deck")
        (fault,) = photo.faults
        self.assertIn("on div.deck's slide 3 of 3", fault["detail"])
        self.assertEqual(taken.call_count, 12)  # #841


class FillText(unittest.TestCase):
    def entry(self, text, fill, *, size=16, weight=400, icon=False):
        return {
            "text": [*text, 1],
            "fill": fill,
            "icon": icon,
            "size": size,
            "weight": weight,
        }

    def test_a_fill_under_the_split_takes_light_text_and_one_over_it_dark(self):
        self.assertIn(
            "a fill at 0.179 or over takes dark text",
            contrasts.fill_fault(self.entry([255] * 3, [0x8A] * 3), TABLE),
        )
        self.assertIsNone(
            contrasts.fill_fault(self.entry([0x11] * 3, [0x8A] * 3), TABLE)
        )
        self.assertIn(
            "a fill under 0.179 takes light text",
            contrasts.fill_fault(self.entry([0] * 3, [0x44] * 3), TABLE),
        )
        self.assertIsNone(
            contrasts.fill_fault(self.entry([255] * 3, [0x44] * 3), TABLE)
        )

    def test_text_in_its_fills_hue_sits_the_gap_apart_in_lightness(self):
        blue, pale = [0x1A, 0x5F, 0xB4], [0x6A, 0x9F, 0xE4]
        self.assertIn("0.5 needed", contrasts.fill_fault(self.entry(pale, blue), TABLE))
        self.assertIsNone(
            contrasts.fill_fault(self.entry([0xE8, 0xF0, 0xFF], blue), TABLE)
        )
        self.assertIn(
            "0.4 needed", contrasts.fill_fault(self.entry(pale, blue, size=24), TABLE)
        )

    def test_each_element_is_faulted_once_at_the_first_held_phase_it_fails_even_where_two_share_a_label(
        self,
    ):  # #772
        dark = [
            {
                **self.entry([0] * 3, [0x44] * 3),
                "order": k,
                "subject": "p",
                "rect": [0, 0, 40, 20],
            }
            for k in (1, 2)
        ]
        light = [{**e, "fill": [0xEE] * 3} for e in dark]
        faults = contrasts.fill_faults(
            [
                (0, light, solid(0xEE)),
                (0.35, dark, solid(0x44)),
                (0.5, dark, solid(0x44)),
            ],
            TABLE,
        )
        self.assertEqual([f["subject"] for f in faults], ["p", "p"])
        for f in faults:
            self.assertTrue(
                f["detail"].endswith(
                    "with the page's endless animations held 35% of the way through each loop"
                ),
                f["detail"],
            )


def measured(fixture, parts, absent=(), fresh=None):
    from playwright.sync_api import sync_playwright

    url = pathlib.Path(FIXTURES, fixture).resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:

            def load():
                page = browser.new_page()
                page.goto(url)
                return page

            return contrasts.measure(
                load(),
                TABLE,
                parts=parts,
                absent=absent,
                texts=None,
                fresh=fresh or load,
            )
        finally:
            browser.close()


def photo_answer(fixture, carousel, fresh=None):
    out, readings = measured(fixture, {"carousel": carousel}, {"chart"}, fresh)
    return out["vault.controls-on-photo"], readings


class Signature(unittest.TestCase):  # #756
    def test_an_endless_animation_is_read_held_and_left_as_it_was_and_a_colour_change_still_shows(
        self,
    ):
        from playwright.sync_api import sync_playwright

        url = pathlib.Path(FIXTURES, "held.html").resolve().as_uri()
        seek = "(t) => { const [a] = document.getAnimations(); if (t !== null) a.currentTime = t; return [a.currentTime, a.playState]; }"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(url)
                page.evaluate(seek, 0)
                first = contrasts.signature(page)
                page.evaluate(seek, 1000)
                self.assertEqual(contrasts.signature(page), first)
                t, state = page.evaluate(seek, None)
                self.assertGreaterEqual(t, 1000)
                self.assertEqual(state, "running")
                page.evaluate("() => document.getAnimations()[0].pause()")
                page.evaluate(seek, 500)
                self.assertEqual(contrasts.signature(page), first)
                self.assertEqual(page.evaluate(seek, None), [500, "paused"])
                page.evaluate(
                    "() => { document.getElementById('dusk').style.color = '#fff'; }"
                )
                self.assertNotEqual(contrasts.signature(page), first)
                page.evaluate(
                    "() => document.getElementById('dusk').animate([{ color: '#000' }, { color: 'rgb(1, 2, 3)' }], { duration: 10000, fill: 'forwards' })"
                )
                finishing = contrasts.signature(page)
                page.evaluate(
                    "() => { const p = document.getElementById('dusk'); p.getAnimations()[0].cancel(); p.style.color = 'rgb(1, 2, 3)'; }"
                )
                self.assertEqual(finishing, contrasts.signature(page))
            finally:
                browser.close()


class RefusedStyles(unittest.TestCase):  # #939
    def test_a_page_that_refuses_added_styles_gets_the_same_answers(self):
        code, out, err, found = DONE["refused"]
        self.assertEqual(code, 1, out + err)
        self.assertEqual(found["answers"], DONE["fault"][3]["answers"])

    def test_a_mark_the_page_s_script_coloured_gets_its_colour_back(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.set_content(
                    refused_styles.POLICY
                    + '<svg><rect id="scripted"/><rect id="refused" style="fill: red"/></svg>'
                )
                page.evaluate(
                    "() => { document.getElementById('scripted').style.fill = 'rgb(1, 2, 3)';"
                    " window.__contrastMarks = [...document.querySelectorAll('rect')].map((el) => ({ el, fill: true, unneeded: true })); }"
                )
                drawn = (
                    "() => [...document.querySelectorAll('rect')].map((el) =>"
                    " [getComputedStyle(el).fill, getComputedStyle(el).visibility, el.getAttribute('style')])"
                )
                before = page.evaluate(drawn)
                self.assertEqual(
                    [fill for fill, _, _ in before], ["rgb(1, 2, 3)", "rgb(0, 0, 0)"]
                )
                marks = contrasts.prelude.labelled_js(contrasts.MARKS_JS)
                for mode in ("id", "needed", "hide"):
                    page.evaluate(marks, mode)
                    self.assertNotEqual(page.evaluate(drawn), before)
                    page.evaluate(marks, None)
                    self.assertEqual(page.evaluate(drawn), before)
            finally:
                browser.close()


class SlidePassErrors(unittest.TestCase):  # #528
    def photo_answer(self, fresh):
        return photo_answer("contrast-tier01-later.html", "#deck", fresh)[0]

    def test_a_load_that_throws_is_a_reason_naming_the_error(self):
        from playwright.sync_api import Error as PlaywrightError

        def fresh():
            raise PlaywrightError("Timeout 30000ms exceeded.\n=== logs ===")

        photo = self.photo_answer(fresh)
        self.assertEqual(photo.faults, [])
        (why,) = photo.unmeasured
        self.assertIn("slides could not be stepped through", why)
        self.assertTrue(why.endswith("(Error: Timeout 30000ms exceeded.)"), why)

    def test_a_page_that_throws_mid_pass_is_closed_and_a_reason(self):
        from playwright.sync_api import Error as PlaywrightError

        class Page:
            closed = False

            def evaluate(self, *_):
                raise PlaywrightError("Execution context was destroyed")

            def close(self):
                self.closed = True

        page = Page()
        photo = self.photo_answer(lambda: page)
        self.assertEqual(photo.faults, [])
        (why,) = photo.unmeasured
        self.assertIn("Execution context was destroyed", why)
        self.assertTrue(page.closed)


class SlidePassLimits(unittest.TestCase):  # #512
    @classmethod
    def setUpClass(cls):
        cls.photo, cls.readings = photo_answer("contrast-tier01-decks.html", ".deck")

    def test_no_deck_is_faulted_and_each_names_one_reason(self):
        self.assertEqual(self.photo.faults, [])
        self.assertEqual(len(self.photo.unmeasured), 5, self.photo.unmeasured)

    def test_a_control_that_holds_on_every_slide_passes_once(self):  # #427
        (reading,) = [
            r
            for r in self.readings
            if r[:2] == ("button#held-save", "contrast on its photo")
        ]
        self.assertAlmostEqual(reading.ratio, 7.46, places=2)

    def test_a_reason_seen_on_every_slide_is_named_once_where_first_seen(
        self,
    ):  # #427
        self.assertEqual(
            self.photo.unmeasured.count(
                "button#held-play lies over a video, which a script draws"
            ),
            1,
            self.photo.unmeasured,
        )

    def test_dots_past_max_slides_are_named_unread(self):
        self.assertIn(
            "div#deck-dots holds 13 page dots, so its slides past 12 were not read",
            self.photo.unmeasured,
        )

    def test_a_next_button_still_showing_new_slides_is_named_unread(self):
        self.assertIn(
            "div#deck-endless still showed a new slide after 12 presses of its next button, so its later "
            "slides were not read",
            self.photo.unmeasured,
        )

    def test_a_deck_with_no_dots_or_next_is_named_read_at_load_alone(self):
        self.assertIn(
            "div#deck-bare shows no page dots or next button the check can press, so only the slide it shows "
            "at load was read",
            self.photo.unmeasured,
        )

    def test_a_deck_that_never_holds_still_is_named_unread(self):
        self.assertIn(
            "div#deck-restless never held still on div#deck-restless's slide 2, reached by its next "
            "button, so that slide was not read",
            self.photo.unmeasured,
        )


PLANT = re.compile(
    r'id="([^"]+)" data-record="([^"]+)"|data-record="([^"]+)"[^>]*id="([^"]+)"'
)


class EndToEnd(unittest.TestCase):
    def test_every_plant_is_named_under_its_record(self):
        code, out, err, found = DONE["fault"]
        self.assertEqual(code, 1, out + err)
        with open(
            os.path.join(FIXTURES, "contrast-tier01-fault.html"), encoding="utf8"
        ) as fh:
            plants = [(m[0] or m[3], m[1] or m[2]) for m in PLANT.findall(fh.read())]
        self.assertEqual(len(plants), 16)
        for plant, record in plants:
            with self.subTest(plant):
                subjects = [f["subject"] for f in found["answers"][record]["faults"]]
                self.assertTrue(
                    any(s.endswith(f"#{plant}") for s in subjects), (record, subjects)
                )
        self.assertIn(
            "vault.controls-on-photo, controls on a photo and the current page dot: FAIL",
            out,
        )
        self.assertIn(
            "div#dots-plant holds 3 page dots that differ by opacity alone", out
        )
        self.assertIn("mark it by fill, size or shape", out)

    def test_a_control_that_fails_on_a_later_slide_alone_is_named_on_that_slide(
        self,
    ):  # #427
        photo = DONE["fault"][3]["answers"]["vault.controls-on-photo"]
        faults = {f["subject"]: f["detail"] for f in photo["faults"]}
        self.assertEqual(photo["unmeasured"], [])
        self.assertIn(
            "at best on div#deck-dots's slide 2 of 2 (", faults["button#slide-plant"]
        )
        self.assertIn(
            "at best on div#deck-next's slide 2, reached by its next button (",
            faults["button#next-plant"],
        )
        self.assertIn(
            "at best on div#deck-swap's slide 2, reached by its next button (",
            faults["button#swap-plant"],
        )

    def test_a_control_on_a_photo_only_from_slide_2_is_read_past_a_submitting_next(
        self,
    ):  # #528
        photo = DONE["later"][3]["answers"]["vault.controls-on-photo"]
        (fault,) = photo["faults"]
        self.assertEqual(photo["unmeasured"], [])
        self.assertTrue(fault["subject"].endswith("#later-plant"), fault)
        self.assertIn(
            "at best on div#deck's slide 2, reached by its next button (",
            fault["detail"],
        )

    def test_a_thin_face_short_of_the_ladders_aim_is_a_note_not_a_fault(self):
        ladder = DONE["fault"][3]["answers"]["vault.contrast-ladder"]
        self.assertFalse(any("thin-note" in f["subject"] for f in ladder["faults"]))
        self.assertTrue(
            any(
                "p#thin-note" in n["note"] and "7:1 aimed at" in n["note"]
                for n in ladder["notes"]
            )
        )

    def test_a_schemes_own_faults_are_the_theme_questions_alone(self):
        answers = DONE["fault"][3]["answers"]
        theme = {
            f["subject"]: f["detail"] for f in answers["vault.theme-contrast"]["faults"]
        }
        self.assertIn("in the dark scheme, ", theme["p#theme-plant"])
        self.assertIn("in the more contrast scheme, ", theme["p#more-plant"])
        self.assertIn("7:1 needed", theme["p#more-plant"])
        self.assertNotIn("p#contrast-plant", theme)
        light = {f["subject"] for f in answers["vault.contrast"]["faults"]}
        self.assertFalse({"p#theme-plant", "p#more-plant"} & light)

    def test_a_part_a_rung_lower_in_dark_is_a_theme_fault_and_no_contrast_fault(self):
        answers = DONE["fault"][3]["answers"]
        theme = {
            f["subject"]: f["detail"] for f in answers["vault.theme-contrast"]["faults"]
        }
        detail = theme["p#rung-plant"]
        self.assertRegex(
            detail,
            r"^in the dark scheme, its text is 5\.5\d:1, down from 18\.8\d:1 on the light page: off the 7:1 rung it "
            r"holds there, onto 4\.5:1 \(vault\.contrast-ladder\)",
        )
        self.assertNotIn(
            "p#rung-plant", {f["subject"] for f in answers["vault.contrast"]["faults"]}
        )
        self.assertNotIn("(vault.contrast)", detail)
        self.assertNotIn("down from", theme["p#theme-plant"])

    def test_more_contrast_holds_an_icon_to_its_raised_rung(self):
        answers = DONE["fault"][3]["answers"]
        (detail,) = [
            f["detail"]
            for f in answers["vault.theme-contrast"]["faults"]
            if f["subject"].endswith("#more-icon-plant")
        ]
        self.assertIn("in the more contrast scheme, ", detail)
        self.assertIn("4.5:1 needed", detail)
        for qid in ("vault.contrast-ladder", "vault.contrast"):
            with self.subTest(qid):
                self.assertFalse(
                    any(
                        f["subject"].endswith("#more-icon-plant")
                        for f in answers[qid]["faults"]
                    )
                )

    def test_the_clean_page_meets_every_record(self):
        code, out, err, found = DONE["clean"]
        self.assertEqual(code, 0, out + err)
        for qid in (
            *contrasts.QUESTIONS,
            "vault.contrast",
            "vault.control-edges",
            "vault.theme-contrast",
        ):
            with self.subTest(qid):
                answer = found["answers"][qid]
                self.assertEqual((answer["answer"], answer["unmeasured"]), ("pass", []))


class Undeclared(unittest.TestCase):  # #429, #453
    def test_a_chart_and_page_dots_no_declaration_names_cannot_be_measured_and_say_so(
        self,
    ):
        code, out, err, found = DONE["undeclared"]
        self.assertEqual(code, 6, out + err)
        answers = found["answers"]
        for qid, part, subjects in (
            (
                "vault.chart-contrast",
                "no chart was declared",
                ["figure#chart > svg", "canvas#spark", "svg#bars", "svg#nest"],
            ),
            (
                "vault.controls-on-photo",
                "no carousel was declared",
                ["ul.dots", "ul.pips"],
            ),
            (
                "vault.carousel-focus",
                "no carousel was declared",
                ["ul.dots", "ul.pips"],
            ),  # #453
        ):
            with self.subTest(qid):
                reasons = [u["reason"] for u in answers[qid]["unmeasured"]]
                self.assertEqual(answers[qid]["answer"], "cannot measure")
                self.assertEqual(len(reasons), len(subjects), reasons)
                for subject, reason in zip(subjects, reasons, strict=True):
                    self.assertIn(subject, reason)
                    self.assertIn(part, reason)
        for qid, answer in answers.items():
            if qid not in (
                "vault.chart-contrast",
                "vault.controls-on-photo",
                "vault.carousel-focus",
            ):
                with self.subTest(qid):
                    self.assertEqual(answer["answer"], "pass")

    def test_a_chart_and_carousel_declared_absent_are_not_looked_for(self):
        code, out, err, found = DONE["absent"]
        self.assertEqual(code, 0, out + err)
        for qid in (
            "vault.chart-contrast",
            "vault.controls-on-photo",
            "vault.carousel-focus",
        ):
            with self.subTest(qid):
                answer = found["answers"][qid]
                self.assertEqual((answer["answer"], answer["unmeasured"]), ("pass", []))


class Labelled(unittest.TestCase):  # #906
    def test_marks_under_labels_in_their_own_colour_are_each_read_and_none_faults(self):
        out, readings = measured(
            "contrast-tier01-labelled.html", {"chart": ".chart", "carousel": None}
        )
        self.assertEqual(out["vault.chart-contrast"].faults, [])
        self.assertEqual(
            sorted(r.subject for r in readings if r.role == "chart mark"),
            [
                "div#bar-i",
                "div#bar-i2",
                "polyline#line-h",
                "polyline#line-h2",
                "rect#bar-g",
                "rect#ring-g",
            ],
        )


class Scheme(unittest.TestCase):  # #678
    def test_a_logotype_exempt_only_in_another_scheme_is_listed_and_one_in_both_is_not(
        self,
    ):
        qids = ("vault.contrast", "vault.control-edges", *contrasts.QUESTIONS)
        light, dark = (
            {qid: contrasts.answering.unjudged() for qid in qids} for _ in range(2)
        )
        logo, both = (
            {"subject": subject, "detail": "is exempt as a logotype"}
            for subject in ("p#logo", "p#logo-both")
        )
        light["vault.contrast"].exempt.append(both)
        dark["vault.contrast"].exempt.extend((logo, both))
        found = contrasts.scheme("dark", dark, dark, light)
        self.assertEqual(
            found.exempt,
            [
                {
                    "subject": "p#logo",
                    "detail": "in the dark scheme, is exempt as a logotype (vault.contrast)",
                }
            ],
        )
        self.assertEqual((found.faults, found.unmeasured), ([], []))


class ChartMarks(unittest.TestCase):  # #505
    @classmethod
    def setUpClass(cls):
        out, readings = measured(
            "contrast-tier01-covered-marks.html",
            {"chart": "figure", "unneeded-mark": ".band"},
            {"carousel"},
        )
        found = out["vault.chart-contrast"]
        cls.faults, cls.exempt = (
            {f["subject"]: f["detail"] for f in kept}
            for kept in (found.faults, found.exempt)
        )
        cls.ratios = {r.subject: r.ratio for r in readings if r.role == "chart mark"}

    def test_a_filled_mark_takes_the_mark_figure_against_the_ground(self):
        self.assertIn("against the chart's ground (#ffffff)", self.faults["rect#pale"])
        self.assertIn("3:1 needed", self.faults["rect#pale"])
        self.assertAlmostEqual(self.ratios["rect#dark"], 12.63, places=2)

    def test_a_pixel_with_the_id_of_a_paint_its_mark_lacks_is_no_mark(self):  # #906
        self.assertIn("against div#right", self.faults["div#left"])
        self.assertIn("against div#left", self.faults["div#right"])

    def test_a_faint_needed_mark_under_an_unneeded_one_still_faults(self):
        self.assertIn("against the chart's ground", self.faults["polyline#line-under"])
        self.assertIn("rect#weekend", self.exempt)
        self.assertNotIn("rect#weekend", self.faults)

    def test_two_needed_marks_meeting_under_an_unneeded_one_are_read_against_each_other(
        self,
    ):
        self.assertIn("against rect#part-b", self.faults["rect#part-a"])
        self.assertIn("against rect#part-a", self.faults["rect#part-b"])

    def test_a_shape_whose_fill_encloses_nothing_is_read_by_its_stroke(self):
        for subject in (
            "line#line-faint",
            "path#path-faint",
            "polyline#slope-faint",
            "polyline#flat-faint",
        ):
            self.assertIn("1.36:1 (#dddddd)", self.faults[subject])

    def test_a_bar_is_not_read_against_a_line_it_touches(self):
        self.assertIn("rect#bar", self.ratios)

    def test_a_small_or_styled_shape_with_a_fill_is_read_by_it(self):
        for subject in ("path#dots", "path#styled"):
            self.assertAlmostEqual(self.ratios[subject], 12.63, places=2)

    def test_a_bar_over_all_of_a_tracks_fill_is_read_against_its_border(self):
        for bar, track in (("bar-full", "track"), ("bar-clear", "track-clear")):
            self.assertIn(
                f"against the border of rect#{track} ", self.faults[f"rect#{bar}"]
            )

    def test_a_filled_mark_is_read_against_its_own_border(self):
        self.assertIn("against its own border (#000000)", self.faults["rect#edged"])

    def test_a_mark_with_a_border_of_its_own_colour_is_read_as_one(self):
        self.assertIn("against the chart's ground", self.faults["rect#hairline"])

    def test_a_plot_under_gradient_marks_alone_is_ground(self):
        self.assertNotIn("rect#plot", self.faults)

    def test_a_bordered_mark_whose_fill_is_covered_is_not_read_by_its_border(self):
        self.assertIn("circle#dot-over", self.ratios)
        self.assertNotIn("circle#dot-under", self.faults)

    def test_a_line_with_a_see_through_fill_is_read_by_its_stroke(self):
        for subject in ("polyline#line-clear", "polyline#line-zero"):
            self.assertAlmostEqual(self.ratios[subject], 12.63, places=2)


class ScrolledCharts(unittest.TestCase):  # #1061
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        url = pathlib.Path(FIXTURES, "contrast-tier01-scrolled.html").resolve().as_uri()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(url)
                out, readings = contrasts.measure(
                    page,
                    TABLE,
                    parts={"chart": "figure"},
                    absent={"carousel"},
                    texts=None,
                    fresh=None,
                )
                cls.scrolled = page.evaluate(
                    "() => [...document.querySelectorAll('.box')].map((e) => e.scrollLeft)"
                )
            finally:
                browser.close()
        found = out["vault.chart-contrast"]
        cls.faults = sorted(f["subject"] for f in found.faults)
        cls.read = sorted(r.subject for r in readings if r.role == "chart mark")
        cls.unmeasured = found.unmeasured

    def test_marks_off_to_the_side_of_a_scrolling_box_are_scrolled_in_and_read(self):
        self.assertEqual(self.unmeasured, [])
        self.assertEqual(
            self.faults, ["rect#behind", "rect#last", "rect#near", "rect#pale"]
        )
        self.assertEqual(
            self.read, ["rect#dark", "rect#first", "rect#middle", "rect#still"]
        )

    def test_each_box_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0, 0, 0, 0])


def controls_measured(name, **patched):
    from playwright.sync_api import sync_playwright

    url = pathlib.Path(FIXTURES, f"contrast-tier01-{name}.html").resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(url)
            with mock.patch.multiple(
                contrasts, **{"shoot": contrasts.shoot, **patched}
            ):
                out, readings = contrasts.measure(
                    page,
                    TABLE,
                    parts={},
                    absent={"chart", "carousel"},
                    texts=None,
                    fresh=None,
                )
            scrolled = page.evaluate(
                "() => [...document.querySelectorAll('.box')].map((e) => e.scrollLeft || e.scrollTop)"
            )
        finally:
            browser.close()
    read = sorted((r.role, r.subject.split(" > ")[-1]) for r in readings)
    return out, read, scrolled


def named(found):
    return sorted(line.split(" > ")[-1] for line in found)


class Faulted(unittest.TestCase):
    def faulted(self, question):
        found = self.out[question]
        self.assertEqual(found.unmeasured, [])
        return sorted(f["subject"].split(" > ")[-1] for f in found.faults)


class ScrolledControls(Faulted):  # #1063
    @classmethod
    def setUpClass(cls):
        cls.out, cls.read, cls.scrolled = controls_measured("scrolled-controls")

    def test_icons_state_marks_and_photo_controls_are_scrolled_in_and_read(self):
        self.assertEqual(
            self.faulted("vault.contrast-ladder"),
            [
                "button#carded-icon",
                "button#last-icon",
                "button#pale-icon",
                "button#reversed-icon",
                "button#right-to-left-icon",
                "input#labelled-tick",
                "input#pale-tick",
            ],
        )
        self.assertEqual(
            self.faulted("vault.controls-on-photo"),
            ["button#hero-chip", "button#pale-word"],
        )
        self.assertEqual(
            self.read,
            [
                ("contrast on its photo", "button#dark-word"),
                ("icon", "button#dark-icon"),
                ("icon", "button#first-icon"),
                ("icon", "button#start-icon"),
                ("state mark", "input#dark-tick"),
            ],
        )

    def test_fill_text_and_forced_colour_edges_off_to_the_side_are_judged(self):
        self.assertEqual(self.faulted("vault.fill-text"), ["span#faint-words"])
        self.assertEqual(
            self.faulted("vault.forced-colours-edge"), ["button#shadow-edge"]
        )

    def test_each_box_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0] * 15)


class ScrolledDownControls(Faulted):  # #1084
    @classmethod
    def setUpClass(cls):
        cls.out, cls.read, cls.scrolled = controls_measured("scrolled-down")

    def test_each_reader_scrolls_a_control_below_the_fold_in_and_reads_it(self):
        self.assertEqual(
            self.faulted("vault.contrast-ladder"),
            [
                "button#corner-icon",
                "button#pale-icon",
                "button#reversed-icon",
                "input#pale-tick",
            ],
        )
        self.assertEqual(self.faulted("vault.controls-on-photo"), ["button#pale-word"])
        self.assertEqual(self.faulted("vault.fill-text"), ["span#faint-words"])
        self.assertEqual(
            self.faulted("vault.forced-colours-edge"), ["button#shadow-edge"]
        )
        self.assertEqual(
            self.read,
            [
                ("contrast on its photo", "button#dark-word"),
                ("icon", "button#dark-icon"),
                ("icon", "button#start-icon"),
                ("icon", "button#straddling-icon"),
                ("state mark", "input#dark-tick"),
            ],
        )

    def test_each_box_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0] * 11)


class ScrolledBodyControls(Faulted):  # #1100
    @classmethod
    def setUpClass(cls):
        cls.out, _, cls.scrolled = controls_measured("scrolled-body")

    def test_a_control_and_fill_text_below_the_fold_of_a_scrolling_body_are_read(self):
        self.assertEqual(self.faulted("vault.contrast-ladder"), ["button#pale-icon"])
        self.assertEqual(self.faulted("vault.fill-text"), ["span#faint-words"])

    def test_the_body_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0])


class ScrolledDownChart(unittest.TestCase):  # #1084
    def test_marks_below_the_fold_are_scrolled_in_and_read(self):
        out, readings = measured(
            "contrast-tier01-scrolled-down-chart.html",
            {"chart": "figure"},
            {"carousel"},
        )
        found = out["vault.chart-contrast"]
        self.assertEqual(found.unmeasured, [])
        self.assertEqual(
            sorted(f["subject"].split(" > ")[-1] for f in found.faults),
            ["rect#pale-low", "rect#pale-sunk"],
        )
        self.assertEqual(
            [r.subject.split(" > ")[-1] for r in readings], ["rect#dark-top"]
        )


class UnreadControls(unittest.TestCase):  # #1063
    def test_a_control_no_view_shows_is_reported(self):
        out, read, _ = controls_measured("unreached")
        self.assertEqual(read, [])
        unreached = offview.UNREACHED
        self.assertEqual(
            named(out["vault.contrast-ladder"].unmeasured),
            [f"button#stuck-icon {unreached}", f"input#stuck-tick {unreached}"],
        )
        self.assertEqual(
            named(out["vault.fill-text"].unmeasured),
            [f"span#stuck-words {unreached}", f"svg {unreached}"],
        )

    def test_a_view_that_resizes_the_page_keeps_the_readings_of_the_others(self):
        shoot = contrasts.shoot
        taken = []

        def grown(page, *args):
            taken.append(args)
            page.evaluate(
                "n => { if ([...document.querySelectorAll('.box')].some((e) => e.scrollLeft)) {"
                " const d = document.createElement('div'); d.style.height = `${n * 1000}px`; document.body.append(d); } }",
                len(taken),
            )
            return shoot(page, *args)

        out, read, _ = controls_measured("scrolled-controls", shoot=grown)
        self.assertIn(("icon", "button#first-icon"), read)
        self.assertIn(
            f"button#pale-icon {contrasts.RESIZED}",
            named(out["vault.contrast-ladder"].unmeasured),
        )


class BoxfulChartMarks(unittest.TestCase):  # #1106
    def test_a_mark_that_turns_faint_past_its_boxs_first_width_is_faulted_once(self):
        out, readings = measured(
            "contrast-tier01-boxfuls-chart.html", {"chart": "figure"}, {"carousel"}
        )
        found = out["vault.chart-contrast"]
        self.assertEqual(
            [w.split(" > ")[-1] for w in found.unmeasured],
            [f"rect#held {offview.PARTLY_REACHED}"],
        )
        self.assertEqual(
            sorted(f["subject"].split(" > ")[-1] for f in found.faults),
            ["line#flat", "rect#far", "rect#low"],
        )
        self.assertEqual(
            sorted(r.subject.split(" > ")[-1] for r in readings),
            ["rect#clean", "rect#held"],
        )


class SnappedChartMarks(unittest.TestCase):  # #1129
    def test_a_mark_read_only_in_part_is_not_reported_as_unread(self):
        out, _ = measured(
            "contrast-tier01-snapped-chart.html", {"chart": "figure"}, {"carousel"}
        )
        self.assertEqual(
            [w.split(" > ")[-1] for w in out["vault.chart-contrast"].unmeasured],
            [
                f"rect#mid {offview.PARTLY_REACHED}",
                f"rect#pale {offview.PARTLY_REACHED}",
            ],
        )


class MovingCharts(unittest.TestCase):  # #848
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        url = pathlib.Path(FIXTURES, "contrast-tier01-redrawn.html").resolve().as_uri()
        frames = "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
        shoot = contrasts.shoot

        def shrunk_first(page, *args):
            size = page.viewport_size
            for to in ({"width": 1, "height": 1}, size):
                page.set_viewport_size(to)
                page.evaluate(frames)
            return shoot(page, *args)

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(url)
                with mock.patch.object(contrasts, "shoot", shrunk_first):
                    out, readings = contrasts.measure(
                        page,
                        TABLE,
                        parts={"chart": "figure"},
                        absent={"carousel"},
                        texts=None,
                        fresh=None,
                    )
                cls.styled = page.evaluate(
                    "() => [...document.querySelectorAll('figure, svg')].filter((e) => e.getAttribute('style')).length"
                )
            finally:
                browser.close()
        found = out["vault.chart-contrast"]
        cls.faults = {f["subject"]: f["detail"] for f in found.faults}
        cls.ratios = {r.subject: r.ratio for r in readings}
        cls.unmeasured = sorted(found.unmeasured)

    def test_a_chart_that_redraws_on_a_new_width_is_read_and_gets_its_style_back(self):
        self.assertIn("against the chart's ground (#ffffff)", self.faults["rect#pale"])
        self.assertEqual(self.styled, 0)

    def test_marks_replaced_or_never_shown_cannot_be_measured_and_do_not_pass(self):
        self.assertEqual(
            self.unmeasured,
            [
                "figure#gone shows none of its marks in its shots, so they were not read",
                "figure#swapped had marks replaced by the page between its shots, so they were not read",
            ],
        )

    def test_a_line_whose_box_holds_the_others_is_no_ground(self):
        self.assertNotIn("line#level", self.faults)
        self.assertAlmostEqual(self.ratios["line#level"], 4.48, places=2)
        self.assertAlmostEqual(self.ratios["polyline#curve"], 21, places=2)

    def test_a_closed_frame_path_round_the_others_is_their_ground(self):
        self.assertNotIn("path#frame", self.faults)
        self.assertAlmostEqual(self.ratios["line#series"], 21, places=2)

    def test_a_line_ending_on_a_border_outside_its_chart_is_read_against_the_ground(
        self,
    ):
        self.assertNotIn("line#foot", self.faults)
        self.assertAlmostEqual(self.ratios["line#foot"], 4.48, places=2)


class Painted(unittest.TestCase):  # #1108
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        url = pathlib.Path(FIXTURES, "contrast-tier01-painted.html").resolve().as_uri()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(url)
                cls.before = page.content()
                parts = {"chart": ".chart", "unneeded-mark": ".band, use.spare"}
                contrasts.mark_parts(page, parts, {"carousel"})
                page.evaluate(contrasts.STRIP_JS)
                cls.listed = page.content()
                out, readings = contrasts.measure(
                    page,
                    TABLE,
                    parts=parts,
                    absent={"carousel"},
                    texts=None,
                    fresh=None,
                )
                cls.after = page.content().replace(' style=""', "")
            finally:
                browser.close()
        found = out["vault.chart-contrast"]
        cls.faults = [f["subject"] for f in found.faults]
        cls.exempt = [f["subject"] for f in found.exempt]
        cls.unmeasured = found.unmeasured
        cls.ratios = {r.subject: r.ratio for r in readings if r.role == "chart mark"}

    def named(self, part):
        return [u for u in self.unmeasured if part in u]

    def test_a_needed_line_is_read_against_the_unneeded_band_under_it(self):
        self.assertIn("line#line-lost", self.faults)
        self.assertNotIn("line#line-clear", self.faults)
        self.assertAlmostEqual(self.ratios["line#line-clear"], 9.91, places=2)

    def test_a_band_over_a_line_or_a_thin_gridline_under_it_is_not_its_ground(self):
        for line in ("line#line-covered", "line#line-crossing"):
            self.assertIn(line, self.ratios)
            self.assertNotIn(line, self.faults)

    def test_a_line_ending_at_its_own_colour_s_glyph_or_chip_is_no_fault(self):
        for line in ("line#line-to-glyph", "line#line-to-chip"):
            self.assertIn(line, self.ratios)
            self.assertNotIn(line, self.faults)

    def test_faint_use_points_fault_as_the_shapes_they_draw(self):
        self.assertEqual(self.faults.count("use#nested-faint"), 2)
        self.assertIn("use#point-faint", self.faults)

    def test_faint_html_bars_holding_values_cannot_be_measured_until_declared(self):
        for bar in ("div#bar-text ", "div#bar-child "):
            self.assertEqual(len(self.named(bar)), 1)
        self.assertEqual(self.named("div#bar-declared"), [])
        self.assertIn("div#bar-declared", self.exempt)

    def test_a_chart_with_nothing_read_cannot_be_measured(self):
        self.assertEqual(
            self.named("figure#nothing"),
            [f"figure#nothing {contrasts.NOTHING_READ}"],
        )

    def test_a_use_the_reader_cannot_resolve_or_redraw_cannot_be_measured(self):
        for use in ("use#from-symbol", "use#from-file"):
            self.assertEqual(len(self.named(use)), 1)
        self.assertEqual(
            self.named("figure#redrawn"), [f"figure#redrawn {contrasts.REDRAWN}"]
        )
        self.assertIn("rect#beside-redrawn", self.faults)

    def test_a_band_s_soft_edge_is_not_read_as_its_ground(self):
        self.assertIn("line#line-soft", self.ratios)
        self.assertNotIn("line#line-soft", self.faults)

    def test_a_bar_holding_a_painted_child_nobody_sees_is_still_read(self):
        self.assertEqual(len(self.named("div#bar-tip ")), 1)

    def test_a_declared_text_box_or_use_is_exempt(self):
        self.assertEqual(self.named("bar-gradient"), [])
        self.assertIn("use#point-spare", self.exempt)
        self.assertNotIn("use#point-spare", self.faults)

    def test_a_chart_inside_another_is_read(self):
        self.assertIn("use#point-inner", self.ratios)

    def test_listing_the_parts_changes_nothing_on_the_page(self):
        self.assertEqual(self.listed.replace(' style=""', ""), self.before)

    def test_the_page_gets_its_own_elements_back(self):
        self.assertEqual(self.after, self.before)


class UnreadPaint(unittest.TestCase):  # #1110
    @classmethod
    def setUpClass(cls):
        out, readings = measured(
            "contrast-tier01-unread.html",
            {"chart": ".chart", "unneeded-mark": ".band"},
        )
        found = out["vault.chart-contrast"]
        cls.faults = [f["subject"] for f in found.faults]
        cls.unmeasured = found.unmeasured
        cls.ratios = {r.subject: r.ratio for r in readings if r.role == "chart mark"}

    def named(self):
        found = (
            re.match(r"(.+?) in figure\S* (.+), so its", u) for u in self.unmeasured
        )
        return sorted((m[1], m[2]) for m in found if m)

    def test_every_paint_with_no_fill_or_stroke_is_named_and_no_other(self):
        pseudo = "is a painted pseudo-element"
        browser = "is drawn by the browser"
        boxed = "paints a box in a foreignObject"
        ring = "is painted by a shadow or outline"
        self.assertEqual(
            self.named(),
            sorted(
                [
                    ("polyline#marked", "draws markers"),
                    ("image#picture", "draws an image"),
                    ("div#boxed", boxed),
                    ("foreignObject#painted-fo", boxed),
                    ("div#before::before", pseudo),
                    ("div#after::after", pseudo),
                    ("div#icon::before", pseudo),
                    ("figure#own::before", pseudo),
                    ("progress#done", browser),
                    ("meter#level", browser),
                    ("video#clip", browser),
                    ("iframe#frame", browser),
                    ("object#thing", browser),
                    ("embed#plug", browser),
                    ("div#shadow", ring),
                    ("div#ring", ring),
                ]
            ),
        )

    def test_a_line_lying_wholly_on_a_bar_is_read_as_it_shows_on_the_bar(self):
        self.assertEqual(
            sorted(self.faults), ["polyline#faint-over", "polyline#sheer-over"]
        )
        for line in ("polyline#clear-over", "polyline#dim-over"):
            self.assertIn(line, self.ratios)

    def test_a_needed_line_with_nothing_to_read_it_against_cannot_be_measured(self):
        self.assertEqual(
            [u.split(" ")[0] for u in self.unmeasured if "next to it" in u],
            ["line#on-stroke"],
        )


class LineOnFill(unittest.TestCase):  # #1112
    @classmethod
    def setUpClass(cls):
        out, readings = measured("contrast-tier01-on-fill.html", {"chart": ".chart"})
        found = out["vault.chart-contrast"]
        cls.faults = {f["subject"]: f["detail"] for f in found.faults}
        cls.ratios = {r.subject: r.ratio for r in readings if r.role == "chart mark"}

    def test_a_faint_line_on_a_fill_whose_ends_show_ground_faults_against_the_fill(
        self,
    ):
        for line in (
            "line#on-bar",
            "line#on-seam",
            "line#over-bars",
            "line#upright-on-bar",
            "line#slant-on-fill",
        ):
            self.assertIn("1.26:1", self.faults.get(line, ""), line)

    def test_a_fill_at_one_end_or_of_the_line_s_own_paint_is_not_its_ground(self):
        for line in (
            "line#to-dot",
            "line#through-own",
            "line#bars-to-dot",
            "line#dumbbell",
            "line#across-one-bar",
            "line#through-dots",
            "line#in-own-tint",
        ):
            self.assertIn(line, self.ratios)
            self.assertNotIn(line, self.faults)

    def test_a_fill_along_one_side_of_a_line_is_not_its_ground(self):
        for line in (
            "line#axis-under-bars",
            "line#top-of-area",
            "line#axis-beside-bars",
        ):
            self.assertIn(line, self.ratios)
            self.assertNotIn(line, self.faults)


class Unneeded(unittest.TestCase):  # #507
    def chart(self, key):
        code, out, err, found = DONE[key]
        answer = found["answers"]["vault.chart-contrast"]
        return code, out + err, answer, [f["subject"] for f in answer["faults"]]

    def test_a_faint_mark_declared_unneeded_is_exempt_with_its_ratio_and_the_chart_passes(
        self,
    ):
        code, said, answer, faults = self.chart("unneeded")
        self.assertEqual((code, answer["answer"], faults), (0, "pass", []), said)
        exempt = {f["subject"]: f["detail"] for f in answer["exempt"]}
        self.assertEqual(
            sorted(exempt),
            ["path#grid-a", "rect#grid-c", "rect#slice-a", "rect#slice-b"],
        )
        self.assertEqual(
            exempt["path#grid-a"],
            "is exempt as an unneeded mark by --parts unneeded-mark '.grid, .slice', and is 1.25:1 (#e6e6e6) "
            "against the chart's ground (#ffffff) next to it; 3:1 needed",
        )
        self.assertIn("against rect#slice-b", exempt["rect#slice-a"])

    def test_a_mark_exempt_only_in_another_scheme_is_listed_there_with_its_ratio(
        self,
    ):  # #678
        code, said, _, _ = self.chart("unneeded-schemes")
        theme = DONE["unneeded-schemes"][3]["answers"]["vault.theme-contrast"]
        self.assertEqual(
            (code, theme["answer"], theme["faults"]), (0, "pass", []), said
        )
        exempt = {f["subject"]: f["detail"] for f in theme["exempt"]}
        mark = "is exempt as an unneeded mark by --parts unneeded-mark '.grid', and is"
        self.assertEqual(
            exempt["path#grid-dark"],
            f"in the dark scheme, {mark} 1.49:1 (#333333) against the chart's ground (#111111) next to it; "
            "3:1 needed (vault.chart-contrast)",
        )
        self.assertEqual(
            exempt["path#grid-more"],
            f"in the more contrast scheme, {mark} 3.54:1 (#888888) against the chart's ground (#ffffff) next to it; "
            "4.5:1 needed (vault.chart-contrast)",
        )

    def test_a_mark_exempt_in_light_too_is_listed_once_under_the_chart_question(
        self,
    ):  # #678
        _, _, answer, _ = self.chart("unneeded-schemes")
        self.assertEqual([f["subject"] for f in answer["exempt"]], ["path#grid-both"])
        theme = DONE["unneeded-schemes"][3]["answers"]["vault.theme-contrast"]
        self.assertNotIn("path#grid-both", [f["subject"] for f in theme["exempt"]])

    def test_a_declared_mark_clearing_3_to_1_is_not_listed_exempt(self):
        _, said, answer, _ = self.chart("unneeded")
        self.assertNotIn("path#grid-e", said)
        self.assertNotIn("path#grid-e", [f["subject"] for f in answer["exempt"]])

    def test_a_mark_beside_an_unneeded_one_is_read_against_the_ground_behind(self):
        _, _, _, faults = self.chart("unneeded")
        self.assertNotIn("rect#bar-c", faults)
        _, _, undeclared, _ = self.chart("unneeded-undeclared")
        details = {f["subject"]: f["detail"] for f in undeclared["faults"]}
        self.assertIn("is 2.83:1 (#767676) against rect#grid-c", details["rect#bar-c"])

    def test_a_faint_mark_left_undeclared_still_faults(self):
        code, said, answer, faults = self.chart("unneeded-undeclared")
        self.assertEqual(
            (code, answer["answer"], answer["exempt"]), (1, "fail", []), said
        )
        for subject in ("path#grid-a", "path#grid-b", "rect#grid-c", "rect#slice-a"):
            self.assertIn(subject, faults)

    def test_a_faint_data_line_faults_though_its_gridline_is_declared(self):
        code, said, answer, faults = self.chart("unneeded-line")
        self.assertEqual(
            (code, answer["answer"], faults), (1, "fail", ["polyline#line-b"]), said
        )
        self.assertEqual([f["subject"] for f in answer["exempt"]], ["path#grid-b"])

    def test_a_declaration_with_no_mark_or_no_chart_to_act_on_is_a_note(self):
        for key, why in (
            (
                "unneeded-unmatched",
                "--parts unneeded-mark '.nothing' matches no mark of the declared chart '#chart-e', "
                "so it exempts no mark",
            ),
            (
                "unneeded-group",
                "--parts unneeded-mark '#axis-e' matches no mark of the declared chart '#chart-e', "
                "so it exempts no mark",
            ),
            (
                "unneeded-chartless",
                "--parts unneeded-mark '.grid' is declared, but no chart is, so it exempts no mark",
            ),
        ):
            with self.subTest(key):
                code, said, answer, _ = self.chart(key)
                self.assertEqual(
                    (code, answer["answer"], answer["unmeasured"]),
                    (0, "pass", []),
                    said,
                )
                self.assertEqual([n["note"] for n in answer["notes"]], [why])

    def test_a_declaration_matching_only_a_mark_that_cannot_be_measured_is_no_note(
        self,
    ):
        code, said, answer, _ = self.chart("unneeded-patterned")
        self.assertEqual(
            (code, answer["answer"], answer["notes"]), (6, "cannot measure", []), said
        )
        self.assertIn("rect#band-f", answer["unmeasured"][0]["reason"])

    def test_an_unneeded_mark_selector_that_is_no_css_exits_2(self):
        code, out, err, _ = DONE["unneeded-bad"]
        self.assertEqual(code, 2, out + err)
        self.assertIn("check-access.py: --parts is not a CSS selector: path[", err)


if __name__ == "__main__":
    child.main()
