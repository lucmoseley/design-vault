import concurrent.futures
import json
import os
import re
import sys
import tempfile
import types
import unittest
import unittest.mock

import numpy as np

HERE = os.path.dirname(__file__)
SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-access.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "access")
sys.path.insert(0, HERE)
import child  # noqa: E402
import refused_styles  # noqa: E402

SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

schemes = siblings.load(SCRIPTS, "access-schemes.py")
contrasts = schemes.contrasts
with open(contrasts.TABLE, encoding="utf8") as fh:
    TABLE = contrasts.parse_table(fh.read())

PALETTE, MORE, FORCED = schemes.QUESTION_IDS
RUN_S = 300  # guess, #938
SCRATCH = tempfile.TemporaryDirectory()
DONE = {}
NONE = dict.fromkeys(("carousel", "chart", "swatch", "colour-picker"))
CHART = {**NONE, "chart": "#chart"}


def run(key, page, declared=None):
    path = os.path.join(FIXTURES, f"schemes-{page}.html")
    if key == "refused":
        path = refused_styles.refusing(path, SCRATCH.name)
    out = os.path.join(SCRATCH.name, key)
    args = []
    if declared:
        parts = os.path.join(SCRATCH.name, f"{key}.json")
        with open(parts, "w", encoding="utf8") as fh:
            json.dump({"declared": declared}, fh)
        args = ["--parts", parts]
    r = child.run(
        [sys.executable, SCRIPT, path, "--out", out, "--schemes", *args],
        timeout=RUN_S,
    )
    with open(os.path.join(out, "schemes.json"), encoding="utf8") as fh:
        return r.returncode, r.stdout + r.stderr, json.load(fh)["answers"]


def setUpModule():
    runs = {
        "fault": lambda: run("fault", "fault", CHART),
        "refused": lambda: run("refused", "fault", CHART),
        "clean": lambda: run(
            "clean",
            "clean",
            {**CHART, "swatch": "#swatch", "unneeded-mark": ".grid"},
        ),
        "edge": lambda: run("edge", "edge"),
        "edge-declared": lambda: run("edge-declared", "edge", NONE),
    }
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        DONE.update(zip(runs, pool.map(lambda go: go(), runs.values()), strict=True))


def tearDownModule():
    SCRATCH.cleanup()


def faults(key, qid):
    return {
        f["subject"].rsplit("#", 1)[-1]: f["detail"]
        for f in DONE[key][2][qid]["faults"]
    }


class Faults(unittest.TestCase):
    def test_every_plant_is_named_under_its_record_and_nothing_else(self):
        code, said, _ = DONE["fault"]
        self.assertEqual(code, 1, said)
        for qid, plants in {
            PALETTE: {
                "rung-link",
                "rung-status",
                "hue-status",
                "pale-card",
                "white-field",
                "hue-card",
                "dot-plant",
            },
            MORE: {"rung-status", "hue-status", "more-kept"},
            FORCED: {
                "mask-plant",
                "art-plant",
                "gradient-plant",
                "bar-plant",
                "pseudo-plant::before",
                "dot-plant",
                "fill-plant",
                "opt-plant",
                "tab-plant",
                "bar-a",
                "bar-b",
            },
        }.items():
            with self.subTest(qid):
                self.assertEqual(set(faults("fault", qid)), plants)

    def test_a_palette_fault_says_what_the_colour_lost(self):
        found = faults("fault", PALETTE)
        self.assertIn("2.20:1 in the dark theme (#0645ad)", found["rung-link"])
        self.assertIn("off the 7:1 rung", found["rung-link"])
        self.assertIn("changes hue in the dark theme", found["hue-status"])
        self.assertIn("still filled at a light tone", found["pale-card"])
        self.assertIn("changes its fill's hue", found["hue-card"])

    def test_more_contrast_is_asked_of_each_theme(self):
        said = " ".join(
            f["detail"]
            for f in DONE["fault"][2][MORE]["faults"]
            if f["subject"].endswith("#more-kept")
        )
        for theme in ("light", "dark"):
            self.assertIn(f"in the {theme} theme", said)

    def test_a_black_svg_vanishes_on_a_dark_contrast_theme_alone(self):
        found = faults("fault", FORCED)
        self.assertIn("with a dark contrast theme", found["fill-plant"])
        self.assertNotIn("with a light contrast theme", found["fill-plant"])
        for plant in ("mask-plant", "gradient-plant"):
            for theme in ("light", "dark"):
                self.assertIn(f"with a {theme} contrast theme", found[plant])

    def test_a_state_and_an_opt_out_are_named_as_such(self):
        found = faults("fault", FORCED)
        self.assertIn("is a state drawn at", found["tab-plant"])
        self.assertIn("is no declared chart, swatch", found["opt-plant"])
        self.assertIn("1.11:1 against its ground", found["opt-plant"])

    def test_a_page_that_refuses_added_styles_gets_the_same_answers(self):
        self.assertEqual(DONE["refused"][2], DONE["fault"][2])


