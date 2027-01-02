# #768, #769, #770
import concurrent.futures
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
import unittest
from unittest import mock
import urllib.parse

import numpy as np
from PIL import Image

HERE = os.path.dirname(__file__)
SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-access.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "access")
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path
from progress_lines import counted, ticks  # noqa: E402
import lane_width  # noqa: E402
import page_clock  # noqa: E402
import refused_styles  # noqa: E402

REQUIREMENTS = os.path.realpath(os.path.join(HERE, "..", "plugin", "requirements.txt"))


SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import runner  # noqa: E402
import siblings  # noqa: E402

maths = siblings.load(SCRIPTS, "access-pixels.py")
answering = siblings.load(SCRIPTS, "access-answers.py")
boxes = siblings.load(SCRIPTS, "access-boxes.py")
contrasts = siblings.load(SCRIPTS, "access-contrast.py")
offview = siblings.load(SCRIPTS, "access-offview.py")
keys = siblings.load(SCRIPTS, "access-keys.py")
prelude = siblings.load(SCRIPTS, "access-page.py")
colour_space = maths.colour_space
with open(contrasts.TABLE) as table:
    TABLE = contrasts.parse_table(table.read())
FLOORS = TABLE.floors

RUNS = (
    "keyboard-tier01-spin",  # the five longest first, measured 45-69 s, #656
    "keyboard-tier01-fault",
    "keyboard-tier01-clean",
    "keyboard-tier01-more",
    "keyboard-tier01-skip",
    "contrast",
    "edge",
    "flush",
    "target",
    "link",
    "keyboard",
    "focus",
    "frames",
    "flicker",
    "motion",
    "loop",
    "clean",
    "dates",
    "unmeasurable",
    "touch",
    "noise",
    "held",
    "dusk",
    "faint",
    "logotype",
    "strokes",
    "growing",
    "covered",
    "trapped",
    "under-foot",
    "veil",
    "veiled",
    "modal",
    "modal-aria",
    "resting",
    "resting-faint",
    "resting-strip",
    "skip-away",
    "skip-away-elsewhere",
    "menu-redrawn",
    "menu-wrapped",
    "menu-gone",
    "details-closed",
    "details-open",
    "details-edges",
    "details-click",
    "details-link",
    "details-dark",
    "details-stuck",
    "details-refuses",
    "details-clip",
    "refused-covered",
    "refused-resting-faint",
    "ring-settle",
    "veil-met",
    "target-holds",
    "shadow-focus",
    "scrolled-body-quirks",
)
MENUS = pathlib.Path(HERE, "fixtures", "drivers", "overlay-redrawn.html").resolve()
PAGES = {
    "menu-redrawn": f"{MENUS.as_uri()}?redraws=whole",
    "menu-wrapped": f"{MENUS.as_uri()}?redraws=content&unnamed",
    "menu-gone": f"{MENUS.as_uri()}?redraws=whole&once=trigger",
}
PARTS = os.path.join(FIXTURES, "keyboard-tier01-parts.json")
ARGS = {
    "logotype": ["--logotype", "header .brand", "--logotype", "svg.mark"],
    **{
        f"keyboard-tier01-{n}": ["--parts", PARTS]
        for n in ("fault", "clean", "more", "skip", "spin")
    },
}
KEYS = {
    "vault.skip-link": "#skip-link",
    "vault.visual-order": "#visual-order",
    "vault.scroller-focus": "#scroller-focus",
    "vault.roving-focus": "#roving-focus",
    "vault.menu-focus": "#menu-focus",
    "vault.carousel-focus": "#carousel-focus",
    "vault.ring-outline": "#ring-outline",
    "vault.focus-colour-kept": "#focus-colour-kept",
    "vault.focus-visible": "#focus-visible",
}
SCRATCH = tempfile.TemporaryDirectory()
REFUSED = {"covered": "refused-covered", "resting-faint": "refused-resting-faint"}
DONE = child.Fetched(lambda name: check(name), RUNS)
READS = []


def setUpModule():
    siblings.load(SCRIPTS, "check-access.py")
    for name, refused in REFUSED.items():
        PAGES[refused] = refused_styles.refusing(
            os.path.join(FIXTURES, f"{name}.html"), SCRATCH.name
        )
    wall, prelude.CLOCK = prelude.CLOCK, page_clock.PageClock()
    try:
        lanes = lane_width.width(os.environ, runner.free_mb())
        with concurrent.futures.ThreadPoolExecutor(lanes) as pool:
            names = child.wanted(RUNS)
            runs = [pool.submit(check, name) for name in names]
            for read in child.wanted(READS):
                read.future = pool.submit(read.run)
    finally:
        prelude.CLOCK = wall
    DONE.update(zip(names, (run.result() for run in runs), strict=True))


RUN_S, ARGUMENT_RUN_S = 600, 120  # guess, #189


def script(*args, timeout):
    return child.run([sys.executable, SCRIPT, *args], timeout=timeout)


def clocked(*args, timeout):
    return child.run(page_clock.clocked_command(SCRIPT, *args), timeout=timeout)


def check(name):
    out = os.path.join(SCRATCH.name, name)
    r = clocked(
        PAGES.get(name, os.path.join(FIXTURES, f"{name}.html")),
        "--out",
        out,
        *ARGS.get(name, []),
        timeout=RUN_S,
    )
    found = None
    if os.path.exists(os.path.join(out, "access.json")):
        with open(os.path.join(out, "access.json"), encoding="utf8") as fh:
            found = json.load(fh)
    return r.returncode, r.stdout, r.stderr, found


BLOCKED = (
    "import runpy, sys; sys.modules[sys.argv[1]] = None; sys.argv = sys.argv[2:]; "
    "runpy.run_path(sys.argv[0], run_name='__main__')"
)


def without(package, *args):
    return child.run(
        [sys.executable, "-c", BLOCKED, package, SCRIPT, *args], timeout=ARGUMENT_RUN_S
    )


def tearDownModule():
    SCRATCH.cleanup()


def inked(layer):
    return (layer[..., 3:] > maths.PAINT_NOISE).any(axis=-1)


def solid(rgb, w=40, h=20):
    return np.full((h, w, 3), rgb, dtype=np.uint8)


def layer_of(ink):
    layer = np.zeros((*ink.shape, 6), np.uint8)
    layer[..., 3:] = ink[..., None] * 255
    return layer


def text_contrast(shot, ink, text, floors, *, held=()):
    return maths.text_reading(shot, layer_of(ink), text, floors, held=held)[:2]


class OneCopy(unittest.TestCase):  # #606
    def test_check_access_s_siblings_are_the_copies_this_test_loaded(self):
        access = siblings.load(SCRIPTS, "check-access.py")
        self.assertIs(access.maths, maths)
        self.assertIs(access.answering, answering)
        self.assertIs(access.pseudo_boxes, boxes)
        self.assertIs(access.contrasts, contrasts)
        self.assertIs(access.prelude, prelude)  # #641
        self.assertIs(keys.prelude, prelude)
        self.assertIs(contrasts.prelude, prelude)
        self.assertIs(access.pointing.prelude, prelude)
        self.assertIs(access.pointing.answering, answering)


