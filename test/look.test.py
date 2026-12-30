import contextlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image
from playwright.sync_api import Page as PlaywrightPage

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "look.py"
)
CHECK_FRAMES = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-frames.py"
)
CONTACT_SHEET = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "contact-sheet.py"
)
LOOK_RENDERS = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "look-renders.py"
)
PAGE = os.path.join(HERE, "fixtures", "look", "page.html")
STAGGERED = os.path.join(HERE, "fixtures", "look", "staggered.html")
DUSK = os.path.join(HERE, "fixtures", "look", "dusk.html")
LATE = os.path.join(HERE, "fixtures", "look", "late.html")
STILL = os.path.join(HERE, "fixtures", "look", "still.html")
TIMED_CHAIN = os.path.join(HERE, "fixtures", "frames", "timed-chain.html")
SLOW_CANVAS = os.path.join(HERE, "fixtures", "look", "slow-canvas.html")
SLOW_MOVE = os.path.join(HERE, "fixtures", "look", "slow-move.html")
DRIVEN = os.path.join(HERE, "fixtures", "look", "driven.html")


def ms_of(fixture, name):
    with open(fixture, encoding="utf8") as fh:
        return int(re.search(rf"const {name} = (\d+);", fh.read())[1])


SLOW_CANVAS_END_MS = ms_of(SLOW_CANVAS, "END_MS")
BUILD_MARGIN_MS = 1000  # guess, #613
REQUIREMENTS = os.path.realpath(os.path.join(HERE, "..", "plugin", "requirements.txt"))
SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

look = siblings.load(SCRIPTS, "look.py")


def run(*args):
    # guess, #501
    return child.run([sys.executable, SCRIPT, *args], timeout=120)


BLOCKED_RUN_S = 60  # guess, #501
BLOCKED = (
    "import runpy, sys; sys.modules[sys.argv[1]] = None; sys.argv = sys.argv[2:]; "
    "runpy.run_path(sys.argv[0], run_name='__main__')"
)


def without(package, *args):
    return subprocess.run(
        [sys.executable, "-c", BLOCKED, package, SCRIPT, *args],
        capture_output=True,
        text=True,
        timeout=BLOCKED_RUN_S,
        check=False,
    )


@contextlib.contextmanager
def held_clock():  # #843
    new_context = look.runner.new_context

    def clocked(browser, **options):
        context = new_context(browser, **options)
        context.clock.install(time=0)
        context.clock.pause_at(60_000)
        return context

    def run_for(page, ms):
        page.clock.run_for(int(ms))

    with (
        mock.patch.object(look.runner, "new_context", clocked),
        mock.patch.object(PlaywrightPage, "wait_for_timeout", run_for),
        look.runner.chromium() as browser,
    ):
        yield browser


class Siblings(unittest.TestCase):  # #558
    def test_look_and_check_frames_share_one_conditions(self):
        self.assertIs(look.conditions, look.frames.conditions)


class Height(unittest.TestCase):
    def test_a_zoom_or_measure_frames_check_layouts_first_screen_at_that_width_169(
        self,
    ):
        for cmd in (
            ["measure", PAGE, "--at", "1,1"],
            ["zoom", PAGE, "--clip", "0,0,1,1", "--out", "x.png"],
        ):
            for width, tall in ((375, 664), (800, 921), (1920, 633)):
                at = look.parse([*cmd, "--width", str(width)])
                self.assertEqual(at.height, tall, (cmd[0], width))

    def test_with_no_width_the_commonest_desktop_and_its_first_screen_are_framed(self):
        at = look.parse(["measure", PAGE, "--at", "1,1"])
        self.assertEqual((at.width, at.height), (1920, 633))

    def test_a_scrub_frames_the_motion_scripts_window_where_a_zoom_or_measure_frames_check_layouts(
        self,
    ):  # #548
        for width, tall in ((375, 664), (800, 921), (1536, 945), (1920, 945)):
            at = look.parse(["scrub", PAGE, "--out", "x", "--width", str(width)])
            self.assertEqual(at.height, tall, width)

    def test_scrub_and_look_renders_default_to_the_window_check_frames_and_the_contact_sheet_render(
        self,
    ):  # #548
        with tempfile.TemporaryDirectory() as out:
            _, frames = look.siblings.load(look.HERE, CHECK_FRAMES).parse(
                ["hash", PAGE, "--out", out]
            )
            sheet = look.siblings.load(look.HERE, CONTACT_SHEET).parse(
                [PAGE, "--out", out]
            )
            renders = look.siblings.load(look.HERE, LOOK_RENDERS)
            shots = {
                mode: renders.parse([mode, PAGE, "--out", out, *extra]).viewport_size
                for mode, extra in (("contacts", ["--contact", "a=1,1"]), ("bends", []))
            }
        scrub = look.parse(["scrub", PAGE, "--out", "x"])
        motion = {"width": scrub.width, "height": scrub.height}
        self.assertEqual(motion, {"width": 1920, "height": 945})
        self.assertEqual(motion, sheet.desktop)
        self.assertEqual(motion, frames.viewport_size)
        self.assertEqual(shots, {"contacts": motion, "bends": motion})

    def test_a_phone_scrub_frames_the_contact_sheets_phone(self):  # #548
        with tempfile.TemporaryDirectory() as out:
            sheet = look.siblings.load(look.HERE, CONTACT_SHEET).parse(
                [PAGE, "--out", out]
            )
        phone = look.parse(["scrub", PAGE, "--out", "x", "--width", "390"])
        self.assertEqual({"width": 390, "height": phone.height}, sheet.phone)

    def test_a_given_height_wins(self):
        self.assertEqual(
            look.parse(["measure", PAGE, "--at", "1,1", "--height", "823"]).height, 823
        )