class Clean(unittest.TestCase):
    def test_the_clean_page_meets_every_record(self):
        code, said, found = DONE["clean"]
        self.assertEqual(code, 0, said)
        for qid in schemes.QUESTION_IDS:
            with self.subTest(qid):
                self.assertEqual(
                    (found[qid]["answer"], found[qid]["unmeasured"]), ("pass", [])
                )

    def test_what_may_stay_is_listed_as_exempt(self):
        found = DONE["clean"][2]
        self.assertEqual(
            [f["subject"] for f in found[PALETTE]["exempt"]], ["div#sample"]
        )
        self.assertEqual(
            sorted(f["subject"] for f in found[FORCED]["exempt"]),
            ["div#chart > div.grid", "div#swatch"],
        )


class Edges(unittest.TestCase):
    def test_a_page_inverted_in_dark_fails_by_that_alone(self):
        found = faults("edge", PALETTE)
        self.assertEqual(list(found), ["html"])
        self.assertIn("filter: invert()", found["html"])

    def test_a_theme_more_contrast_leaves_alone_is_one_fault_naming_its_parts(self):
        found = faults("edge", MORE)
        self.assertEqual(list(found), ["the light theme"])
        self.assertIn("p#soft", found["the light theme"])

    def test_a_state_marked_by_a_class_or_a_fill_alone_is_lost(self):
        self.assertEqual(set(faults("edge", FORCED)), {"here", "check"})

    def test_what_cannot_be_told_is_not_judged(self):
        reasons = [u["reason"] for u in DONE["edge"][2][FORCED]["unmeasured"]]
        for start in (
            r"canvas#drawn may be a chart",
            r"span#swapped shows on the page and is not found",
            r"p#own sets forced-color-adjust: none, and --parts does not say",
        ):
            with self.subTest(start):
                self.assertTrue(any(re.match(start, r) for r in reasons), reasons)

    def test_an_opt_out_faults_once_every_part_it_could_be_is_declared_absent(self):
        self.assertIn("own", faults("edge-declared", FORCED))
        reasons = [u["reason"] for u in DONE["edge-declared"][2][FORCED]["unmeasured"]]
        self.assertFalse([r for r in reasons if "canvas" in r or "p#own" in r])


class Accents(unittest.TestCase):
    def judged(self, was, now, *, link=False, colours=((26, 79, 180), (26, 79, 180))):
        light, dark = (
            {("a", "text"): schemes.Accent(ratio, colour, link)}
            for ratio, colour in zip((was, now), colours, strict=True)
        )
        return schemes.accent_faults(light, dark, TABLE)

    def test_a_fall_below_the_floor_or_off_a_rung_faults_and_a_fall_on_it_does_not(
        self,
    ):
        self.assertTrue(self.judged(7.4, 6.9))
        self.assertTrue(self.judged(5, 4.4))
        self.assertFalse(self.judged(6.9, 4.6))
        self.assertFalse(self.judged(4.4, 2))

    def test_a_neutral_part_is_read_only_where_it_is_a_link(self):
        grey = ((80, 80, 80), (80, 80, 80))
        self.assertFalse(self.judged(8, 2, colours=grey))
        self.assertTrue(self.judged(8, 2, link=True, colours=grey))

    def test_a_hue_may_drift_along_a_ramp(self):
        amber = ((180, 83, 9), (251, 191, 36))
        self.assertFalse(self.judged(5, 9, colours=amber))
        self.assertTrue(self.judged(5, 9, colours=((179, 38, 30), (107, 214, 138))))


class Containers(unittest.TestCase):
    def judged(self, light, dark, *, ground=(18, 18, 18), own=False):
        was = {"subject": "div", "fill": list(light)}
        now = {"fill": list(dark), "ground": list(ground), "own": own}
        return schemes.container_judged([was], [now], TABLE)

    def test_a_light_tone_stays_a_fault_until_past_the_middle(self):
        for after, faulted in (
            ((232, 240, 254), 1),
            ((160, 160, 160), 1),
            ((130, 130, 130), 0),
        ):
            with self.subTest(after):
                self.assertEqual(len(self.judged((232, 240, 254), after)[0]), faulted)

    def test_a_brand_fill_a_fill_dark_in_light_and_its_grounds_own_colour_may_stay(
        self,
    ):
        self.assertEqual(self.judged((255, 212, 0), (255, 212, 0)), ([], []))
        self.assertEqual(self.judged((20, 20, 20), (240, 240, 240)), ([], []))
        self.assertEqual(
            self.judged((255, 255, 255), (255, 255, 255), ground=(255, 255, 255)),
            ([], []),
        )