class Arithmetic(unittest.TestCase):
    def text(self, rgb, size=16, weight=400, alpha=1.0):
        return {
            "subject": "p",
            "why": None,
            "color": [*rgb, alpha],
            "size": size,
            "weight": weight,
            "rects": [[0, 0, 40, 20]],
        }

    def read(self, shot, text):
        return text_contrast(shot, np.ones(shot.shape[:2], dtype=bool), text, FLOORS)

    def test_a_stroke_3_px_thick_either_way_is_not_read_as_what_is_behind_974(self):
        text = {**self.text([0, 0, 0]), "rects": [[0, 0, 40, 30]]}
        for stroke in (np.s_[5:25, 18:21], np.s_[14:17, 5:35]):
            shot = solid(255, h=30)
            shot[stroke] = 0
            self.assertEqual(self.read(shot, text), (None, None), stroke)

    def test_large_text_is_24_px_or_18_66_px_bold(self):
        self.assertTrue(maths.large(24, 400, FLOORS))
        self.assertTrue(maths.large(23.99, 400, FLOORS))
        self.assertFalse(maths.large(23.9, 699, FLOORS))
        self.assertTrue(maths.large(18.66, 700, FLOORS))
        self.assertFalse(maths.large(18.66, 600, FLOORS))
        self.assertFalse(maths.large(18.5, 700, FLOORS))

    def test_large_text_needs_3_to_1_and_body_text_4_5(self):
        grey = [0x94] * 3
        fault, _ = self.read(solid(255), self.text(grey))
        self.assertIn("3.03:1 against #ffffff behind it; 4.5:1 needed", fault)
        self.assertEqual(self.read(solid(255), self.text(grey, size=24)), (None, None))
        self.assertEqual(
            self.read(solid(255), self.text(grey, size=19, weight=700)),
            (None, None),
        )
        self.assertIsNotNone(self.read(solid(255), self.text(grey, size=19))[0])

    def test_see_through_text_is_blended_with_what_is_behind_it(self):
        self.assertEqual(self.read(solid(255), self.text([0, 0, 0])), (None, None))
        fault, _ = self.read(solid(255), self.text([0, 0, 0], alpha=0.4))
        self.assertIn("#999999 text", fault)

    def test_text_with_nothing_behind_it_in_the_screenshot_cannot_be_measured(self):
        text = self.text((0, 0, 0)) | {"rects": [[50, 50, 90, 70]]}
        self.assertEqual(
            self.read(solid((255, 255, 255)), text),
            (None, "p lies off the screenshot"),
        )

    def test_one_dark_pixel_behind_a_glyph_fails_its_text_but_one_beside_the_glyphs_does_not(
        self,
    ):
        shot = solid(255)
        shot[5, 10] = 30
        ink = np.zeros((20, 40), dtype=bool)
        ink[4:16, 8:12] = True
        black = self.text([0, 0, 0])
        self.assertIsNotNone(text_contrast(shot, ink, black, FLOORS)[0])
        ink[:] = False
        ink[4:16, 20:24] = True
        self.assertEqual(text_contrast(shot, ink, black, FLOORS), (None, None))
        ink[:] = False
        self.assertEqual(text_contrast(shot, ink, black, FLOORS), (None, None))

    def test_a_line_in_the_texts_own_colour_across_its_glyphs_is_not_read_but_a_band_is(
        self,
    ):  # #257
        black = self.text([0, 0, 0])
        shot = solid(255)
        shot[9] = shot[12] = 0x60
        shot[10:12] = 0
        self.assertEqual(self.read(shot, black), (None, None))
        shot[6:14] = 0
        fault, _ = self.read(shot, black)
        self.assertIn("1.00:1 against #000000 behind it", fault)

    def test_a_band_the_texts_box_cuts_to_2_px_is_still_a_band(self):  # #257
        black = self.text([0, 0, 0]) | {"rects": [[0, 10, 40, 30]]}
        shot = solid(255, h=40)
        shot[4:12] = 0
        fault, _ = self.read(shot, black)
        self.assertIn("1.00:1 against #000000 behind it", fault)

    def test_a_1_px_line_in_another_colour_across_the_glyphs_is_read(self):  # #257
        shot = solid(255)
        shot[10] = 0x44
        fault, _ = self.read(shot, self.text([0x11] * 3))
        self.assertIn("1.94:1 against #444444 behind it", fault)

    def test_lines_in_the_texts_own_colour_under_every_glyph_pixel_are_read(
        self,
    ):  # #257
        black = self.text([0, 0, 0])
        shot = solid(0x30)
        shot[::3] = 0
        fault, _ = self.read(shot, black)
        self.assertIn("1.00:1 against #000000 behind it", fault)
        shot = solid(0x30)
        shot[::4] = 0
        fault, _ = self.read(shot, black)
        self.assertIn("1.59:1 against #303030 behind it", fault)

    def test_a_control_edge_is_its_best_side_line_or_its_fill(self):
        page = solid(255, 100, 60)
        shot = page.copy()
        shot[20, 20:80] = 0x76
        best = maths.edge_contrast(shot, page, [20, 20, 80, 50]).ratio
        self.assertAlmostEqual(best, 4.54, places=2)
        shot = page.copy()
        shot[24:46, 24:76] = 0x76
        self.assertAlmostEqual(
            maths.edge_contrast(shot, page, [20, 20, 80, 50])[0], 4.54, places=2
        )
        self.assertAlmostEqual(
            maths.edge_contrast(page, page, [20, 20, 80, 50])[0], 1.0
        )

    def test_a_control_off_the_screenshot_cannot_be_measured(self):
        page = solid(255, 60, 30)
        self.assertIsNone(maths.edge_contrast(page, page, [-90, -40, -30, -10]))
        self.assertIsNone(
            maths.control_edge(
                page, [page], [{"subject": "input", "rect": [-90, -40, -30, -10]}]
            )
        )

    def test_a_neighbours_edge_flush_against_a_control_is_not_its_own(self):  # #220
        page = solid(255, 140, 100)
        page[60:62, 20:120] = 0x22
        shot = page.copy()
        shot[30, 30:110] = shot[59, 30:110] = 0xE7
        shot[30:60, 30] = shot[30:60, 109] = 0xE7
        field = {"subject": "input", "rect": [30, 30, 110, 60]}
        box, ratio, behind = maths.control_edge(shot, [page], [field])
        self.assertIs(box, field)
        self.assertAlmostEqual(ratio, 1.24, places=2)
        self.assertEqual(maths.hexed(behind), "#ffffff")

    def test_controls_whose_edges_meet_are_hidden_in_shots_apart(self):  # #220
        def control(*rect):
            return [{"subject": "input", "rect": list(rect)}]

        flush = [control(0, 0, 48, 36), control(48, 0, 96, 36), control(96, 0, 144, 36)]
        self.assertEqual(maths.hide_groups(flush), [0, 1, 0])
        apart = [control(0, 0, 48, 36), control(0, 41, 48, 77)]
        self.assertEqual(maths.hide_groups(apart), [0, 0])

    def test_a_pixel_that_differs_between_two_shots_of_one_state_has_moved(self):
        shot = solid(255, 40, 20)
        again = shot.copy()
        again[10, 30] = 0
        self.assertTrue(maths.moved(shot, again, [28, 8, 34, 14]))
        self.assertFalse(maths.moved(shot, again, [0, 0, 20, 20]))

    def test_a_pixel_within_paint_noise_between_two_shots_has_not_moved(self):  # #756
        shot = solid(255, 255, 255)
        again = shot.copy()
        again[10, 30] = (255, 255, 255 - maths.PAINT_NOISE)
        self.assertFalse(maths.moved(shot, again, [28, 8, 34, 14]))
        again[10, 30] = (255, 255, 254 - maths.PAINT_NOISE)
        self.assertTrue(maths.moved(shot, again, [28, 8, 34, 14]))

    def test_the_innermost_box_that_draws_an_edge_is_the_controls_edge(self):
        page = solid(255, 140, 100)
        shot = page.copy()
        shot[20, 10:130] = 0xE7
        field = {"subject": "input", "rect": [30, 30, 110, 60]}
        wrapper = {"subject": "label", "rect": [10, 20, 130, 70]}
        box, ratio, _ = maths.control_edge(shot, [shot, page], [field, wrapper])
        self.assertIs(box, wrapper)
        self.assertAlmostEqual(ratio, 1.24, places=2)
        without = shot.copy()
        shot[30, 30:110] = 0x76
        self.assertIs(
            maths.control_edge(shot, [without, page], [field, wrapper])[0], field
        )

    def test_a_focus_indicator_is_the_pixels_focus_changes_by_3_to_1_or_more(self):
        off = solid(255, 100, 60)
        on = off.copy()
        on[20, 20:80] = 0x76
        on[30, 20:80] = 0xE7
        still = np.ones((60, 100), dtype=bool)
        self.assertEqual(maths.focus_changed(on, off, [0, 0, 100, 60], still), 60)
        self.assertEqual(maths.focus_changed(on, off, [0, 25, 100, 60], still), 0)
        still[20, 20:50] = False
        self.assertEqual(maths.focus_changed(on, off, [0, 0, 100, 60], still), 30)

    def test_a_pixel_within_2_px_of_one_that_moves_by_itself_is_not_still(self):
        shot = solid(255, 9, 9)
        moved = shot.copy()
        moved[4, 4] = 0
        kept = np.ones((9, 9), dtype=bool)
        kept[2:7, 2:7] = False
        self.assertTrue((maths.still_pixels(shot, shot, moved, shot) == kept).all())

    def test_a_canvas_pixel_whose_near_neighbours_match_by_chance_is_not_still(self):
        on = solid(255, 12, 12)
        on[:, 4:] = 0
        off = solid(255, 12, 12)
        on_again, off_again = off.copy(), on.copy()
        on_again[4:7, 3:6], off_again[4:7, 3:6] = on[4:7, 3:6], off[4:7, 3:6]
        on[5, 1] = on_again[5, 1] = 0
        still = maths.still_pixels(on, off, on_again, off_again)
        self.assertEqual(maths.focus_changed(on, off, [0, 0, 12, 12], still), 1)

    def test_focus_judged_in_its_still_clip_matches_the_whole_viewport(self):
        off = solid(255, 60, 40)
        off[18:22, 10:30] = 0x30
        on = off.copy()
        on[16, 8:32] = 0x10
        on_again, off_again = on.copy(), off.copy()
        on_again[15, 20] = off_again[15, 20] = 0x80
        on_again[35, 50] = 0x80
        region = [8, 16, 32, 24]
        whole = maths.still_pixels(on, off, on_again, off_again)
        clip, local = maths.still_clip(region, 60, 40)
        self.assertEqual(clip, {"x": 6, "y": 14, "width": 28, "height": 12})
        clipped = [
            s[
                clip["y"] : clip["y"] + clip["height"],
                clip["x"] : clip["x"] + clip["width"],
            ]
            for s in (on, off, on_again, off_again)
        ]
        cut = maths.still_pixels(*clipped)
        self.assertEqual(
            maths.focus_changed(clipped[0], clipped[1], local, cut),
            maths.focus_changed(on, off, region, whole),
        )
        self.assertEqual(maths.focus_changed(on, off, region, whole), 19)

    def test_a_still_clip_stops_at_the_viewport_edge(self):
        edge, local = maths.still_clip([0, 0, 59, 40], 60, 40)
        self.assertEqual(edge, {"x": 0, "y": 0, "width": 60, "height": 40})
        self.assertEqual(local, [0, 0, 59, 40])

    def test_glyphs_are_the_pixels_black_and_white_text_differ_on(self):
        back, black, white = solid(255), solid(255), solid(255)
        black[5, 10] = 0
        self.assertEqual(int(inked(maths.ink_layer(back, black, white)).sum()), 1)
        self.assertTrue(inked(maths.ink_layer(back, black, solid(255, h=21))).all())

    def test_a_pixel_within_paint_noise_is_not_a_glyph_876(self):
        back, black, white = solid(40), solid(40), solid(40)
        black[5, 10] = 40 + maths.PAINT_NOISE
        black[5, 11] = 40 + maths.PAINT_NOISE + 1
        ink = inked(maths.ink_layer(back, black, white))
        self.assertEqual(np.argwhere(ink).tolist(), [[5, 11]])

    def covered(self, drawn, lifted, under=()):
        def side(pixels, dark=()):
            layer = np.zeros((20, 40, 6), np.uint8)
            for at, (black, share) in pixels.items():
                layer[at][:3], layer[at][3:] = black, share
            shot = solid(255)
            for at in dark:
                shot[at] = 0
            return shot, layer

        text = {
            "subject": "p",
            "color": [0, 0, 0, 0.5],
            "cover": "div",
            "size": 16,
            "weight": 400,
            "rects": [[0, 0, 40, 20]],
        }
        return maths.covered_reading(side(drawn, under), side(lifted), text, FLOORS)

    def test_a_washed_text_is_read_at_the_share_of_its_colour_that_gets_through_1048(
        self,
    ):
        lifted = {(5, 10): (0, 127), (5, 11): (100, 40)}
        fault = self.covered({(5, 10): (128, 64), (5, 11): (215, 38)}, lifted)[0]
        self.assertIn("(#808080 text", fault)

    def test_a_multiply_box_is_read_channel_by_channel_1048(self):
        def side(back, share):
            layer = np.zeros((20, 40, 6), np.uint8)
            layer[5, 10, 3:] = share
            return solid(back), layer

        text = {
            "subject": "p",
            "color": [204, 204, 204, 1],
            "cover": "div",
            "size": 16,
            "weight": 400,
            "rects": [[0, 0, 40, 20]],
        }
        yellow = (255, 230, 0)
        fault = maths.covered_reading(
            side(yellow, yellow), side(255, (255, 255, 255)), text, FLOORS
        )[0]
        self.assertIn("against #ffe600 behind it", fault)
        self.assertIn("(#ccb800 text", fault)

    def test_a_washed_texts_own_colour_alpha_is_counted_once_1048(self):
        lifted = {(5, 10): (0, 255)}
        fault = self.covered({(5, 10): (128, 64)}, lifted)[0]
        self.assertIn("(#c0c0c0 text", fault)

    def test_a_text_that_moves_between_shots_is_left_to_its_first_reading_1048(self):
        def shot(share):
            layer = np.zeros((20, 40, 6), np.uint8)
            layer[5, 10, 3:] = share
            return types.SimpleNamespace(sizes=[(20, 40)], shot=solid(255), ink=layer)

        program = siblings.load(SCRIPTS, "check-access.py")
        for again, kept in ((127, True), (0, False)):
            text = {"why": None, "under": None, "rects": [[0, 0, 40, 20]]}
            program.pair_up(text, [(None, (shot(127), shot(127), shot(again)))])
            self.assertEqual("over" in text, kept)

    def test_a_text_lifting_the_box_leaves_unchanged_is_left_to_its_first_reading_1048(
        self,
    ):
        glyph = {(5, 10): (0, 127)}
        self.assertIsNone(self.covered(glyph, glyph))
        self.assertIsNone(self.covered({}, {}))

    def test_a_phase_nothing_washes_is_still_read_beside_a_washed_one_1048(self):
        def shots(back, black, share):
            layer = np.zeros((20, 40, 6), np.uint8)
            layer[5, 10, :3], layer[5, 10, 3:] = black, share
            return solid(back), layer

        washed, plain = shots(255, 0, 100), shots(60, 0, 127)
        clear = shots(255, 0, 127)
        text = {
            "subject": "p",
            "color": [0, 0, 0, 1],
            "cover": "div",
            "why": None,
            "under": None,
            "size": 16,
            "weight": 400,
            "rects": [[0, 0, 40, 20]],
            "over": [(0.0, washed, clear), (0.5, plain, plain)],
        }
        phased = [
            (p, types.SimpleNamespace(shot=s[0], ink=s[1], clear=None, held=()))
            for p, s in ((0.0, washed), (0.5, plain))
        ]
        fault = maths.shots_reading(text, phased, FLOORS)[0]
        self.assertIn("against #3c3c3c", fault)

    def test_two_texts_whose_boxes_overlap_are_told_apart_1048(self):
        a, b, c = (
            {"rects": [r]} for r in ([0, 0, 9, 9], [5, 5, 20, 20], [30, 0, 40, 9])
        )
        self.assertEqual(
            [maths.overlapped(t, [a, b, c]) for t in (a, b, c)], [True, True, False]
        )

    def test_a_resized_covered_text_keeps_a_fault_and_is_else_unmeasured_1048(self):
        text = {
            "subject": "p",
            "color": [170, 170, 170, 1],
            "cover": "div",
            "resized": True,
            "why": None,
            "under": None,
            "size": 16,
            "weight": 400,
            "rects": [[0, 0, 40, 20]],
        }
        layer = np.zeros((20, 40, 6), np.uint8)
        layer[5, 10, 3:] = 255
        for back, fault, why in ((255, True, False), (0, False, True)):
            shot = types.SimpleNamespace(
                shot=solid(back), ink=layer, clear=None, held=()
            )
            got = maths.shots_reading(text, [(None, shot)], FLOORS)
            self.assertEqual((bool(got[0]), bool(got[1])), (fault, why), got)

    def test_a_covered_text_on_a_page_that_changes_size_cannot_be_measured_1048(
        self,
    ):
        both = [types.SimpleNamespace(sizes=[(h, 40)]) for h in (20, 21, 20)]
        text = {"cover": "div", "why": None, "under": None}
        siblings.load(SCRIPTS, "check-access.py").pair_up(text, [(None, both)])
        self.assertTrue(text["resized"])

    def test_a_washed_text_with_no_solid_stroke_showing_cannot_be_measured_1048(
        self,
    ):
        lifted = {(5, 10): (0, 127), (5, 11): (0, 40)}
        why = self.covered({(5, 10): (0, 0), (5, 11): (0, 20)}, lifted)[1]
        self.assertIn("lies under div", why)

    def test_a_text_partly_hidden_is_judged_on_what_still_shows_1048(self):
        lifted = {(5, 10): (0, 127), (5, 30): (0, 127)}
        fault = self.covered({(5, 10): (128, 127), (5, 30): (0, 0)}, lifted)[0]
        self.assertIn("(#808080 text", fault)

    def test_a_pixel_something_solid_crosses_is_left_out_of_a_washed_stroke_1048(self):
        lifted = {(5, 10): (0, 127), (5, 11): (0, 127)}
        drawn = {(5, 10): (155, 100), (5, 11): (10, 20)}
        fault = self.covered(drawn, lifted, under=[(5, 11)])[0]
        self.assertIn("against #ffffff", fault)

    def test_the_antialiased_edge_of_a_box_over_part_of_a_stroke_is_no_wash_1048(self):
        lifted = {(5, 10): (0, 127), (5, 11): (0, 127)}
        self.assertIsNone(self.covered({(5, 10): (0, 127), (5, 11): (0, 40)}, lifted))

    def test_text_too_faint_to_clear_paint_noise_is_unmeasured_876(self):
        shot, ink = solid(255), np.zeros((20, 40), dtype=bool)
        text = {"subject": "p", "why": None, "rects": [[0, 0, 40, 20]], "size": 16}
        floors = types.SimpleNamespace(body=4.5, large=3)
        faint = text_contrast(shot, ink, text | {"color": [0, 0, 0, 0.025]}, floors)
        self.assertEqual(faint[0], None)
        self.assertIn("p is drawn too faint", faint[1])
        for alpha in (0, 1):
            got = text_contrast(shot, ink, text | {"color": [0, 0, 0, alpha]}, floors)
            self.assertEqual(got, (None, None))

    def test_a_recoloured_mark_ignores_paint_noise_876(self):
        def kept(shot):
            png = io.BytesIO()
            Image.fromarray(shot).save(png, "PNG")
            return maths.Frame.tiled([png.getvalue()], [[0, 0, 30, 20]])

        black, white = solid(40), solid(40)
        black[5, 10] = 40 + maths.PAINT_NOISE
        black[5, 11] = 40 + maths.PAINT_NOISE + 1
        shots = [kept(black), kept(white)]
        with (
            mock.patch.object(contrasts.sheets, "held_css"),
            mock.patch.object(contrasts, "shoot", side_effect=shots),
        ):
            mask = contrasts._recoloured(None, "{fill}{invert}", [])
        ink = maths.window(mask, [0, 0, 30, 20])
        self.assertEqual(np.argwhere(ink).tolist(), [[5, 11]])

    def test_a_shot_kept_in_regions_reads_as_the_whole_shot_there_842(self):
        whole = np.random.default_rng(842).integers(0, 256, (90, 60, 3), np.uint8)
        png = io.BytesIO()
        Image.fromarray(whole).save(png, "PNG")
        text, control = [10.4, 20.5, 30.6, 32.5], [40, 70, 58, 95]
        kept = maths.Frame.tiled(
            [png.getvalue()],
            [maths.text_region(text), maths.edge_region(control)],
        )
        self.assertEqual(kept.shape, whole.shape)
        for rect in (
            text,
            [6, 16, 35, 37],
            maths.reach(control),
            [100, 5, 120, 9],
        ):
            self.assertTrue(
                (maths.window(kept, rect) == maths.window(whole, rect)).all()
            )
        ink = maths.ink_layer(kept, kept, kept)
        self.assertEqual(ink.shape, (90, 60, 6))
        self.assertFalse(inked(maths.window(ink, text)).any())
        with self.assertRaises(LookupError):
            maths.window(kept, [0, 50, 10, 60])

    def test_a_shot_taken_in_tiles_reads_as_the_whole_shot_across_their_seams_845(
        self,
    ):
        whole = np.random.default_rng(845).integers(0, 256, (90, 60, 3), np.uint8)
        tiles = []
        for top, bottom in ((0, 30), (30, 61), (61, 90)):
            png = io.BytesIO()
            Image.fromarray(whole[top:bottom]).convert("RGBA").save(png, "PNG")
            tiles.append(png.getvalue())
        regions = [[5, 20, 40, 70], [0, 0, 60, 10], [50, 85, 60, 90]]
        kept = maths.Frame.tiled(tiles, regions)
        self.assertEqual(kept.shape, whole.shape)
        for rect in regions:
            self.assertTrue(
                (maths.window(kept, rect) == maths.window(whole, rect)).all()
            )

    def test_text_whose_page_holds_its_fill_cannot_be_measured(self):
        ink = np.ones((20, 40), dtype=bool)
        self.assertEqual(
            text_contrast(
                solid(255), ink, self.text([0, 0, 0]), FLOORS, held=[[30, 15, 50, 30]]
            ),
            (None, "p holds its own fill, which the check cannot take off"),
        )
        self.assertEqual(
            text_contrast(
                solid(255), ink, self.text([0, 0, 0]), FLOORS, held=[[40, 0, 60, 20]]
            ),
            (None, None),
        )

    def test_a_field_filled_in_tailwinds_gray_50_on_white_draws_its_edge(self):
        page = solid(255, 140, 100)
        shot = page.copy()
        shot[30:60, 30:110] = (0xF9, 0xFA, 0xFB)
        field = {"subject": "input", "rect": [30, 30, 110, 60]}
        box, ratio, _ = maths.control_edge(shot, [page], [field])
        self.assertIs(box, field)
        self.assertAlmostEqual(ratio, 1.045, places=3)

    def test_a_field_that_draws_nothing_on_a_gradient_draws_no_edge(self):
        column = np.linspace(255, 0xE5, 100).round().astype(np.uint8)
        shot = np.repeat(column[:, None, None], 140 * 3).reshape(100, 140, 3)
        field = {"subject": "input", "rect": [30, 30, 110, 70]}
        self.assertEqual(maths.control_edge(shot, [shot], [field]), (None, None, None))

    def test_a_control_that_draws_no_edge_anywhere_has_none_to_judge(self):
        field = {"subject": "select", "rect": [30, 30, 110, 60]}
        page = solid(255, 140, 100)
        self.assertEqual(maths.control_edge(page, [page], [field]), (None, None, None))