class Arguments(unittest.TestCase):
    def test_a_clip_short_of_four_numbers_is_a_usage_error(self):
        proc = run("zoom", PAGE, "--clip", "1,2,3", "--out", "x.png")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--clip wants 4 numbers", proc.stderr)

    def test_a_width_outside_the_sweep_is_a_usage_error(self):
        proc = run("measure", PAGE, "--at", "1,1", "--width", "200")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--width 200 is outside", proc.stderr)

    def test_a_step_scale_or_until_below_its_least_is_a_usage_error(self):  # #154
        for args, message in (
            (("scrub", PAGE, "--out", "x", "--step", "0"), "--step wants 1 or more"),
            (("scrub", PAGE, "--out", "x", "--until", "-1"), "--until wants 0 or more"),
            (
                ("scrub", PAGE, "--out", "x", "--height", "0"),
                "--height wants 1 or more",
            ),
            (
                ("zoom", PAGE, "--clip", "1,2,3,4", "--out", "x.png", "--scale", "0"),
                "--scale wants 1 or more",
            ),
        ):
            proc = run(*args)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn(message, proc.stderr)

    def test_pixels_on_a_missing_image_is_a_usage_error(self):  # #154
        proc = run("pixels", "no-such.png", "--at", "1,1", "--against", "2,2")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("no-such.png is no image it can read", proc.stderr)