class Raised(unittest.TestCase):
    def test_only_a_part_on_the_lower_rung_owes_a_rise(self):
        part = contrasts.PartReading
        normal = [
            part("low", "text", 5.0),
            part("top", "text", 7.2),
            part("under", "text", 3.0),
        ]
        for more, faulted in ((5.0, 1), (4.8, 1), (5.2, 0)):
            with self.subTest(more):
                found, unread = schemes.raised_faults(
                    "light",
                    normal,
                    [
                        part("low", "text", more),
                        part("top", "text", 7.2),
                        part("under", "text", 3.0),
                    ],
                    TABLE,
                )
                self.assertEqual(
                    ([f["subject"] for f in found], unread), (["low"] * faulted, [])
                )

    def test_a_part_not_found_again_is_unmeasured(self):
        found, (why,) = schemes.raised_faults(
            "dark", [contrasts.PartReading("low", "icon", 3.5)], [], TABLE
        )
        self.assertEqual(found, [])
        self.assertIn("was not read in the dark theme", why)


class Marks(unittest.TestCase):
    def seen(self, box, ratio=5.0):
        return schemes.Seen(ratio, np.zeros(3), box)

    def shown(self, *marks):
        listed = [
            {"kind": kind, "where": where, "chart": 0} for kind, where, _ in marks
        ]
        return schemes.shown_marks(listed, [self.seen(box) for *_, box in marks])

    def test_a_loose_line_or_large_box_is_no_icon_and_a_named_one_is(self):
        for where, box, shown in (
            ("loose", [0, 0, 40, 2], []),
            ("loose", [0, 0, 200, 200], []),
            ("loose", [0, 0, 10, 10], [0]),
            ("control", [0, 0, 20, 2], [0]),
            ("named", [0, 0, 200, 200], [0]),
        ):
            with self.subTest(where=where, box=box):
                self.assertEqual(self.shown(("icon", where, box)), shown)

    def test_what_lies_behind_text_or_a_smaller_icon_is_a_ground(self):
        disc = ("icon", "named", [0, 0, 40, 40])
        self.assertEqual(self.shown(disc, ("text", None, [10, 10, 30, 30])), [1])
        self.assertEqual(self.shown(disc, ("icon", "named", [10, 10, 30, 30])), [1])
        self.assertEqual(self.shown(disc, ("text", None, [50, 0, 80, 20])), [0, 1])

    def test_the_box_round_every_other_mark_is_the_plots_ground(self):
        plot = ("chart mark", None, [0, 0, 100, 100])
        bars = [("chart mark", None, [x, 50, x + 10, 100]) for x in (0, 20)]
        self.assertEqual(self.shown(plot, *bars), [1, 2])
        self.assertEqual(self.shown(plot), [0])

    def test_pixels_that_move_by_themselves_are_not_read(self):
        on = np.full((10, 10, 3), 255, dtype=np.uint8)
        off = on.copy()
        off[2:4, 2:4] = 0
        self.assertEqual(schemes.seen(on, on, off, [0, 0, 10, 10]).box, [2, 2, 4, 4])
        self.assertEqual(schemes.seen(on, off, off, [0, 0, 10, 10]), schemes.UNSEEN)

    def test_a_faint_mark_need_only_show_as_it_did(self):
        mark = {"kind": "icon", "subject": "i"}
        for was, now, faulted in (
            (2.0, 2.0, False),
            (2.0, 1.2, True),
            (9, 3, False),
            (9, 2.9, True),
        ):
            with self.subTest(was=was, now=now):
                fault = schemes._forced_fault(
                    "dark",
                    mark,
                    self.seen([0, 0, 1, 1], was),
                    self.seen([0, 0, 1, 1], now),
                    floor=TABLE.icon,
                )
                self.assertEqual(bool(fault), faulted)


class Overlap(unittest.TestCase):
    def test_marks_past_the_last_group_are_said_to_be_unread(self):
        from playwright.sync_api import sync_playwright

        stacked = "".join(
            f'<svg id="s{k}" width="20" height="20" style="position:absolute;top:{k}px"><rect width="20" height="20"/></svg>'
            for k in range(3)
        )
        at = types.SimpleNamespace(parts={}, absent={"chart": None}, logotype=[])
        with (
            sync_playwright() as p,
            unittest.mock.patch.object(schemes, "MAX_GROUPS", 2),
        ):
            browser = p.chromium.launch()
            page = browser.new_page()
            page.set_content(stacked)
            read = schemes.Schemes(browser, at, 390, read=None, scripts=())
            _, normal = read._marks(page)
            browser.close()
        self.assertEqual([s is None for s in normal], [False, False, True])
        self.assertTrue(
            read.out[FORCED].unmeasured[0].startswith("svg#s2 could not be read")
        )


if __name__ == "__main__":
    child.main()