class Answers(unittest.TestCase):
    def judged(self, **faults):
        return {
            qid: answering.Judged(
                faults.get(qid.split(".")[1].replace("-", "_"), []), [], [], []
            )
            for qid, _ in answering.QUESTIONS
        }

    def test_a_fault_at_both_widths_is_one_finding_held_at_both(self):
        f = {"subject": "p.x", "detail": "d"}
        result = answering.answers(
            [
                ("desktop", self.judged(contrast=[f])),
                ("phone", self.judged(contrast=[f])),
            ]
        )
        self.assertEqual(result["vault.contrast"]["answer"], "fail")
        self.assertEqual(
            result["vault.contrast"]["faults"],
            [{"subject": "p.x", "detail": "d", "at": ["desktop", "phone"]}],
        )
        self.assertEqual(
            {r["answer"] for q, r in result.items() if q != "vault.contrast"}, {"pass"}
        )

    def test_a_fault_wins_over_cannot_measure_and_cannot_measure_over_pass(self):
        judged = self.judged(target_size=[{"subject": "b", "detail": "d"}])
        judged["vault.target-size"].unmeasured.append("why")
        judged["vault.contrast"].unmeasured.append("why")
        result = answering.answers([("phone", judged)])
        self.assertEqual(result["vault.target-size"]["answer"], "fail")
        self.assertEqual(result["vault.contrast"]["answer"], "cannot measure")
        self.assertEqual(
            result["vault.contrast"]["unmeasured"], [{"reason": "why", "at": ["phone"]}]
        )

    def test_an_exemption_at_both_widths_is_one_held_at_both_and_fails_nothing(self):
        e = {"subject": "div.brand", "detail": "d"}
        desktop, phone = self.judged(), self.judged()
        desktop["vault.contrast"].exempt.append(e)
        phone["vault.contrast"].exempt.append(e)
        result = answering.answers([("desktop", desktop), ("phone", phone)])
        self.assertEqual(result["vault.contrast"]["answer"], "pass")
        self.assertEqual(
            result["vault.contrast"]["exempt"],
            [{"subject": "div.brand", "detail": "d", "at": ["desktop", "phone"]}],
        )

    def test_two_findings_on_one_subject_at_one_width_join_and_the_first_widths_detail_stands(
        self,
    ):  # #315
        desktop, phone = self.judged(), self.judged()
        desktop["vault.menu-focus"].faults.extend(
            [
                {"subject": "b", "detail": "x"},
                {"subject": "b", "detail": "y"},
                {"subject": "b", "detail": "x"},
            ]
        )
        phone["vault.menu-focus"].faults.extend(
            [{"subject": "b", "detail": "x"}, {"subject": "b", "detail": "z"}]
        )
        result = answering.answers([("desktop", desktop), ("phone", phone)])
        self.assertEqual(
            result["vault.menu-focus"]["faults"],
            [{"subject": "b", "detail": "x; y", "at": ["desktop", "phone"]}],
        )

    def test_a_note_at_both_widths_is_one_held_at_both_and_changes_no_answer(self):
        desktop, phone = self.judged(), self.judged()
        desktop["vault.contrast"].notes.append("n")
        phone["vault.contrast"].notes.append("n")
        result = answering.answers([("desktop", desktop), ("phone", phone)])
        self.assertEqual(result["vault.contrast"]["answer"], "pass")
        self.assertEqual(
            result["vault.contrast"]["notes"],
            [{"note": "n", "at": ["desktop", "phone"]}],
        )


class GeneratedBoxes(unittest.TestCase):
    def devtools(self, pseudos, quads=(), fails=None):
        def send(method, params):
            if method == fails:
                from playwright.sync_api import Error

                raise Error("No node with given id found")
            if method == "Runtime.evaluate":
                return {
                    "result": {"objectId": "1"} if params["expression"] == "el" else {}
                }
            if method == "DOM.describeNode":
                return {
                    "node": {
                        "pseudoElements": [
                            {"pseudoType": p, "backendNodeId": 7} for p in pseudos
                        ]
                    }
                }
            if method == "DOM.getBoxModel":
                return {"model": {"border": list(quads[0])}}
            return {"quads": [list(q) for q in quads]}

        return send

    def test_each_line_of_a_pseudo_element_is_a_box_round_its_quad(self):
        send = self.devtools(
            ["before", "after"],
            [(10, 5, 50, 6, 49, 20, 9, 19), (0, 30, 20, 30, 20, 44, 0, 44)],
        )
        self.assertEqual(
            boxes.generated_boxes(send, [("el", "after")]),
            [[[9, 5, 50, 20], [0, 30, 20, 44]]],
        )

    def test_a_pseudo_element_the_browser_lists_none_of_or_no_quads_for_draws_nothing(
        self,
    ):
        self.assertEqual(
            boxes.generated_boxes(self.devtools(["after"]), [("el", "before")]), [[]]
        )
        self.assertEqual(
            boxes.generated_boxes(self.devtools(["before"]), [("el", "before")]), [[]]
        )

    def test_a_box_devtools_refuses_cannot_be_found(self):
        for method in ("Runtime.evaluate", "DOM.describeNode", "DOM.getContentQuads"):
            send = self.devtools(["before"], [(0, 0, 9, 0, 9, 9, 0, 9)], fails=method)
            self.assertEqual(
                boxes.generated_boxes(send, [("el", "before")]), [None], method
            )

    def test_a_border_box_is_the_box_models_border_quad(self):
        send = self.devtools(["before"], [(1, 2, 9, 2, 9, 8, 1, 8)])
        self.assertEqual(
            boxes.generated_boxes(send, [("el", "before")], border=True),
            [[[1, 2, 9, 8]]],
        )
        refused = self.devtools(["before"], fails="DOM.getBoxModel")
        self.assertEqual(
            boxes.generated_boxes(refused, [("el", "before")], border=True), [None]
        )

    def test_an_expression_that_names_no_element_cannot_be_found(self):
        send = self.devtools(["before"], [(0, 0, 9, 0, 9, 9, 0, 9)])
        self.assertEqual(boxes.generated_boxes(send, [("nothing", "before")]), [None])


class CarouselWatch(unittest.TestCase):
    def test_a_carousel_is_timed_in_the_page_whatever_its_shots_show_315(self):
        from playwright.sync_api import sync_playwright

        keys = siblings.load(SCRIPTS, "access-keys.py")
        same = np.zeros((4, 4, 3), int)
        shot, keys._shot = keys._shot, lambda page, handle, in_window: same
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                try:
                    page = browser.new_page()
                    page.goto(
                        pathlib.Path(FIXTURES, "keyboard-tier01-spin.html")
                        .resolve()
                        .as_uri()
                    )
                    on, held = (
                        page.query_selector("#spin-on"),
                        page.query_selector("#spin-held"),
                    )
                    self.assertIsNotNone(keys.change(page, on, 2000))
                    held.query_selector("button.pause").focus()
                    page.wait_for_timeout(100)
                    self.assertIsNone(keys.change(page, held, 1500))
                    count = iter(range(10**6))
                    keys._shot = lambda page, handle, in_window: np.full(
                        (4, 4, 3), next(count) % 2 * 99
                    )
                    self.assertIsInstance(keys._span(page, on), float)
                finally:
                    browser.close()
        finally:
            keys._shot = shot


class WallClockUnits(unittest.TestCase):
    def test_the_wall_clock_reads_and_waits_in_milliseconds_and_never_a_negative_wait_732(
        self,
    ):
        waits = []
        page = types.SimpleNamespace(wait_for_timeout=waits.append)
        before = time.monotonic() * 1000
        read = prelude.WALL.now(page)
        self.assertLessEqual(before, read)
        self.assertLessEqual(read, time.monotonic() * 1000)
        prelude.WALL.wait(page, 250)
        prelude.WALL.wait(page, -40)
        self.assertEqual(waits, [250, 0])
        self.assertIs(prelude.clock(types.SimpleNamespace()), prelude.WALL)


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def now(self, page):
        return self.t

    def wait(self, page, ms):
        page.waits.append(ms)
        self.t += max(0, ms)


class FakePage:
    def __init__(self, clock):
        self.context = types.SimpleNamespace(access_clock=clock)
        self.loads, self.shots, self.waits = 0, 0, []

    def goto(self, url, wait_until):
        self.loads += 1

    def evaluate(self, js):
        pass

    def screenshot(self, full_page, clip):
        self.shots += 1
        return shot_png(self.shots)


def shot_png(n):
    out = io.BytesIO()
    Image.new("RGB", (1, 1), (n, 0, 0)).save(out, "PNG")
    return out.getvalue()


def shot_number(png):
    return int(np.asarray(Image.open(io.BytesIO(png)))[0, 0, 0])


class DrawnWatchBeside(unittest.TestCase):  # #694
    def watched(self, pause_load_ms):
        access = siblings.load(SCRIPTS, "check-access.py")
        clock = FakeClock()
        drawn, pause = FakePage(clock), FakePage(clock)
        watch = access.DrawnWatch(drawn, "page")
        watch.start()
        clock.t += pause_load_ms
        read_at = clock.t + access.WATCH_MS
        got = watch.beside(pause, lambda: clock.t)
        return access, drawn, watch, got, read_at

    def test_a_drawn_watch_on_time_ends_watch_ms_after_its_shot_and_the_read_keeps_its_own_second(
        self,
    ):
        access, drawn, watch, got, read_at = self.watched(400)
        self.assertAlmostEqual(got, read_at)
        self.assertEqual(
            (drawn.loads, shot_number(*watch.before), shot_number(*watch.after)),
            (1, 1, 2),
        )
        self.assertAlmostEqual(drawn.waits[-1], access.WATCH_MS - 400)

    def test_a_drawn_watch_the_pause_load_overran_reloads_after_the_read_and_watches_its_first_second_again(
        self,
    ):
        access, drawn, watch, got, read_at = self.watched(1500)
        self.assertAlmostEqual(got, read_at)
        self.assertEqual(
            (drawn.loads, shot_number(*watch.before), shot_number(*watch.after)),
            (2, 2, 3),
        )
        self.assertAlmostEqual(drawn.waits[-1], access.WATCH_MS)


class Browsed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()


def fixture_page(name, **query):
    return pathlib.Path(FIXTURES, name).resolve().as_uri() + (
        f"?{urllib.parse.urlencode(query)}" if query else ""
    )


class Read:
    def __init__(
        self,
        fixture,
        *,
        watch_ms=None,
        init=None,
        carousels=(),
        motion=False,
        wall=False,
        **query,
    ):
        if motion and watch_ms is not None:
            raise ValueError("watch_ms reaches pause_answer only, not motion_answers")
        self.url = fixture_page(fixture, **query)
        self.watch_ms, self.init, self.carousels, self.motion, self.wall = (
            watch_ms,
            init,
            list(carousels),
            motion,
            wall,
        )
        self.future, self.frames_late_ms = None, []

    def answer(self):
        return self.future.result()

    def run(self):
        from playwright.sync_api import sync_playwright

        access = siblings.load(SCRIPTS, "check-access.py")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                context = browser.new_context()
                if not (self.motion or self.wall):
                    prelude.CLOCK.install(context)
                if self.init:
                    context.expose_function(
                        "__frameLate", lambda ms: self.frames_late_ms.append(ms)
                    )
                    context.add_init_script(self.init)
                if self.motion:
                    return access.motion_answers(
                        context, self.url, self.carousels, mouse=False
                    )
                return access.pause_answer(
                    context,
                    self.url,
                    self.carousels,
                    [],
                    watch_ms=access.WATCH_MS
                    if self.watch_ms is None
                    else self.watch_ms,
                )
            finally:
                browser.close()


def reading(*reads):
    READS.extend(reads)

    def wrap(test):
        @functools.wraps(test)
        def case(self):
            return test(self, *reads)

        return case

    return wrap


class LateMotionRead(unittest.TestCase):
    @reading(Read("ended.html", watch_ms=10_000))
    def test_a_long_animation_that_ended_before_the_read_cannot_be_measured_368_paired_with_a_looping_and_a_long_animation_whose_pause_button_does_not_stop_them_fail(
        self, read
    ):
        faults, unmeasured = read.answer()
        self.assertEqual(faults, [])
        ended = "runs 6.0 s from the page's load and ended before a control could be tried on it"
        self.assertEqual(
            unmeasured, [f'div.slide "slide" {ended}', f'p.intro "slide" {ended}']
        )

    @reading(Read("ended-tried.html", watch_ms=1000))
    def test_a_long_animation_that_ends_while_its_controls_are_tried_cannot_be_measured(
        self, read
    ):
        faults, unmeasured = read.answer()
        self.assertEqual(faults, [])
        self.assertEqual(
            unmeasured,
            [
                'div.slide "slide" runs 60.0 s from the page\'s load and ended while the controls named for pausing it were tried'
            ],
        )


class PageContrast(Browsed):
    def test_the_pages_contrast_is_colour_spaces_on_every_pair(self):
        greys = [[v] * 3 for v in (0, 10, 11, 0x76, 0x77, 128, 255)]
        primaries = [[255, 0, 0], [0, 255, 0], [0, 0, 255]]
        pairs = [(a, b) for a in greys + primaries for b in greys + primaries]
        pairs += [
            ([10] * 3, [11] * 3),
            ([0x76] * 3, [0x77] * 3),
            ([200, 10, 10], [200, 10, 11]),
        ]
        page = self.browser.new_page()
        try:
            got = page.evaluate(
                "(pairs) => {"
                + prelude.page_js("return pairs.map(([a, b]) => contrast(a, b));")
                + "}",
                pairs,
            )
        finally:
            page.close()
        for ratio, (a, b) in zip(got, pairs, strict=True):
            self.assertAlmostEqual(
                ratio, colour_space.contrast(a, b), places=9, msg=(a, b)
            )