class Page(unittest.TestCase):
    def test_measure_names_the_part_its_font_and_colour_170(self):
        proc = run("measure", PAGE, "--at", "50,50")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('"element": "h1#title"', proc.stdout)
        self.assertIn('"font": "32px 700 monospace"', proc.stdout)
        self.assertIn('"colour": "rgb(0, 0, 0)"', proc.stdout)

    def test_measure_reaches_a_part_down_a_smooth_scrolling_page_903(self):
        with tempfile.TemporaryDirectory() as folder:
            page = os.path.join(folder, "p.html")
            with open(page, "w", encoding="utf8") as fh:
                fh.write(
                    "<!doctype html><style>html { scroll-behavior: smooth } body { margin: 0 }"
                    " p { margin: 3000px 0; height: 100px }</style><p id=low>Low</p>"
                )
            proc = run("measure", page, "--at", "50,3030")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('"element": "p#low"', proc.stdout)

    def test_a_phone_width_has_a_touch_screen_as_the_packets_phone_shots_do(self):
        proc = run("measure", PAGE, "--at", "50,50", "--width", "390")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('"font": "40px 700 monospace"', proc.stdout)

    def test_zoom_shoots_the_clip_at_its_scale(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "z.png")
            proc = run(
                "zoom", PAGE, "--clip", "0,200,50,25", "--scale", "4", "--out", out
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            shot = Image.open(out)
            self.assertEqual(shot.size, (200, 100))
            self.assertEqual(shot.convert("RGB").getpixel((100, 50)), (0, 0, 0))

    def test_zoom_after_waits_out_a_canvas_build_longer_than_the_settle_613(self):
        with tempfile.TemporaryDirectory() as d, held_clock() as browser:
            shots = {}
            for name, extra in (
                ("default", ()),
                ("after", ("--after", str(SLOW_CANVAS_END_MS + BUILD_MARGIN_MS))),
            ):
                out = os.path.join(d, f"{name}.png")
                args = ["zoom", SLOW_CANVAS, "--clip", "0,0,100,100", "--scale", "1"]
                look.zoom(browser, look.parse([*args, "--out", out, *extra]))
                with Image.open(out) as png:
                    shots[name] = png.convert("RGB").getpixel((50, 50))
            self.assertEqual(shots, {"default": (255, 255, 255), "after": (0, 0, 0)})

    def test_measure_after_finds_a_part_a_script_moves_later_than_the_settle_154(self):
        after = ("--after", str(ms_of(SLOW_MOVE, "END_MS") + BUILD_MARGIN_MS))
        found = {}
        with held_clock() as browser:
            for name, extra in (("default", ()), ("after", after)):
                args = ["measure", SLOW_MOVE, "--at", "350,50", *extra]
                found[name] = look.measure(browser, look.parse(args))
        self.assertNotIn("div#mover", found["default"])
        self.assertIn('"element": "div#mover"', found["after"])

    def test_scheme_dark_loads_the_dark_theme_in_every_page_command(self):
        with tempfile.TemporaryDirectory() as d:
            shot = os.path.join(d, "zoom.png")
            for scheme, extra, want in (
                ("light", (), 255),
                ("dark", ("--scheme", "dark"), 0),
            ):
                with self.subTest(scheme):
                    frames = os.path.join(d, scheme)
                    for args in (
                        ("zoom", DUSK, "--clip", "0,0,20,20", "--out", shot),
                        ("scrub", DUSK, "--out", frames, "--until", "0"),
                    ):
                        proc = run(*args, *extra)
                        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    for png in (shot, os.path.join(frames, "t00000.png")):
                        grey = np.asarray(Image.open(png).convert("L"))
                        self.assertEqual(grey[5, 5], want, png)
                    proc = run("measure", DUSK, "--at", "5,5", *extra)
                    self.assertIn(
                        f'"background": "rgb({want}, {want}, {want})"', proc.stdout
                    )

    def test_scrub_stops_the_fade_at_each_frame(self):
        with tempfile.TemporaryDirectory() as d:
            proc = run("scrub", PAGE, "--out", d, "--step", "500", "--until", "1000")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(
                sorted(os.listdir(d)), ["t00000.png", "t00500.png", "t01000.png"]
            )
            grey = [
                np.asarray(Image.open(os.path.join(d, f)).convert("L"))[250, 100]
                for f in sorted(os.listdir(d))
            ]
            self.assertEqual(grey[0], 255)
            self.assertAlmostEqual(int(grey[1]), 128, delta=3)
            self.assertEqual(grey[2], 0)


REST, HOVERED, FOCUSED, FILLED = (
    (200, 200, 200),
    (255, 0, 0),
    (0, 0, 255),
    (0, 128, 0),
)
SKIP, CARD, OPEN, NEXT, PANEL, LATE_BUTTON, SLOW, FAR = (
    (50, 40),
    (50, 140),
    (50, 240),
    (250, 240),
    (50, 340),
    (250, 340),
    (50, 740),
    (50, 2040),
)


class Steps(unittest.TestCase):  # #873
    @classmethod
    def setUpClass(cls):
        stack = contextlib.ExitStack()
        cls.addClassCleanup(stack.close)
        cls.browser = stack.enter_context(look.runner.chromium())
        cls.folder = stack.enter_context(tempfile.TemporaryDirectory())

    def shot(self, at, *steps):
        out = os.path.join(self.folder, "z.png")
        clip = f"{at[0] - 5},{at[1] - 5},10,10"
        args = ["zoom", DRIVEN, "--clip", clip, "--scale", "1", "--out", out]
        said = look.zoom(self.browser, look.parse([*args, "--after", "0", *steps]))
        with Image.open(out) as png:
            return png.convert("RGB").getpixel((5, 5)), said

    def background(self, at, *steps):
        args = ["measure", DRIVEN, "--at", f"{at[0]},{at[1]}", "--after", "0", *steps]
        found = json.loads(look.measure(self.browser, look.parse(args)))
        return tuple(int(n) for n in re.findall(r"\d+", found["background"])[:3])

    def refused(self, *steps):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "z.png")
            proc = run(
                *("zoom", DRIVEN, "--clip", "0,600,100,50", "--out", out),
                *("--after", "0", *steps),
            )
            self.assertEqual(os.listdir(d), [])
        return proc

    def test_a_zoom_shoots_the_state_each_step_leaves_and_names_the_steps(self):
        for at, steps, want in (
            (CARD, (), REST),
            (CARD, ("--hover", "#card"), HOVERED),
            (FAR, ("--hover", "#card"), HOVERED),
            (PANEL, ("--click", "#open"), FILLED),
            (SKIP, ("--key", "Tab"), FOCUSED),
        ):
            with self.subTest(at=at, steps=steps):
                colour, said = self.shot(at, *steps)
                self.assertEqual(colour, want)
                ran = f", after {' '.join(steps)}" if steps else ""
                self.assertTrue(said.endswith(f" 1920x633 screen{ran}"), said)

    def test_a_measure_reads_the_state_near_the_step_and_a_screen_below_it(self):
        for steps, near, want in (
            (("--hover", "#card"), CARD, HOVERED),
            (("--click", "#open"), PANEL, FILLED),
            (("--key", "Tab"), SKIP, FOCUSED),
        ):
            for at in (near, FAR):
                with self.subTest(steps=steps, at=at):
                    self.assertEqual(self.background(at, *steps), want)

    def test_steps_run_in_the_order_given_whichever_flags_they_are(self):
        click, key = ("--click", "#open"), ("--key", "Tab")
        self.assertEqual(self.background(NEXT, *click, *key), FOCUSED)
        self.assertEqual(self.background(NEXT, *key, *click), REST)
        self.assertEqual(self.background(OPEN, *key, *click), FOCUSED)

    def test_each_step_settles_before_the_next_and_a_key_does_too(self):
        steps = ("--click", "#open", "--click", "#late")
        self.assertEqual(self.background(LATE_BUTTON, *steps), FILLED)
        keys = [arg for key in ("Tab", "Tab", "Tab", "Enter") for arg in ("--key", key)]
        self.assertEqual(self.background(PANEL, *keys), FILLED)

    def test_after_is_waited_again_after_the_last_step(self):
        after = str(ms_of(DRIVEN, "SLOW_MS") + BUILD_MARGIN_MS)
        steps = ("--click", "#slow", "--after", after)
        self.assertEqual(self.background(SLOW, *steps), FILLED)

    def test_a_step_that_cannot_run_is_refused_with_its_reason(self):
        selector = "it is not a selector the browser accepts: "
        for steps, why in (
            (("--hover", "#worded"), "--hover #worded: div#worded has no box"),
            (("--click", "#under"), "--click #under: #under is covered at"),
            (("--click", "p["), f"--click p[: {selector}"),
            (("--click", "#1a"), f"--click #1a: {selector}"),
            (("--click", "text=/[/"), f"--click text=/[/: {selector}"),
            (("--hover", "#card", "--click", "#none"), "--click #none: no element"),
        ):
            with (
                self.subTest(steps=steps),
                self.assertRaisesRegex(
                    look.StepError, f"^{re.escape(f'cannot run {why}')}"
                ),
            ):
                self.background(CARD, *steps)

    def test_a_refused_step_exits_2_and_writes_no_file(self):
        for steps, why in (
            (("--click", "#none"), "--click #none: no element matches #none"),
            (("--key", "Tabb"), "--key Tabb: it is not a key Playwright knows, such"),
        ):
            with self.subTest(steps=steps):
                proc = self.refused(*steps)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                self.assertIn(f"look.py: cannot run {why}", proc.stderr)
                self.assertEqual(proc.stdout, "")

    def test_a_hover_at_a_width_with_a_touch_screen_is_a_usage_error(self):
        proc = self.refused("--width", "390", "--hover", "#card")
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertIn(
            f"--hover wants a --width over {look.conditions.PHONE_MAX}: a phone has no hover",
            proc.stderr,
        )
        self.assertEqual(
            self.background(PANEL, "--width", "390", "--click", "#open"), FILLED
        )

    def test_a_web_face_a_step_first_shows_and_that_never_loads_is_named(self):
        proc = self.refused("--click", "#face")
        self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
        self.assertIn("the web face Gone never loaded", proc.stdout)