class Hold(unittest.TestCase):
    def test_a_timed_span_sets_the_hold_and_anything_else_takes_rotate_ms_545(self):
        access = siblings.load(SCRIPTS, "check-access.py")
        slack, rotate = access.keys.STILL_SLACK_MS, access.keys.ROTATE_MS
        for span, want in (
            (3000.0, 3000 + slack),
            ("never holds still", rotate + slack),
            (None, rotate + slack),
        ):
            with self.subTest(span=span):
                self.assertEqual(access.hold_ms(span), want)


class SpanOf(unittest.TestCase):
    def test_a_span_is_read_only_where_its_subject_matches_the_carousel_at_its_index(
        self,
    ):
        access = siblings.load(SCRIPTS, "check-access.py")
        spans = [access.keys.Span("main > div.slides", 2000.0)]
        for n, subject, want in (
            (0, "main > div.slides", 2000.0),
            (0, "main > div.other", None),
            (1, "main > div.slides", None),
        ):
            with self.subTest(n=n, subject=subject):
                self.assertEqual(access.span_of(spans, n, subject), want)


class PhasedReading(unittest.TestCase):  # #685
    TEXT = {
        "subject": "p",
        "why": None,
        "color": [34, 34, 34, 1.0],
        "size": 16,
        "weight": 400,
        "rects": [[0, 0, 40, 20]],
    }
    INK = layer_of(np.ones((20, 40), dtype=bool))
    FILLED = [[30, 15, 50, 30]]

    def read(self, *phased):
        return maths.phase_reading(
            self.TEXT,
            [
                maths.PhaseShot(phase, (solid(g), self.INK), held)
                for phase, g, held in phased
            ],
            FLOORS,
        )

    def test_the_worst_phase_is_the_figure_and_a_fault_names_its_phase(self):
        fault, why, worst = self.read((0, 255, ()), (0.5, 51, ()))
        self.assertEqual(
            fault,
            "is 1.26:1 against #333333 behind it; 4.5:1 needed (#222222 text, 16 px), with the page's "
            "endless animations held 50% of the way through each loop",
        )
        self.assertIsNone(why)
        self.assertAlmostEqual(worst, 1.26, places=2)

    def test_a_text_unmeasured_at_one_phase_and_read_at_another_is_read_not_unmeasured(
        self,
    ):
        fault, why, worst = self.read((0, 51, self.FILLED), (0.25, 255, ()))
        self.assertEqual((fault, why), (None, None))
        self.assertGreater(worst, 15)

    def test_a_text_unmeasured_at_every_phase_keeps_its_reason(self):
        self.assertEqual(
            self.read((0, 51, self.FILLED), (0.25, 255, self.FILLED)),
            (None, "p holds its own fill, which the check cannot take off", None),
        )

    def test_a_page_that_changes_size_between_one_phases_shots_gets_the_size_note(self):
        access = siblings.load(SCRIPTS, "check-access.py")
        flat = np.zeros((4, 4, 3), np.uint8)
        still = access.Shots(flat, None, (), [(4, 4)] * 3, [], flat, None)
        grew = still._replace(sizes=[(4, 4), (6, 4), (6, 4)])
        got = {
            "texts": [],
            "focused": [],
            "controls": [],
            "targetFaults": [],
            "unread": [],
            "linkFaults": [],
            "aside": [],
            "unreached": [],
        }
        for phased, notes in (([(0, still)], 0), ([(0, still), (0.5, grew)], 1)):
            with self.subTest(phases=len(phased)):
                out, _ = access.judge({**got, "phased": phased}, still, {}, TABLE)
                self.assertEqual(len(out["vault.contrast"].notes), notes)


def judged_page(browser, fixture, logotype):
    access = siblings.load(SCRIPTS, "check-access.py")
    page = browser.new_page()
    page.goto(fixture_page(fixture))
    got, shots = access.read_texts(page, logotype)
    out, _ = access.judge(got, shots, {}, TABLE)
    thin = contrasts.thin_notes(page, contrasts.reading_table(TABLE), (got, shots))
    accents = siblings.load(SCRIPTS, "access-schemes.py").text_accents(
        got, got["phased"] or [(None, shots)], TABLE
    )
    return page, out, accents, thin


class ScrolledContrast(Browsed):  # #1083
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        page, cls.out, cls.accents, cls.thin = judged_page(
            cls.browser, "contrast-scrolled-text.html", [".brand"]
        )
        cls.scrolled = page.evaluate(
            "() => [...document.querySelectorAll('.box')].map((e) => e.scrollLeft)"
        )
        page.close()

    def named(self, found):
        return sorted(f["subject"].split(" > ")[-1] for f in found)

    def test_faint_text_off_to_the_side_is_scrolled_in_and_faulted(self):
        self.assertEqual(
            self.named(self.out["vault.contrast"].faults),
            [
                "div#noted::before",
                "input#far-hint placeholder",
                "p#back-faint",
                "p#far-faint",
                "p#mixed",
            ],
        )

    def test_the_scheme_and_thin_face_readings_take_text_off_to_the_side(self):
        self.assertIn("p#far-dark", {s.split(" > ")[-1] for s in self.accents})
        self.assertEqual(
            [n.split(", ")[0].split(" > ")[-1] for n in self.thin], ["p#far-thin"]
        )

    def test_a_control_edge_off_to_the_side_is_read(self):
        found = self.out["vault.control-edges"]
        self.assertEqual(
            self.named(found.faults),
            ["input#far-pale", "input#slide-pale", "input#snap-pale"],
        )

    def test_what_no_scroll_shows_is_reported(self):
        self.assertEqual(
            [w.split(" > ")[-1] for w in self.out["vault.contrast"].unmeasured],
            [
                f"p#stuck {offview.UNREACHED}",
                f"div.tagged::before {offview.UNREACHED}",
            ],
        )
        self.assertEqual(
            [w.split(" > ")[-1] for w in self.out["vault.control-edges"].unmeasured],
            [f"input#stuck-field {offview.UNREACHED}"],
        )

    def test_a_logotype_no_scroll_shows_is_exempt(self):
        self.assertEqual(
            self.named(self.out["vault.contrast"].exempt), ["p#stuck-logo"]
        )

    def test_each_box_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0] * 16)


class ScrolledDownContrast(Browsed):  # #1084
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        access = siblings.load(SCRIPTS, "check-access.py")
        page = cls.browser.new_page()
        page.goto(fixture_page("contrast-scrolled-down-text.html"))
        got, shots = access.read_texts(page, [])
        cls.out, _ = access.judge(got, shots, {}, TABLE)
        cls.scrolled = page.evaluate(
            "() => [...document.querySelectorAll('.box')].map((e) => e.scrollTop)"
        )
        page.close()

    def faulted(self, question):
        found = self.out[question]
        self.assertEqual(found.unmeasured, [])
        return sorted(f["subject"].split(" > ")[-1] for f in found.faults)

    def test_faint_text_and_a_pale_edge_below_the_fold_are_faulted(self):
        self.assertEqual(
            self.faulted("vault.contrast"),
            [
                "div#noted::before",
                "p#behind-bar",
                "p#clear-again",
                "p#clear-of-bar",
                "p#low-faint",
                "p#straddling",
                "span#tenth",
            ],
        )
        self.assertEqual(
            self.faulted("vault.control-edges"),
            ["input#field-behind-bar", "input#low-pale"],
        )

    def test_each_box_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0] * 7)


class ScrolledBodyContrast(Browsed):  # #1100
    def read_and_scrolled_back(self, name, *questions):
        page, out, _, _ = judged_page(self.browser, name, [])
        scrolled = page.evaluate("() => document.body.scrollTop")
        page.close()
        self.assertEqual(
            [out[q].unmeasured for q in questions], [[] for _ in questions]
        )
        self.assertEqual(scrolled, 0)
        return [
            sorted(f["subject"].split(" > ")[-1] for f in out[q].faults)
            for q in questions
        ]

    def test_faint_text_and_a_pale_edge_below_the_fold_of_a_scrolling_body_are_faulted(
        self,
    ):
        self.assertEqual(
            self.read_and_scrolled_back(
                "contrast-tier01-scrolled-body.html",
                "vault.contrast",
                "vault.control-edges",
            ),
            [
                ["p#low-faint", "p#outside-body", "span#faint-words"],
                ["input#low-pale"],
            ],
        )

    def test_text_past_a_body_that_does_not_clip_it_is_faulted(self):
        for name in (
            "contrast-viewport-body.html",
            "contrast-one-axis-body.html",
            "contrast-one-axis-side-body.html",
            "contrast-scroll-state-body.html",
        ):
            with self.subTest(name):
                self.assertEqual(
                    self.read_and_scrolled_back(name, "vault.contrast"),
                    [["p#past-body"]],
                )

    def test_text_below_the_fold_of_a_body_that_keeps_its_own_overflow_is_faulted(
        self,
    ):
        for name in (
            "contrast-contained-body.html",
            "contrast-content-visibility-body.html",
            "contrast-clipped-across-body.html",
        ):
            with self.subTest(name):
                self.assertEqual(
                    self.read_and_scrolled_back(name, "vault.contrast"),
                    [["p#past-body"]],
                )

    def test_faint_text_in_screen_high_sections_of_a_scrolling_body_is_faulted(self):
        for name in ("contrast-vh-body.html", "contrast-sideways-body.html"):
            with self.subTest(name):
                self.assertEqual(
                    self.read_and_scrolled_back(name, "vault.contrast"), [["p#second"]]
                )

    def test_only_a_part_off_its_slide_is_out_of_view_in_a_carousel(self):
        prelude = siblings.load(SCRIPTS, "access-page.py")
        for name in ("keyboard-carousel-body.html", "keyboard-carousel-wrapped.html"):
            with self.subTest(name):
                page = self.browser.new_page()
                page.goto(fixture_page(name))
                page.evaluate(prelude.labelled_js(keys.MARK_JS), ["#car"])
                unseen = page.evaluate(
                    "() => [...window.__keys.carousels[0].unseen].map((e) => e.hash)"
                )
                page.close()
                self.assertEqual(unseen, ["#b"])


class ScrolledBodyExtent(Browsed):  # #1113
    def test_a_link_shown_on_focus_and_words_under_a_bar_are_read_below_a_scrolling_fold(
        self,
    ):
        page, out, _, _ = judged_page(self.browser, "scrolled-body-resting.html", [])
        scrolled = page.evaluate("() => document.body.scrollTop")
        page.close()
        contrast = out["vault.contrast"]
        self.assertEqual(
            [f["subject"].split(" > ")[-1] for f in contrast.faults], ["a#away"]
        )
        self.assertEqual(
            [u.split(" ")[0].split(">")[-1] for u in contrast.unmeasured], ["p#stuck"]
        )
        self.assertEqual(scrolled, 0)


class Boxfuls(Browsed):  # #1090
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        page, cls.out, cls.accents, cls.thin = judged_page(
            cls.browser, "contrast-boxfuls.html", []
        )
        cls.scrolled = page.evaluate(
            "() => [...document.querySelectorAll('.box')].map((e) => e.scrollLeft || e.scrollTop)"
        )
        page.close()

    def test_text_that_turns_unreadable_past_its_boxs_first_width_is_faulted_once(self):
        self.assertEqual(
            sorted(
                f["subject"].split(" > ")[-1] for f in self.out["vault.contrast"].faults
            ),
            [
                "div#made::before",
                "div#own",
                "input#field",
                "p#back-line",
                "p#cut-off",
                "p#long-line",
                "p#tall",
                "p#under-bar",
                "textarea#area",
            ],
        )

    def test_the_scheme_and_thin_face_readings_take_each_element_once(self):
        self.assertEqual({len(found) for found in self.accents.values()}, {1})
        self.assertEqual(
            [n.split(", ")[0].split(" > ")[-1] for n in self.thin], ["p#long-thin"]
        )

    def test_a_boxful_no_scroll_shows_is_reported(self):
        self.assertEqual(
            [w.split(" > ")[-1] for w in self.out["vault.contrast"].unmeasured],
            [f"span#held {offview.PARTLY_REACHED}"],
        )

    def test_each_box_is_scrolled_back(self):
        self.assertEqual(self.scrolled, [0] * 12)


class EdgeBoxfuls(Browsed):  # #1106
    def test_an_edge_that_turns_faint_past_its_boxs_first_width_is_faulted_once(self):
        page, out, _, _ = judged_page(self.browser, "edge-boxfuls.html", [])
        page.close()
        found = out["vault.control-edges"]
        self.assertEqual(
            [w.split(" > ")[-1] for w in found.unmeasured],
            [f"input#held {offview.PARTLY_REACHED}"],
        )
        self.assertEqual(
            sorted(f["subject"].split(" > ")[-1] for f in found.faults),
            ["input#far", "input#held-in", "input#vanishes", "textarea#low"],
        )


class HeldPhases(Browsed):  # #772
    LOOPS = """
() => {
  const el = document.body.appendChild(document.createElement('div'));
  for (const direction of ['normal', 'reverse', 'alternate', 'alternate-reverse'])
    el.animate([{ opacity: 1 }, { opacity: 0, offset: 0.35 }, { opacity: 1 }],
      { duration: 2000, delay: -500, iterationStart: 0.3, iterations: Infinity, direction });
  el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 2000, iterations: Infinity, easing: 'ease-in' });
  el.animate([{ transform: 'none' }, { transform: 'scale(2)', offset: 0.6 }, { transform: 'none' }],
    { duration: 2000, iterations: Infinity });
}
"""
    READ = "() => document.getAnimations().map((a) => [a.effect.getComputedTiming().progress, a.playbackRate, a.playState, a.effect.getTiming().easing])"

    def test_each_loop_is_held_at_each_phase_and_each_colour_keyframe_of_its_own_progress_whatever_its_direction_or_easing_then_let_go(
        self,
    ):
        page = self.browser.new_page()
        try:
            page.set_content("<body></body>")
            page.evaluate(self.LOOPS)
            easings = [e for *_, e in page.evaluate(self.READ)]
            seen = []
            for phase in prelude.held_phases(page):
                seen.append(phase)
                for progress, rate, _, _ in page.evaluate(self.READ):
                    self.assertEqual(rate, 0)
                    self.assertAlmostEqual(progress % 1, phase, places=6)
            self.assertEqual(seen, [0, 0.25, 0.35, 0.5, 0.75])
            after = page.evaluate(self.READ)
            self.assertEqual({(r, s) for _, r, s, _ in after}, {(1, "running")})
            self.assertEqual([e for *_, e in after], easings)
        finally:
            page.close()