def first_dark_x(png, row) -> int | None:
    dark = np.flatnonzero(np.asarray(Image.open(png).convert("L"))[row] < 128)
    return int(dark[0]) if dark.size else None


def middle_row(fixture, box):
    with open(fixture, encoding="utf8") as fh:
        css = fh.read()
    top = re.search(rf"#{box} {{ top: (\d+)px; }}", css).group(1)
    height = re.search(r"\ndiv \{[^}]*height: (\d+)px", css).group(1)
    return int(top) + int(height) // 2


ROW_A, ROW_B = (middle_row(STAGGERED, box) for box in "ab")
# 100 ms of staggered.html's half-px-a-ms move, a guess at a timer's lateness, #547.
STAGGER_PX = 50


def timer_ms(fixture):
    with open(fixture, encoding="utf8") as fh:
        return int(re.search(r"setTimeout\(.*, (\d+)\)", fh.read()).group(1))


class Staggered(unittest.TestCase):  # #547
    def test_the_fixtures_timers_sit_either_side_of_quiet_ms_and_inside_twice_it(self):
        quiet = look.frames.QUIET_MS
        self.assertLess(timer_ms(STAGGERED), quiet)
        self.assertLess(quiet, timer_ms(LATE))
        self.assertLess(timer_ms(LATE), 2 * quiet)

    def test_a_move_a_timer_starts_sits_at_its_own_time_since_load(self):
        with tempfile.TemporaryDirectory() as d:
            proc = run(
                "scrub", STAGGERED, "--out", d, "--step", "200", "--until", "1000"
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

            def edge(t, row):
                return first_dark_x(os.path.join(d, f"t{t:05d}.png"), row)

            self.assertEqual((edge(200, ROW_A), edge(1000, ROW_A)), (100, 500))
            self.assertEqual(edge(200, ROW_B), 0)
            self.assertAlmostEqual(edge(1000, ROW_B), 350, delta=STAGGER_PX)

    def test_a_move_started_after_the_timeline_was_read_is_refused_unwritten(self):
        with tempfile.TemporaryDirectory() as d:
            Image.new("RGB", (1, 1)).save(os.path.join(d, "t00000.png"))
            proc = run("scrub", LATE, "--out", d, "--step", "500", "--until", "1000")
            self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
            self.assertIn("starts animations after its frames were read", proc.stdout)
            self.assertIn("Scrub it by eye", proc.stdout)
            self.assertEqual(os.listdir(d), [])

    def test_a_link_a_timer_starts_past_quiet_ms_is_refused_unwritten_686(self):
        with tempfile.TemporaryDirectory() as d:
            proc = run(
                "scrub", TIMED_CHAIN, "--out", d, "--step", "500", "--until", "1000"
            )
            self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
            self.assertIn(
                "starts animations when others finish (div#tagline)", proc.stdout
            )
            self.assertEqual(os.listdir(d), [])

    def test_a_page_with_no_motion_is_named_still(self):
        with tempfile.TemporaryDirectory() as d:
            proc = run("scrub", STILL, "--out", d, "--step", "500", "--until", "500")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("is read as still", proc.stdout)


class Pixels(unittest.TestCase):
    def test_black_against_white_is_21_to_1(self):
        with tempfile.TemporaryDirectory() as d:
            png = os.path.join(d, "p.png")
            shot = np.full((10, 10, 3), 255, dtype=np.uint8)
            shot[:, :5] = 0
            Image.fromarray(shot).save(png)
            proc = run("pixels", png, "--at", "1,1", "--against", "8,8")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.strip(), "#000000 against #ffffff: 21.00:1")
            proc = run("pixels", png, "--at", "1,1", "--against", "10,1")
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn("outside the 10x10 image", proc.stderr)


class MissingPackages(unittest.TestCase):
    def test_a_missing_package_exits_3_naming_the_pinned_requirements(self):  # #256
        for package in ("numpy", "PIL"):
            with self.subTest(package):
                proc = without(
                    package, "pixels", "a.png", "--at", "0,0", "--against", "1,1"
                )
                self.assertEqual(proc.returncode, 3, proc.stderr)
                self.assertIn(f"look.py: {package}", proc.stderr)
                self.assertIn(f"-r {REQUIREMENTS}", proc.stderr)


if __name__ == "__main__":
    child.main()