class TimedChange(unittest.TestCase):  # #545
    CHANGING = "changes what it shows more than 5 s after the page's load, and no control on the page is named for pausing, stopping or hiding it"
    UNDECLARED = f"main > div.slides {CHANGING}; no carousel was declared, so whether the change shows cannot be told"
    DECLARED_TURNS = ("class", "text", "hidden", "scroll")

    @reading(
        *(
            Read("carousel.html", carousels=[".slides"], turn_by=turn_by)
            for turn_by in DECLARED_TURNS
        )
    )
    def test_a_declared_carousel_with_no_pause_control_fails_naming_it_and_that_no_control_pauses_it(
        self, *reads
    ):
        for turn_by, read in zip(self.DECLARED_TURNS, reads, strict=True):
            with self.subTest(turn_by=turn_by):
                self.assertEqual(
                    read.answer(),
                    ([{"subject": "main > div.slides", "detail": self.CHANGING}], []),
                )

    UNDECLARED_TURNS = ("class", "text")

    @reading(*(Read("carousel.html", turn_by=turn_by) for turn_by in UNDECLARED_TURNS))
    def test_an_undeclared_carousel_with_no_pause_control_cannot_be_measured(
        self, *reads
    ):
        for turn_by, read in zip(self.UNDECLARED_TURNS, reads, strict=True):
            with self.subTest(turn_by=turn_by):
                self.assertEqual(read.answer(), ([], [self.UNDECLARED]))

    @reading(
        Read(
            "carousel.html",
            carousels=[".slides", "main > div"],
            every_ms=prelude.LONG_MS + 3 * keys.ROTATE_MS,  # guess, #154
        )
    )
    def test_a_declared_carousel_slower_than_the_watch_cannot_be_measured_naming_its_own_watch_154(
        self, read
    ):
        long_s, rotate_s = prelude.LONG_MS / 1000, keys.ROTATE_MS / 1000
        faults, unmeasured = read.answer()
        self.assertEqual(faults, [])
        held = re.compile(
            r"main > div\.slides held still from ([\d.]+) s to ([\d.]+) s after the page's load, its pixels "
            r"watched from ([\d.]+) s, while the page still ran a timer, so a slower rotation cannot be ruled out"
        )
        matches = [held.fullmatch(u) for u in unmeasured]
        self.assertTrue(all(matches), unmeasured)
        windows = [tuple(map(float, m.groups())) for m in matches]
        self.assertEqual(len(windows), 2, unmeasured)
        for start, end, read in windows:
            self.assertEqual((start, end), (long_s, long_s + rotate_s))  # #642
            self.assertTrue(start <= read < end, windows)

    UNSEEN = (
        "the page still ran a timer that did not run in the 6 s watched past 5 s from its load, and {}, "
        "so a slower change cannot be ruled out"
    )
    NO_CONTROL = "no control on the page is named for pausing, stopping or hiding it"
    SLOW_MS = 2 * (5000 + keys.ROTATE_MS)

    @reading(Read("carousel.html", every_ms=SLOW_MS))
    def test_an_undeclared_carousel_slower_than_the_watch_cannot_be_measured_for_its_unseen_timer(  # #611
        self, read
    ):
        self.assertEqual(read.answer(), ([], [self.UNSEEN.format(self.NO_CONTROL)]))

    @reading(Read("entrance.html", idle_timeout_ms=SLOW_MS))
    def test_a_timeout_set_for_longer_than_the_watch_cannot_be_measured(  # #611
        self, read
    ):
        self.assertEqual(read.answer(), ([], [self.UNSEEN.format(self.NO_CONTROL)]))

    @reading(Read("carousel.html", every_ms=SLOW_MS, pause="stops"))
    def test_an_undeclared_carousel_slower_than_the_watch_passes_where_a_pause_button_clears_its_timer(  # #611
        self, read
    ):
        self.assertEqual(read.answer(), ([], []))

    @reading(Read("carousel.html", every_ms=SLOW_MS, pause="restarts"))
    def test_a_pause_button_that_restarts_the_slow_timer_does_not_count_as_clearing_it(  # #611
        self, read
    ):
        self.assertEqual(
            read.answer(),
            (
                [],
                [
                    self.UNSEEN.format(
                        "none of the 1 control(s) named for pausing it stops it, clicked"
                    )
                ],
            ),
        )

    STOPPED_CAROUSELS = ([".slides"], [])

    @reading(
        *(
            Read("carousel.html", carousels=carousels, pause="stops")
            for carousels in STOPPED_CAROUSELS
        )
    )
    def test_a_carousel_a_pause_button_stops_passes_declared_or_not(self, *reads):
        for carousels, read in zip(self.STOPPED_CAROUSELS, reads, strict=True):
            with self.subTest(carousels=carousels):
                self.assertEqual(read.answer(), ([], []))

    ENTRANCE_QUERIES = ({}, {"rearming_timeout": 1})

    @reading(*(Read("entrance.html", **query) for query in ENTRANCE_QUERIES))
    def test_an_entrance_that_ends_within_5_s_beside_a_running_interval_passes(
        self, *reads
    ):
        for query, read in zip(self.ENTRANCE_QUERIES, reads, strict=True):
            with self.subTest(query=query):
                self.assertEqual(read.answer(), ([], []))

    CHANGING_TRIED = "changes what it shows more than 5 s after the page's load, and none of the 1 control(s) named for pausing it stops it, clicked"
    RESUMING = {"every_ms": keys.ROTATE_MS // 3, "pause": "resumes"}

    @reading(
        Read("carousel.html", carousels=[".slides"], motion=True, **RESUMING),
        Read("carousel.html", carousels=[".slides"], **RESUMING),
    )
    def test_vault_pause_holds_a_declared_carousel_for_the_span_vault_carousel_focus_timed(
        self, motion, pause
    ):
        access = siblings.load(SCRIPTS, "check-access.py")
        self.assertLess(
            2 * self.RESUMING["every_ms"],
            access.hold_ms(None),
            "the fixture's resume outlasts the default hold",
        )
        _, judged = motion.answer()
        self.assertEqual((judged.faults, judged.unmeasured), ([], []))
        self.assertEqual(
            pause.answer(),
            ([{"subject": "main > div.slides", "detail": self.CHANGING_TRIED}], []),
        )

    @reading(
        Read("carousel.html", carousels=[".slides"], pause="restarts", hover_pauses=1)
    )
    def test_a_carousel_that_holds_under_the_pointer_is_judged_with_the_pointer_off_it(
        self, read
    ):
        self.assertEqual(
            read.answer(),
            ([{"subject": "main > div.slides", "detail": self.CHANGING_TRIED}], []),
        )


class WalkStart(Browsed):  # #881
    THREE_BUTTONS = "<button id=ok style='outline: none'>OK</button><button>No</button><button>More</button>"

    def walked(self, change, fixture="skip-away-elsewhere.html", click="h1"):
        access = siblings.load(SCRIPTS, "check-access.py")
        page = self.browser.new_page()
        self.addCleanup(page.close)
        page.add_init_script(access.LISTEN_JS)
        page.goto(fixture_page(fixture))
        page.evaluate(change, self.THREE_BUTTONS)
        if click:
            page.click(click)
        answers = access.tab_walk(page, [], [])
        return page, {
            "unmeasured": answers["vault.focus"].unmeasured,
            **{
                q.removeprefix("vault."): [f["subject"] for f in answers[q].faults]
                for q in ("vault.skip-link", "vault.visual-order", "vault.focus")
            },
        }

    def test_the_tab_walk_starts_at_the_skip_link_after_a_click_below_it(self):
        for body in (
            "() => {}",
            "() => { document.body.tabIndex = 0; }",
            "() => { document.body.style.display = 'contents'; }",
        ):
            with self.subTest(body):
                self.assertEqual(
                    self.walked(body)[1],
                    {
                        "unmeasured": [],
                        "skip-link": ["a.skip"],
                        "visual-order": [],
                        "focus": [],
                    },
                )

    def test_the_tab_walk_starts_at_a_positive_tabindex_last_in_the_source(self):
        _, faults = self.walked(
            "() => document.body.insertAdjacentHTML('beforeend', '<button id=late tabindex=1>Late</button>')"
        )
        self.assertEqual(faults["skip-link"], ["button#late"])
        self.assertEqual(faults["visual-order"], ["button#late"])

    def test_the_tab_walk_starts_at_the_first_stop_of_an_open_dialog(self):
        trap = "document.addEventListener('focusin', (e) => { if (!box.contains(e.target)) %s.focus(); });"
        for name, tag, opened, own in (
            ("native", "dialog", "document.body.append(box); box.showModal();", None),
            (
                "native in a shadow root",
                "dialog",
                "const host = document.createElement('x-box'); host.attachShadow({ mode: 'open' }).append(box); "
                "document.body.append(host); box.showModal();",
                None,
            ),
            (
                "scripted, to its first button",
                "div",
                "document.body.append(box); " + trap % "box.firstChild",
                None,
            ),
            (
                "scripted, to its box",
                "div",
                "document.body.append(box); box.tabIndex = -1; box.style.outline = 'none'; "
                + trap % "box",
                "-1",
            ),
        ):
            with self.subTest(name):
                page, faults = self.walked(
                    "(buttons) => { const box = window.box = document.createElement('%s'); box.innerHTML = buttons; %s }"
                    % (tag, opened),
                    click=None,
                )
                [first] = faults["skip-link"]
                self.assertIn("button#ok", first)
                self.assertIn(first, faults["focus"])
                self.assertEqual(
                    page.evaluate(
                        "() => [document.documentElement, box].map((el) => el.getAttribute('tabindex'))"
                    ),
                    [None, own],
                )

    def test_the_first_tab_reaches_a_keydown_listener_on_the_body(self):
        _, faults = self.walked(
            "() => { document.head.insertAdjacentHTML('beforeend', '<style>.skip { top: 8px } body:not(.keys) :focus { outline: none }</style>'); "
            "document.body.addEventListener('keydown', () => document.body.classList.add('keys')); }"
        )
        self.assertEqual(faults["focus"], [])

    def test_a_page_with_no_tab_stop_is_walked_to_its_end(self):
        _, faults = self.walked(
            "() => { for (const a of document.querySelectorAll('a')) a.remove(); }"
        )
        self.assertEqual(
            faults,
            {"unmeasured": [], "skip-link": [], "visual-order": [], "focus": []},
        )

    def test_the_walk_back_is_judged_where_the_body_takes_focus(self):
        _, faults = self.walked(
            "() => { document.body.tabIndex = 0; }", "focus.html", click=None
        )
        self.assertIn("a.hours:nth-of-type(3)", faults["focus"])

    def test_the_walk_gives_the_page_its_own_tabindex_back(self):
        for had in (None, "0"):
            with self.subTest(had):
                page, _ = self.walked(
                    "() => {}"
                    if had is None
                    else "() => { document.documentElement.tabIndex = 0; }"
                )
                self.assertEqual(page.locator("html").get_attribute("tabindex"), had)


class LateTimerRead(Browsed):  # #730
    # guess, #730: a watch ending 1 ms after load, and a timeout past it
    WATCH = (0, 1)
    PAST_WATCH_MS = 50

    def unseen(self, ms):
        access = siblings.load(SCRIPTS, "check-access.py")
        page = self.browser.new_page()
        self.addCleanup(page.close)
        for script in (access.page_reading.COLLECTOR_JS, access.TIMERS_JS):
            page.add_init_script(script)
        page.goto(
            f"data:text/html,<script>setTimeout(() => {{ window.done = 1; }}, {ms});</script>"
        )
        page.wait_for_function("() => window.done")
        return page.evaluate(access.UNSEEN_JS, list(self.WATCH))["timeouts"]

    def test_a_timeout_longer_than_the_watch_that_fired_before_a_late_read_is_unseen(
        self,
    ):
        self.assertEqual(len(self.unseen(self.PAST_WATCH_MS)), 1)

    def test_a_timeout_within_the_watch_that_fired_before_the_read_is_not_unseen_paired_with_test_a_timeout_longer_than_the_watch_that_fired_before_a_late_read_is_unseen(
        self,
    ):
        self.assertEqual(self.unseen(0), [])


class PauseClick(Browsed):
    def test_a_clean_page_passes_when_every_actionability_wait_outruns_its_budget_536(
        self,
    ):
        from playwright.sync_api import ElementHandle, TimeoutError

        access = siblings.load(SCRIPTS, "check-access.py")
        click = ElementHandle.click

        def actionability_wait_times_out(handle, *args, force=False, **kwargs):
            if not force:
                raise TimeoutError("stand-in: the actionability wait outran its budget")
            return click(handle, *args, force=force, **kwargs)

        ElementHandle.click = actionability_wait_times_out
        context = self.browser.new_context()
        try:
            self.assertEqual(
                access.pause_answer(context, fixture_page("clean.html"), [], []),
                ([], []),
            )
        finally:
            context.close()
            ElementHandle.click = click

    LATE_MS = 300  # guess, #536
    LATE_FRAMES = f"""
    const frame = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (step) => {{
      const asked = performance.now();
      return frame(() => setTimeout(() => frame((t) => {{
        window.__frameLate(performance.now() - asked);
        step(t);
      }}), {LATE_MS}));
    }};
    """

    @reading(Read("clean.html", init=LATE_FRAMES))
    def test_a_clean_page_passes_when_each_frame_comes_late(self, read):
        self.assertEqual(read.answer(), ([], []))
        self.assertTrue(read.frames_late_ms, "no frame came late")
        self.assertGreaterEqual(min(read.frames_late_ms), self.LATE_MS)  # #695

    @reading(Read("settling.html"))
    def test_a_control_that_shifts_once_as_it_is_scrolled_to_is_clicked(self, read):
        self.assertEqual(read.answer(), ([], []))

    # #732
    @reading(Read("unclickable.html", wall=True))
    def test_a_covered_control_a_moving_one_and_one_disabled_once_scrolled_to_cannot_be_clicked(
        self, read
    ):
        faults, unmeasured = read.answer()
        self.assertEqual(unmeasured, [])
        tried = "none of the 3 control(s) named for pausing it stops it, clicked (3 could not be clicked)"
        self.assertEqual(
            faults,
            [
                {
                    "subject": "div.spin:nth-of-type(1)",
                    "detail": f'"spin" loops forever from the page\'s load, and {tried}',
                },
                {
                    "subject": "button.drift",
                    "detail": f'"drift" loops forever from the page\'s load, and {tried}',
                },
            ],
        )


class Questions(unittest.TestCase):
    def only_fault(self, name, qid, also=()):
        code, stdout, stderr, found = DONE[name]
        self.assertEqual(code, 1, stdout + stderr)
        answers = found["answers"]
        self.assertEqual(
            {
                q: a["answer"]
                for q, a in answers.items()
                if a["answer"] != "pass" and q not in KEYS
            },
            {q: "fail" for q in (qid, *also)},
        )
        for f in answers[qid]["faults"]:
            self.assertEqual(f["at"], ["desktop", "phone"])
            self.assertIn(f"desktop, phone: {f['subject']} {f['detail']}", stdout)
        return [(f["subject"], f["detail"]) for f in answers[qid]["faults"]]

    def test_grey_body_text_and_a_grey_generated_label_fail_and_large_or_bold_text_at_3_to_1_passes_163(
        self,
    ):
        found = self.only_fault("contrast", "vault.contrast")
        self.assertEqual(
            [s for s, _ in found],
            [
                "p.faint:nth-of-type(2)",
                "input#q placeholder",
                "p.new:nth-of-type(5)::before",
            ],
        )
        for _, detail in found:
            self.assertIn(
                "2.32:1 against #ffffff behind it; 4.5:1 needed (#aaaaaa text, 16 px)",
                detail,
            )

    def test_a_field_edged_at_1_24_to_1_fails_and_so_do_one_in_a_box_and_an_aria_checkbox_edged_so(
        self,
    ):
        [own, boxed, aria] = self.only_fault("edge", "vault.control-edges")
        self.assertEqual(
            own,
            (
                "input#name",
                "shows its edge at 1.24:1 at best against #ffffff behind that; 3:1 needed",
            ),
        )
        self.assertEqual(boxed[0], "input#find")
        self.assertIn(
            "shows the edge of label.box:nth-of-type(2) around it at 1.24:1", boxed[1]
        )
        self.assertEqual(aria[0], "span#news")
        self.assertIn("shows its edge at 1.24:1", aria[1])

    def test_near_white_fields_flush_on_a_dark_rule_or_block_fail_on_their_own_edge(
        self,
    ):  # #220
        self.assertEqual(
            self.only_fault("flush", "vault.control-edges", ("vault.focus",)),
            [
                (
                    f"input#{name}",
                    "shows its edge at 1.24:1 at best against #ffffff behind that; 3:1 needed",
                )
                for name in ("rule", "block", "light")
            ],
        )
        [ring] = self.only_fault("flush", "vault.focus", ("vault.control-edges",))
        self.assertEqual(ring[0], "input#edged")

    def test_two_20_px_targets_whose_circles_cross_both_fail_and_so_do_links_above_a_paragraph_and_restyled_native_controls(
        self,
    ):
        found = self.only_fault("target", "vault.target-size")
        self.assertEqual(
            [s.split(" > ")[1].split(":")[0] for s, _ in found],
            [
                "button.bold",
                "button.italic",
                "a.in",
                "a.out",
                "select.sort",
                "button.go",
                "input.day",
                "input.one",
            ],
        )
        self.assertTrue(
            all(
                d.startswith("is 20x20 px, and a 24 px circle on it reaches")
                for _, d in found[:2]
            )
        )

    def test_1130_a_small_child_tree_item_and_a_link_in_a_tree_item_or_text_box_pass(
        self,
    ):
        subjects = [s for s, _ in self.only_fault("target", "vault.target-size")]
        self.assertEqual(
            [s for s in subjects if re.search(r"\b(li|guide|draft)\b", s)], []
        )

    def test_each_width_prints_one_stderr_line_834(self):
        _, stdout, stderr, _ = DONE["touch"]
        self.assertEqual(
            ticks(stderr, "access"), [f"access: width {n}" for n in counted(2)]
        )
        self.assertEqual(ticks(stdout, "access"), [])

    def test_targets_grown_for_a_coarse_pointer_fail_at_desktop_width_only(self):
        code, stdout, stderr, found = DONE["touch"]
        self.assertEqual(code, 1, stdout + stderr)
        answers = found["answers"]
        self.assertEqual(
            {
                q: a["answer"]
                for q, a in answers.items()
                if a["answer"] != "pass" and q not in KEYS
            },
            {"vault.target-size": "fail"},
        )
        self.assertEqual(
            [
                (f["subject"].split(" > ")[1], f["at"])
                for f in answers["vault.target-size"]["faults"]
            ],
            [
                ("button.bold:nth-of-type(1)", ["desktop"]),
                ("button.italic:nth-of-type(2)", ["desktop"]),
            ],
        )
        self.assertTrue(
            answers["vault.target-size"]["faults"][0]["detail"].startswith(
                "is 20x20 px, and a 24 px circle on it reaches"
            )
        )

    def test_a_link_told_by_colour_alone_fails_below_3_to_1_and_passes_at_it_with_no_cue_on_hover_or_focus(
        self,
    ):
        [bare, samebg, clear] = self.only_fault(
            "link", "vault.colour-script", also=("vault.focus",)
        )
        self.assertEqual(
            bare,
            (
                "p:nth-of-type(1) > a.bare",
                "is told from the text around it by colour alone, at 2.44:1; 3:1 or an underline is needed",
            ),
        )
        self.assertEqual(samebg[0], "p:nth-of-type(2) > a.samebg")
        self.assertEqual(clear[0], "p:nth-of-type(3) > a.clear")

    def test_two_links_whose_outline_is_taken_off_show_no_focus(self):
        self.only_fault("link", "vault.colour-script", also=("vault.focus",))
        self.assertEqual(
            [f["subject"] for f in DONE["link"][3]["answers"]["vault.focus"]["faults"]],
            [
                "p:nth-of-type(3) > a.clear",
                "p.grey:nth-of-type(4) > a.nofocus:nth-of-type(2)",
            ],
        )

    def test_a_quirks_page_with_a_scrolling_body_is_judged_below_its_fold_1113(self):
        found = self.only_fault("scrolled-body-quirks", "vault.keyboard")
        self.assertEqual(
            found,
            [
                (
                    "main > div.down:nth-of-type(1)",
                    "acts on a click, and the Tab key never reaches it",
                )
            ],
        )
        answers = DONE["scrolled-body-quirks"][3]["answers"]
        self.assertEqual(
            [f["subject"] for f in answers["vault.visual-order"]["faults"]],
            ["a#second"],
        )

    def test_a_div_button_a_span_and_a_react_div_acting_on_a_click_and_a_link_out_of_the_tab_order_fail_164(
        self,
    ):
        found = self.only_fault("keyboard", "vault.keyboard")
        self.assertEqual(
            found,
            [
                (
                    "div.fake.book:nth-of-type(1)",
                    "acts on a click, and the Tab key never reaches it",
                ),
                ("span.fake.menu", "acts on a click, and the Tab key never reaches it"),
                (
                    "div.fake.save:nth-of-type(2)",
                    "acts on a click, and the Tab key never reaches it",
                ),
                ("p:nth-of-type(2) > a", "is a link, and the Tab key never reaches it"),
            ],
        )

    def notes(self, name):
        return [n["note"] for n in DONE[name][3]["answers"]["vault.keyboard"]["notes"]]

    def test_927_what_a_closed_details_holds_is_judged_as_the_open_one_is(self):
        self.only_fault("details-closed", "vault.contrast", also=("vault.target-size",))
        self.assertEqual(self.notes("details-closed"), [])

    def test_869_what_an_open_details_holds_is_judged_and_no_note_is_printed(self):
        self.only_fault("details-open", "vault.contrast", also=("vault.target-size",))
        self.assertEqual(self.notes("details-open"), [])

    def test_869_text_in_a_boxless_element_is_judged_only_where_drawn_and_an_unreachable_summary_fails(
        self,
    ):
        code, out, err, found = DONE["details-edges"]
        self.assertEqual(code, 1, out + err)
        answers = found["answers"]
        failed = sorted(q for q, a in answers.items() if a["answer"] == "fail")
        self.assertEqual(
            failed, ["vault.contrast", "vault.fill-text", "vault.keyboard"], out
        )
        self.assertEqual(
            [f["subject"] for f in answers["vault.contrast"]["faults"]],
            [
                "main > p:nth-of-type(1) > span.bare.pale",
                "main > details.words:nth-of-type(1) > span.bare.pale",
                "main > details.loose.pale:nth-of-type(2)",
                "main > details.fill:nth-of-type(3)",
            ],
        )
        [fill] = answers["vault.fill-text"]["faults"]
        self.assertEqual(fill["subject"], "main > details.fill:nth-of-type(3)")
        [unreached] = answers["vault.keyboard"]["faults"]
        self.assertIn("details.outer", unreached["subject"])
        self.assertIn("the Tab key never reaches it", unreached["detail"])
        self.assertEqual(self.notes("details-edges"), [])

    def test_927_a_click_only_box_in_a_closed_details_fails_keyboard_at_each_depth(
        self,
    ):
        found = self.only_fault("details-click", "vault.keyboard")
        self.assertEqual(
            sorted("details.more" in subject for subject, _ in found), [False, True]
        )

    def test_927_crossing_panels_and_what_they_cover_are_not_failed_for_that(self):
        code, out, err, found = DONE["details-link"]
        self.assertEqual(code, 0, out + err)
        self.assertEqual({a["answer"] for a in found["answers"].values()}, {"pass"})
        self.assertEqual(self.notes("details-link"), [])

    def test_927_a_details_the_page_shuts_again_leaves_its_questions_unmeasured(self):
        code, out, err, found = DONE["details-refuses"]
        unmeasured = {
            qid
            for qid, a in found["answers"].items()
            if "was shut or hidden" in str(a.get("unmeasured"))
        }
        self.assertGreaterEqual(
            unmeasured,
            {"vault.contrast", "vault.control-edges", "vault.keyboard", "vault.focus"},
            out + err,
        )
        self.assertEqual(unmeasured & {"vault.pause", "vault.skip-link"}, set())
        self.assertEqual(code, 6, out + err)

    def test_927_what_a_closed_details_clips_away_covers_no_neighbour(self):
        code, out, err, found = DONE["details-clip"]
        self.assertEqual(code, 1, out + err)
        [fault] = found["answers"]["vault.target-size"]["faults"]
        self.assertIn("button.next", fault["subject"])

    def test_927_what_a_closed_details_holds_is_judged_in_a_dark_scheme(self):
        found = sorted(self.only_fault("details-dark", "vault.theme-contrast"))
        self.assertEqual(
            [subject.split(" ")[-1] for subject, _ in found],
            ["p.late:nth-of-type(1)", "p.soft:nth-of-type(2)"],
        )
        self.assertIn("in the dark scheme", found[0][1])

    def test_927_a_details_no_click_opens_is_named_in_a_note(self):
        [note] = self.notes("details-stuck")
        self.assertIn("details.stuck is closed", note)

    def test_buttons_with_no_outline_or_whose_fill_hides_the_ring_show_no_focus_and_ones_shut_away_or_under_a_fixed_bar_and_header_cannot_be_seen(
        self,
    ):
        [plain, shut, dark, under, hours] = self.only_fault("focus", "vault.focus")
        self.assertEqual(plain[0], "button.plain:nth-of-type(1)")
        self.assertIn(
            "shows no focus indicator: 0 px around it change by 3:1 or more", plain[1]
        )
        self.assertEqual(
            shut,
            (
                "div.shut:nth-of-type(1) > button",
                "takes focus outside the window or its clipping box, where its focus cannot be seen",
            ),
        )
        # #424
        self.assertEqual(
            dark,
            (
                "button.dark:nth-of-type(2)",
                "shows no focus indicator: 12 px around it change by 3:1 or more when it takes focus, "
                "and a 1 px line along its longer side is 115 px",
            ),
        )
        self.assertEqual(
            under,
            (
                "a.under:nth-of-type(2)",
                "is hidden under div.bar:nth-of-type(2) when Tab brings focus to it",
            ),
        )
        self.assertEqual(
            hours,
            (
                "a.hours:nth-of-type(3)",
                "is hidden under header when Shift+Tab brings focus to it",
            ),
        )

    def test_focus_is_walked_inside_the_pages_own_frame_and_judged_at_another_sites(
        self,
    ):  # #199
        self.assertEqual(
            self.only_fault("frames", "vault.focus"),
            [
                (
                    "a.bare:nth-of-type(2) in div.slot:nth-of-type(1) > iframe.booking",
                    "shows no focus indicator: 0 px around it change by 3:1 or more when it takes focus, "
                    "and a 1 px line along its longer side is 42 px",
                ),
                (
                    "a.low:nth-of-type(3) in div.slot:nth-of-type(1) > iframe.booking",
                    "is hidden under div.slot:nth-of-type(1) > div.lid when Tab brings focus to it",
                ),
                (
                    "a in iframe.rooms:nth-of-type(1)",
                    "is hidden under div.bar when Tab brings focus to it",
                ),
                (
                    "a.tall:nth-of-type(1) in div.cut:nth-of-type(2) > iframe.menu",
                    "shows no focus indicator: 0 px around it change by 3:1 or more when it takes focus, "
                    "and a 1 px line along its longer side is 60 px",
                ),
                (
                    "a.far:nth-of-type(2) in div.cut:nth-of-type(2) > iframe.menu",
                    "takes focus outside the window or its clipping box, where its focus cannot be seen",
                ),
                (
                    "div.slot.shut:nth-of-type(3) > iframe.kiosk",
                    "is hidden under div.slot.shut:nth-of-type(3) > div.lid when Tab brings focus to it",
                ),
                (
                    "a.bare:nth-of-type(2)",
                    "shows no focus indicator: 0 px around it change by 3:1 or more when it takes focus, "
                    "and a 1 px line along its longer side is 55 px",
                ),
            ],
        )
        focus = DONE["frames"][3]["answers"]["vault.focus"]
        self.assertEqual(focus["unmeasured"], [])
        judged = "was judged at the frame alone: whether it shows and what lies over it, not the indicator that page draws"
        self.assertEqual(
            focus["notes"],
            [
                {
                    "note": f"focus inside {frame}, whose page this one cannot read, {judged}",
                    "at": ["desktop", "phone"],
                }
                for frame in (
                    "iframe.map:nth-of-type(2)",
                    "div.slot.shut:nth-of-type(3) > iframe.kiosk",
                )
            ],
        )

    def test_a_looping_and_a_long_animation_whose_pause_button_does_not_stop_them_fail(
        self,
    ):
        found = self.only_fault("motion", "vault.pause")
        tried = "from the page's load, and none of the 1 control(s) named for pausing it stops it, clicked"
        self.assertEqual(
            found,
            [
                ("svg.spin", f'"spin" loops forever {tried}'),
                ("div.slide", f'"slide" runs 60.0 s {tried}'),
            ],
        )
        self.assertEqual(DONE["motion"][3]["answers"]["vault.pause"]["unmeasured"], [])

    def test_a_button_beside_a_flickering_canvas_shows_no_focus(self):
        code, stdout, stderr, found = DONE["flicker"]
        self.assertEqual(code, 1, stdout + stderr)
        answers = found["answers"]
        self.assertEqual(
            {
                q: a["answer"]
                for q, a in answers.items()
                if a["answer"] != "pass" and q not in KEYS
            },
            {
                "vault.focus": "fail",
                "vault.pause": "cannot measure",
                "vault.control-edges": "cannot measure",
                "vault.chart-contrast": "cannot measure",
            },
        )
        self.assertEqual(
            answers["vault.control-edges"]["unmeasured"],
            [
                {
                    "reason": "input.below lies on or beside something that moves by itself, so what is behind it cannot be read",
                    "at": ["desktop", "phone"],
                }
            ],
        )
        [fault] = answers["vault.focus"]["faults"]
        self.assertEqual(fault["subject"], "section.hero > button.cta")
        self.assertIn(
            "indicator: 0 px around it change by 3:1 or more", fault["detail"]
        )

    def test_a_loop_with_no_control_on_the_page_fails(self):
        self.assertEqual(
            self.only_fault("loop", "vault.pause"),
            [
                (
                    "div.pulse",
                    '"pulse" loops forever from the page\'s load, and no control on the page is named for pausing, stopping or hiding it',
                )
            ],
        )

    def test_skip_links_hidden_at_rest_off_the_page_or_clipped_pass_every_question(
        self,
    ):  # #421
        code, stdout, stderr, found = DONE["resting"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual({a["answer"] for a in found["answers"].values()}, {"pass"})

    def test_skip_links_hidden_at_rest_are_read_for_contrast_as_they_show_focused(
        self,
    ):  # #421
        self.assertEqual(
            [s for s, _ in self.only_fault("resting-faint", "vault.contrast")],
            ["a.clip:nth-of-type(1)", "a.away:nth-of-type(2)"],
        )
        self.assertEqual(
            [
                u["reason"]
                for u in DONE["resting-faint"][3]["answers"]["vault.contrast"][
                    "unmeasured"
                ]
            ],
            [
                "a.away:nth-of-type(2)::after is generated text in a Tab stop hidden at rest, which is read only "
                "focused, and generated text is not read there"
            ],
        )

    def test_a_skip_link_held_off_the_page_until_focused_is_the_first_tab_stop_judged(
        self,
    ):  # #881
        code, stdout, stderr, found = DONE["skip-away"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual({a["answer"] for a in found["answers"].values()}, {"pass"})

    def test_a_skip_link_held_off_the_page_that_points_outside_main_fails_by_name(
        self,
    ):  # #881
        code, stdout, stderr, found = DONE["skip-away-elsewhere"]
        self.assertEqual(code, 1, stdout + stderr)
        [fault] = found["answers"]["vault.skip-link"]["faults"]
        self.assertEqual(fault["subject"], "a.skip")
        self.assertIn("links to #foot, which is not the main content", fault["detail"])
        self.assertEqual(fault["at"], ["desktop", "phone"])

    def test_links_off_the_page_in_a_scrolling_strip_are_still_measured_for_target_size(
        self,
    ):  # #421
        self.assertEqual(
            [s for s, _ in self.only_fault("resting-strip", "vault.target-size")],
            [
                "main > div.strip > a.tiny:nth-of-type(2)",
                "main > div.strip > a.tiny:nth-of-type(3)",
            ],
        )

    def faults(self, name, qid):
        return {
            f["subject"]: f["detail"] for f in DONE[name][3]["answers"][qid]["faults"]
        }

    def test_the_keyboard_fault_page_names_one_plant_for_each_of_315s_questions(self):
        code, stdout, stderr, found = DONE["keyboard-tier01-fault"]
        self.assertEqual(code, 1, stdout + stderr)
        failing = {q for q, a in found["answers"].items() if a["answer"] != "pass"}
        self.assertEqual(failing, set(KEYS))
        for qid, mark in KEYS.items():
            with self.subTest(qid):
                faults = found["answers"][qid]["faults"]
                self.assertEqual(len(faults), 1, faults)
                self.assertIn(mark, faults[0]["subject"])
                at = (
                    ["desktop"]
                    if qid == "vault.focus-visible"
                    else ["desktop", "phone"]
                )
                self.assertEqual(faults[0]["at"], at)

    def test_the_keyboard_fault_pages_findings_say_what_is_wrong(self):
        details = {
            q: next(iter(self.faults("keyboard-tier01-fault", q).values()))
            for q in KEYS
        }
        for qid, said in (
            ("vault.skip-link", "links to #rooms, which is not the main content"),
            ("vault.visual-order", "follows it in the source, moved by order"),
            ("vault.scroller-focus", 'no tabindex="0", no role="region", no name'),
            ("vault.roving-focus", "takes 2 Tab stops"),
            (
                "vault.roving-focus",
                "keeps focus on div#roving-focus > button:nth-of-type(1) when ArrowRight is pressed",
            ),
            (
                "vault.menu-focus",
                "opening it by Enter leaves focus on button#menu-focus, not its first item",
            ),
            ("vault.menu-focus", "Tab leaves it open"),
            (
                "vault.carousel-focus",
                "lets the Tab key land on div.slide:nth-of-type(2) > p > a",
            ),
            (
                "vault.carousel-focus",
                "in the accessibility tree, with no inert or aria-hidden",
            ),
            ("vault.ring-outline", "by its box-shadow alone"),
            (
                "vault.focus-colour-kept",
                "draws its text in #b3261e, the colour focus rings are drawn in",
            ),
            ("vault.focus-visible", "set on :focus, not :focus-visible"),
        ):
            with self.subTest(qid, said=said):
                self.assertIn(said, details[qid])

    def test_the_keyboard_clean_page_passes_every_question(self):
        code, stdout, stderr, found = DONE["keyboard-tier01-clean"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual({a["answer"] for a in found["answers"].values()}, {"pass"})

    def test_a_menu_redrawn_at_each_key_passes_and_one_gone_once_shut_is_unmeasured_868(
        self,
    ):
        for name in ("menu-redrawn", "menu-wrapped"):
            code, stdout, stderr, found = DONE[name]
            self.assertEqual(code, 0, stdout + stderr)
            self.assertEqual(
                found["answers"]["vault.menu-focus"]["answer"], "pass", stdout
            )
        code, stdout, stderr, found = DONE["menu-gone"]
        self.assertEqual(code, 1, stdout + stderr)
        self.assertIn(
            'button#file-trigger "File" is no longer on the page',
            " ".join(map(str, found["answers"]["vault.menu-focus"]["unmeasured"])),
        )
        self.assertEqual(
            [
                (f["subject"], f["detail"])
                for f in found["answers"]["vault.menu-focus"]["faults"]
            ],
            [
                (
                    'button#file-trigger "File"',
                    "Escape leaves focus on the page, not the button that opened it",
                ),
                ('button#edit-trigger "Edit"', "Tab leaves it open"),
            ],
        )

    def test_each_further_branch_of_315s_questions_is_named(self):
        for name, qid, subject, said in (
            (
                "keyboard-tier01-more",
                "vault.skip-link",
                "a#skip-elsewhere",
                "links to #nowhere, which is not the main content",
            ),
            (
                "keyboard-tier01-more",
                "vault.visual-order",
                "div#grid-order > a:nth-of-type(2)",
                "moved by grid placement on div#grid-order",
            ),
            (
                "keyboard-tier01-more",
                "vault.roving-focus",
                "div#roving-arrows",
                "keeps focus on div#roving-arrows > button:nth-of-type(1) when ArrowRight is pressed",
            ),
            (
                "keyboard-tier01-more",
                "vault.roving-focus",
                "div#roving-entry",
                "not its selected item div#roving-entry > span:nth-of-type(2)",
            ),
            (
                "keyboard-tier01-more",
                "vault.menu-focus",
                'button#menu-escape "Actions"',
                "Escape leaves focus on the page, not the button that opened it",
            ),
            (
                "keyboard-tier01-more",
                "vault.menu-focus",
                'button#menu-escape "Actions"',
                "Tab leaves it open",
            ),
            (
                "keyboard-tier01-more",
                "vault.menu-focus",
                'button#menu-escape "Actions"',
                "opening it by Up Arrow leaves focus on ul#actions > li:nth-of-type(1), not its last item",
            ),
            (
                "keyboard-tier01-more",
                "vault.ring-outline",
                "a#ring-border",
                "by its border alone",
            ),
            (
                "keyboard-tier01-more",
                "vault.focus-colour-kept",
                "a#ring-second",
                "draws its focus ring in #1f6feb, a second focus colour beside #b3261e",
            ),
            (
                "keyboard-tier01-more",
                "vault.focus-visible",
                "button#ring-removed",
                "takes the browser's focus ring off",
            ),
            (
                "keyboard-tier01-more",
                "vault.focus-visible",
                "input#field-plain",
                "shows no focus when clicked into",
            ),
            (
                "keyboard-tier01-skip",
                "vault.skip-link",
                "a#skip-hidden",
                "is not shown whole in the window when it takes focus",
            ),
            (
                "keyboard-tier01-skip",
                "vault.visual-order",
                "a#skip-hidden",
                'has tabindex="1"',
            ),
            (
                "keyboard-tier01-spin",
                "vault.carousel-focus",
                "div#spin-on",
                "puts div#spin-on > button.next:nth-of-type(1) before its rotation control",
            ),
            (
                "keyboard-tier01-spin",
                "vault.carousel-focus",
                "div#spin-on",
                "keeps rotating while focus is inside it",
            ),
            (
                "keyboard-tier01-spin",
                "vault.carousel-focus",
                "div#spin-on",
                "keeps rotating while the pointer is over it",
            ),
            (
                "keyboard-tier01-spin",
                "vault.carousel-focus",
                "div#spin-on",
                "moves focus away from div#spin-on > button.next:nth-of-type(1) when it is pressed",  # #851
            ),
        ):
            with self.subTest(name, qid=qid, said=said):
                faults = self.faults(name, qid)
                self.assertIn(subject, faults)
                self.assertIn(said, faults[subject])

    def test_a_carousel_that_holds_still_for_focus_and_the_pointer_passes_beside_one_that_does_not(
        self,
    ):
        self.assertEqual(
            list(self.faults("keyboard-tier01-spin", "vault.carousel-focus")),
            ["div#spin-on"],
        )
        self.assertEqual(
            {
                q
                for q, a in DONE["keyboard-tier01-spin"][3]["answers"].items()
                if a["answer"] != "pass"
            },
            {"vault.carousel-focus"},
        )

    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(
            list(DONE["clean"][3]),
            ["url", "run_at", "looping_animations", "viewports", "answers"],
        )

    def test_a_clean_page_passes_every_question(self):
        code, stdout, stderr, found = DONE["clean"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual({a["answer"] for a in found["answers"].values()}, {"pass"})
        self.assertEqual(list(found["answers"]), [q for q, _ in answering.QUESTIONS])
        self.assertEqual(
            found["viewports"], {"desktop": [1920, 633], "phone": [390, 664]}
        )

    def test_text_and_fields_that_draw_nothing_pass_on_flat_gradient_grain_and_photo_grounds(
        self,
    ):
        code, stdout, stderr, _ = DONE["noise"]
        self.assertEqual(code, 0, stdout + stderr)

    def test_text_whose_ground_an_endless_loop_darkens_at_one_point_even_from_a_shadow_root_begun_early_or_focused_between_quarters_fails_named_at_that_point(
        self,
    ):  # #685, #772
        held = (
            ", with the page's endless animations held {} of the way through each loop"
        )
        self.assertEqual(
            self.only_fault("held", "vault.contrast", also=("vault.fill-text",)),
            [
                (
                    subject,
                    "is 1.26:1 against #333333 behind it; 4.5:1 needed (#222222 text, 16 px)"
                    + held.format(at),
                )
                for subject, at in (
                    ("p#dusk", "50%"),
                    ("p#shade", "0%"),
                    ("a.skip", "35%"),
                )
            ],
        )
        answers = DONE["held"][3]["answers"]
        self.assertEqual(
            [(f["subject"], f["detail"]) for f in answers["vault.fill-text"]["faults"]],
            [
                (
                    "p#dusk",
                    "is dark text (#222222) on a fill of luminance 0.162 (#707070); a fill under 0.179 takes "
                    "light text" + held.format("35%"),
                )
            ],
        )
        self.assertEqual(
            [n["note"] for n in answers["vault.contrast-ladder"]["notes"]],
            [
                "p#thin, a thin face (weight 300), aims higher: it is 5.38:1 against #969696 behind it; 7:1 "
                "aimed at (#222222 text, 16 px)" + held.format("50%")
            ],
        )
        self.assertEqual(
            [
                s
                for s, _ in self.only_fault(
                    "dusk", "vault.contrast", also=("vault.fill-text",)
                )
            ],
            ["p#dusk"],
        )

    def test_the_held_page_ships_its_light_scheme_alone_at_both_widths_unlike_a_part_a_rung_lower_in_dark(
        self,
    ):  # #756
        _, stdout, stderr, found = DONE["held"]
        self.assertEqual(
            found["answers"]["vault.theme-contrast"]["notes"],
            [
                {
                    "note": "the page draws the same colours in a dark scheme and under more contrast, so it ships its light one alone",
                    "at": ["desktop", "phone"],
                }
            ],
            stdout + stderr,
        )

    def test_a_still_field_beside_a_label_is_measured_for_its_edge_unlike_a_button_beside_a_flickering_canvas(
        self,
    ):  # #756
        _, stdout, stderr, found = DONE["keyboard-tier01-more"]
        self.assertEqual(
            found["answers"]["vault.control-edges"]["unmeasured"], [], stdout + stderr
        )

    def test_a_patch_behind_a_few_letters_fails_and_so_do_fields_filled_in_faint_greys_316(
        self,
    ):
        found = self.only_fault("faint", "vault.contrast", ("vault.control-edges",))
        self.assertEqual(
            found,
            [
                (
                    s,
                    "is 1.94:1 against #444444 behind it; 4.5:1 needed (#111111 text, 16 px)",
                )
                for s in ("span#short", "span#line", "span#para", "span#one")
            ],
        )
        self.assertEqual(
            DONE["faint"][3]["answers"]["vault.contrast"]["unmeasured"],
            [
                {
                    "reason": f"span#kept{after} holds its own fill, which the check cannot take off",
                    "at": ["desktop", "phone"],
                }
                for after in ("", "::after")
            ],
        )
        edges = DONE["faint"][3]["answers"]["vault.control-edges"]["faults"]
        self.assertEqual(
            [(f["subject"], f["detail"][:30]) for f in edges],
            [
                ("input#gray50", "shows its edge at 1.05:1 at be"),
                ("input#radix", "shows its edge at 1.03:1 at be"),
            ],
        )

    def test_text_over_lines_in_its_own_colour_passes_on_a_page_the_first_shot_grows_and_a_band_of_it_or_a_rule_in_another_colour_fails(
        self,
    ):  # #257
        found = self.only_fault("strokes", "vault.contrast")
        self.assertEqual(
            found,
            [
                (
                    "p#band > span",
                    "is 1.00:1 against #1b2a6b behind it; 4.5:1 needed (#1b2a6b text, 16 px)",
                ),
                (
                    "p#other",
                    "is 2.03:1 against #4a5a9b behind it; 4.5:1 needed (#1b2a6b text, 16 px)",
                ),
            ],
        )

    def test_a_page_that_grows_on_every_shot_passes_with_a_note_at_each_width_that_whole_boxes_were_read(
        self,
    ):  # #290
        code, stdout, stderr, found = DONE["growing"]
        self.assertEqual(code, 0, stdout + stderr)
        notes = found["answers"]["vault.contrast"]["notes"]
        self.assertEqual([n["at"] for n in notes], [["desktop"], ["phone"]])
        for n in notes:
            self.assertIn("each text's whole box was read", n["note"])
            self.assertIn(f"  note, {n['at'][0]}: {n['note']}", stdout)
        self.assertEqual(DONE["strokes"][3]["answers"]["vault.contrast"]["notes"], [])

    def test_a_page_that_refuses_added_styles_gets_the_same_answers_939(self):
        for name, refused in REFUSED.items():
            with self.subTest(name):
                code, stdout, stderr, found = DONE[refused]
                self.assertEqual(code, DONE[name][0], stdout + stderr)
                self.assertEqual(found["answers"], DONE[name][3]["answers"])

    def test_text_under_a_fixed_or_sticky_bar_at_load_is_read_clear_of_it_where_pale_text_still_fails(
        self,
    ):  # #200
        self.assertEqual(
            self.only_fault("covered", "vault.contrast", also=("vault.fill-text",)),
            [
                (
                    "header > a.rates",
                    "is 1.68:1 against #0a3542 behind it; 4.5:1 needed (#2c5866 text, 16 px)",
                ),
                (
                    "main > p.quiet:nth-of-type(3)",
                    "is 1.67:1 against #ffffff behind it; 4.5:1 needed (#c8c8c8 text, 16 px)",
                ),
                (
                    "div.bar:nth-of-type(6) > span.desk:nth-of-type(2)",
                    "is 1.68:1 against #0a3542 behind it; 4.5:1 needed (#2c5866 text, 16 px)",
                ),
                (
                    "main > p.quiet:nth-of-type(3)::after",
                    "is 1.67:1 against #ffffff behind it; 4.5:1 needed (#c8c8c8 text, 16 px)",
                ),
            ],
        )
        self.assertEqual(
            [
                n["note"]
                for n in DONE["covered"][3]["answers"]["vault.contrast"]["notes"]
            ],
            [
                "main > p.welcome:nth-of-type(1) lay under div.chat:nth-of-type(2) at load, so was read with it hidden, "
                "as a visitor scrolls clear of it",
                "main > p.breakfast:nth-of-type(2), main > p.quiet:nth-of-type(3), main > p.quiet:nth-of-type(3)::after "
                "lay under div.bar:nth-of-type(6) at load, so were read with it hidden, as a visitor scrolls clear of it",
            ],
        )
        hidden = [s.split(" > ")[-1] for s, _ in self.hidden("covered")]
        self.assertIn("p.rooms:nth-of-type(4)", hidden)

    def test_text_wholly_hidden_under_a_bar_no_scroll_takes_it_clear_of_cannot_be_measured(
        self,
    ):  # #345, #1048
        code, stdout, stderr, found = DONE["trapped"]
        contrast = found["answers"]["vault.contrast"]
        self.assertEqual(code, 6, stdout + stderr)
        self.assertEqual(
            (contrast["answer"], contrast["notes"]),
            ("cannot measure", []),
        )
        self.assertEqual(
            self.hidden("trapped"),
            [
                ("main > p.welcome:nth-of-type(1)", "header"),
                ("main > p.rooms:nth-of-type(2)", "main > nav"),
                ("main > p.orders:nth-of-type(3)", "footer"),
            ],
        )

    def test_what_lies_under_a_boxs_sticky_bar_at_load_is_scrolled_clear_and_faulted_1099(
        self,
    ):
        code, stdout, stderr, found = DONE["under-foot"]
        self.assertEqual(code, 1, stdout + stderr)
        contrast = found["answers"]["vault.contrast"]
        self.assertEqual(contrast["unmeasured"], [])
        self.assertEqual(
            [(f["subject"], f["detail"]) for f in contrast["faults"]],
            [
                (
                    s,
                    "is 1.67:1 against #ffffff behind it; 4.5:1 needed (#c8c8c8 text, 16 px)",
                )
                for s in ("p#para", "input#field")
            ],
        )
        edges = found["answers"]["vault.control-edges"]
        self.assertEqual(
            [f["subject"] for f in edges["faults"]],
            ["input#field", "textarea#tall", "input#behind", "input#past"],
        )
        self.assertEqual(
            [u["reason"] for u in edges["unmeasured"]],
            ["input#trapped could not be scrolled into view, so it was not read"],
        )
        for f in (*contrast["faults"], *edges["faults"]):
            self.assertIn(f"{f['subject']} {f['detail']}", stdout)

    def hidden(self, name):
        said = re.compile(
            r"(.+) lies under (.+), drawn so that none of its glyphs show"
        )
        return [
            said.fullmatch(u["reason"]).groups()
            for u in DONE[name][3]["answers"]["vault.contrast"]["unmeasured"]
        ]

    def test_text_under_a_veil_too_thick_to_show_its_glyphs_cannot_be_measured_1048(
        self,
    ):
        self.assertEqual(DONE["veil"][0], 6, DONE["veil"][1])
        self.assertEqual(
            DONE["veil"][3]["answers"]["vault.contrast"]["answer"],
            "cannot measure",
            DONE["veil"][1],
        )
        self.assertEqual(self.hidden("veil"), [("main > p", "div.veil")])

    def test_a_focus_look_that_changes_late_is_read_once_it_has_settled_1116(self):
        self.assertEqual(DONE["ring-settle"][0], 1, DONE["ring-settle"][1])
        border = "shows focus by its border alone"
        shadow = "shows focus by its box-shadow alone"
        self.assertEqual(
            {
                s: d.split(",")[0]
                for s, d in self.faults("ring-settle", "vault.ring-outline").items()
            },
            {
                "input#eased": border,
                "input#typed": border,
                "button#pressed": shadow,
                "input#shaded": border,
            },
        )
        self.assertEqual(
            list(self.faults("ring-settle", "vault.focus-visible")), ["button#pressed"]
        )

    def test_overlapping_text_under_a_box_that_paints_cannot_be_measured_1116(self):
        self.assertEqual(DONE["veil-met"][0], 6, DONE["veil-met"][1])
        met = ", and its box meets another text's"
        reasons = [
            u["reason"]
            for u in DONE["veil-met"][3]["answers"]["vault.contrast"]["unmeasured"]
        ]
        self.assertEqual(
            [
                tuple(
                    end.split(" > ")[-1]
                    for end in r.removesuffix(met).split(" lies under ")
                )
                for r in reasons
            ],
            [
                ("p.under:nth-of-type(1)", "div.veil"),
                ("p.second.under:nth-of-type(2)", "div.veil"),
                ("p.under-after:nth-of-type(1)", "section.after:nth-of-type(2)::after"),
                (
                    "p.second.under-after:nth-of-type(2)",
                    "section.after:nth-of-type(2)::after",
                ),
                ("p.self:nth-of-type(1)", "p.self:nth-of-type(1)::after"),
                ("p.inner:nth-of-type(1)", "span"),
            ],
        )
        self.assertTrue(all(r.endswith(met) for r in reasons), reasons)
        self.assertEqual(self.faults("veil-met", "vault.contrast"), {})

    def test_a_box_that_only_takes_focus_is_no_neighbour_of_the_link_it_holds_1116(
        self,
    ):
        self.assertEqual(DONE["target-holds"][0], 1, DONE["target-holds"][1])
        self.assertEqual(
            list(self.faults("target-holds", "vault.target-size")),
            [f"a#in-{n}" for n in ("onclick", "role", "listener", "react")],
        )

    def test_a_link_in_a_shadow_root_is_covered_only_by_what_lies_over_it_1116(self):
        self.assertEqual(DONE["shadow-focus"][0], 1, DONE["shadow-focus"][1])
        faults = self.faults("shadow-focus", "vault.focus")
        self.assertEqual(list(faults), ["a#a-under-bar", "a#a-covered"])
        self.assertIn("div#bar", faults["a#a-under-bar"])

    def test_text_washed_by_what_lies_over_it_is_judged_at_the_colour_drawn_1048(
        self,
    ):
        self.assertEqual(DONE["veiled"][0], 1, DONE["veiled"][1])
        contrast = DONE["veiled"][3]["answers"]["vault.contrast"]
        self.assertEqual(
            sorted(f["subject"].split(" > ")[-1] for f in contrast["faults"]),
            ["p.below", "p.boxed", "p.gen::before", "p.generated"],
            DONE["veiled"][1],
        )
        for fault in contrast["faults"]:
            self.assertRegex(fault["detail"], r"^is 1\.\d\d:1 against #ffff")
        hidden = {s.split(" > ")[-1]: why for s, why in self.hidden("veiled")}
        self.assertEqual(sorted(hidden), ["p.buried", "p.opaque", "p.under-off"])
        self.assertIn("div.veil", hidden["p.buried"])

    def test_text_behind_an_open_modals_backdrop_reads_as_with_none_1048(self):
        for name, exits in (("modal", 1), ("modal-aria", 0)):
            with self.subTest(name):
                self.assertEqual(DONE[name][0], exits, DONE[name][1])
                self.assertEqual(
                    DONE[name][3]["answers"]["vault.skip-link"]["answer"],
                    "fail" if exits else "pass",
                )
                contrast = DONE[name][3]["answers"]["vault.contrast"]
                self.assertEqual(
                    (contrast["answer"], contrast["unmeasured"]),
                    ("pass", []),
                    DONE[name][1],
                )

    def test_a_logotype_named_by_its_selector_is_exempt_and_reported_and_other_grey_text_still_fails_189(
        self,
    ):
        found = self.only_fault("logotype", "vault.contrast")
        self.assertEqual(
            found,
            [
                (
                    "p.faint",
                    "is 2.32:1 against #ffffff behind it; 4.5:1 needed (#aaaaaa text, 16 px)",
                )
            ],
        )
        contrast = DONE["logotype"][3]["answers"]["vault.contrast"]
        self.assertEqual(contrast["unmeasured"], [])
        faint = (
            "is 1.61:1 against #ffffff behind it; 4.5:1 needed (#cccccc text, 20 px)"
        )
        self.assertEqual(
            [(e["subject"], e["detail"], e["at"]) for e in contrast["exempt"]],
            [
                (
                    "header > div.brand",
                    f"is exempt as a logotype by --logotype 'header .brand', and {faint}",
                    ["desktop", "phone"],
                ),
                (
                    "svg.mark > text",
                    "is exempt as a logotype by --logotype 'svg.mark', and is SVG text",
                    ["desktop", "phone"],
                ),
                (
                    "header > div.brand::after",
                    f"is exempt as a logotype by --logotype 'header .brand', and {faint}",
                    ["desktop", "phone"],
                ),
            ],
        )
        self.assertIn(
            f"exempt, desktop, phone: header > div.brand is exempt as a logotype by --logotype 'header .brand', and {faint}",
            DONE["logotype"][1],
        )

    def test_eight_datetime_inputs_whose_parts_each_take_a_tab_are_walked_to_the_end(
        self,
    ):
        code, stdout, stderr, found = DONE["dates"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual({a["answer"] for a in found["answers"].values()}, {"pass"})

    def test_gradient_text_and_text_over_a_canvas_cannot_be_measured_and_exit_6(
        self,
    ):
        code, stdout, stderr, found = DONE["unmeasurable"]
        self.assertEqual(code, 6, stdout + stderr)
        answers = found["answers"]
        self.assertEqual(answers["vault.contrast"]["answer"], "cannot measure")
        self.assertEqual(
            [u["reason"] for u in answers["vault.contrast"]["unmeasured"]],
            [
                "h1.shine is filled with a background",
                "div.stage > p.over lies over a video or canvas",
            ],
        )
        self.assertEqual(answers["vault.pause"]["answer"], "cannot measure")
        self.assertEqual(
            [u["reason"] for u in answers["vault.pause"]["unmeasured"]],
            [
                "div.stage > canvas changes as it is drawn, which this check cannot time",
                "span.drift is moved frame by frame by a script, which this check cannot time",
            ],
        )
        self.assertIn(
            "vault.contrast, text contrast (WCAG 1.4.3): CANNOT MEASURE", stdout
        )


class Arguments(unittest.TestCase):
    def test_a_missing_file_exits_2(self):
        with tempfile.TemporaryDirectory() as out:
            r = script(
                os.path.join(FIXTURES, "nowhere.html"),
                "--out",
                out,
                timeout=ARGUMENT_RUN_S,
            )
        self.assertEqual(r.returncode, 2)
        self.assertIn("no such file", r.stderr)

    def test_a_logotype_that_is_no_css_selector_exits_2_naming_it(self):
        with tempfile.TemporaryDirectory() as out:
            r = script(
                os.path.join(FIXTURES, "logotype.html"),
                "--out",
                out,
                "--logotype",
                ".brand",
                "--logotype",
                "[[",
                timeout=ARGUMENT_RUN_S,
            )
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--logotype is not a CSS selector: [[", r.stderr)

    def test_a_parts_declaration_that_is_not_one_or_names_no_css_selector_exits_2(
        self,
    ):  # #315
        with tempfile.TemporaryDirectory() as out:
            bad = pathlib.Path(out, "parts.json")
            for text, said in (
                ("not json", "is not JSON ("),
                (
                    '{"declared": {"carousel": "[["}}',
                    "--parts is not a CSS selector: [[",
                ),
            ):
                with self.subTest(text):
                    bad.write_text(text)
                    r = script(
                        os.path.join(FIXTURES, "keyboard-tier01-skip.html"),
                        "--out",
                        out,
                        "--parts",
                        str(bad),
                        timeout=ARGUMENT_RUN_S,
                    )
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn(said, r.stderr)

    def test_a_refused_page_exits_5_and_leaves_no_earlier_report(self):
        with tempfile.TemporaryDirectory() as out:
            pathlib.Path(out, "access.json").write_text("{}")
            r = script("http://127.0.0.1:9/", "--out", out, timeout=ARGUMENT_RUN_S)
            left = os.listdir(out)
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertIn("the browser could not load http://127.0.0.1:9/", r.stderr)
        self.assertEqual(left, [])


class MissingPackages(unittest.TestCase):
    def test_a_missing_package_exits_3_naming_the_pinned_requirements(self):  # #256
        for package in ("numpy", "PIL"):
            with self.subTest(package):
                proc = without(package)
                self.assertEqual(proc.returncode, 3, proc.stderr)
                self.assertIn(f"check-access.py: {package}", proc.stderr)
                self.assertIn(f"-r {REQUIREMENTS}", proc.stderr)


if __name__ == "__main__":
    child.main()
