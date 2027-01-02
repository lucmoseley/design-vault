import base64
import concurrent.futures
import functools
import contextlib
import io
import itertools
import json
import os
import subprocess
import sys
import tempfile
import threading
import types
import unittest
import unittest.mock

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

FLOW = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-flow.py"
)
ACCESS = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-access.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "flow")
LATE_INPUT = os.path.join(HERE, "late-input.py")
PAUSE_HELPER = os.path.join(HERE, "pause-answer.py")
LATE_EDGE = os.path.join(HERE, "late-edge.py")


SCRIPTS = os.path.dirname(FLOW)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

records = siblings.load(SCRIPTS, "motion-records.py")
motion_access = siblings.load(SCRIPTS, "motion-access.py")
flow = siblings.load(SCRIPTS, os.path.basename(FLOW))
access = siblings.load(SCRIPTS, os.path.basename(ACCESS))
with open(flow.TABLE, encoding="utf8") as fh:
    LINES = records.parse_table(fh.read())
V = {line.mode: line.value for line in LINES}


# guess, #477
SHADOWED_TIMEOUT_S = 60


class Table(unittest.TestCase):
    def test_every_check_has_a_line_and_a_run_318(self):
        self.assertEqual({line.mode for line in LINES}, set(records.CHECKS))
        self.assertEqual(set(flow.RUNS), set(records.CHECKS))

    def test_values_are_the_records_figures(self):
        self.assertEqual(V["frequent"], {"under": 150})
        self.assertEqual(V["carousel"]["least"], 5)
        self.assertEqual(V["carousel"]["wps"], 3)
        self.assertEqual(V["carousel"]["phone"], 600)
        self.assertEqual(
            (V["flash"]["field_w"], V["flash"]["field_h"], V["flash"]["share"]),
            (341, 256, 0.25),
        )

    def test_a_malformed_line_is_refused(self):
        for bad in (
            "vault.x | frequent | over 150",
            "vault.x | nosuch | none",
            "vault.x | frequent",
            "vault.parallax | replay | none",
            "vault.flicker-contrast | flicker | none",
        ):
            with self.subTest(bad=bad), self.assertRaises(records.TableError):
                records.parse_table(bad)

    def test_a_check_given_two_values_is_refused_unlike_one_value_twice(self):  # #553
        with self.assertRaisesRegex(records.TableError, r"line 2: frequent .* line 1"):
            records.parse_table(
                "vault.a | frequent | under 150\nvault.b | frequent | under 400"
            )

    def test_a_check_named_twice_at_one_value_is_kept(self):  # #553
        got = records.parse_table(
            "vault.a | frequent | under 150\nvault.b | frequent | under 150"
        )
        self.assertEqual([line.id for line in got], ["vault.a", "vault.b"])

    def test_a_bad_parts_or_table_flag_is_a_usage_error(self):
        bad = os.path.join(FIXTURES, "nosuch.table")
        for argv in (
            ["page.html", "--out", "o", "--parts", "p.json"],
            ["page.html", "--out", "o", "--records", "--table", bad],
            ["page.html", "--out", "o", "--brief", "loop=.x"],
            ["page.html", "--out", "o", "--records", "--brief", "loops=.x"],
        ):
            with (
                self.subTest(argv=argv),
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as caught,
            ):
                flow.parse(argv)
            self.assertEqual(caught.exception.code, 2)

    def test_records_without_numpy_or_pillow_exit_3_naming_it_and_its_install_477(
        self,
    ):
        for package in ("numpy", "PIL"):
            with self.subTest(package=package):
                done = self.shadowed(package)
                self.assertEqual(done.returncode, 3, done.stderr)
                self.assertIn(
                    f"{package} is missing — python3 -m pip install --only-binary :all: -r",
                    done.stderr,
                )

    def shadowed(self, package):
        with tempfile.TemporaryDirectory() as shadow:
            os.mkdir(os.path.join(shadow, package))
            with open(os.path.join(shadow, package, "__init__.py"), "w") as fh:
                fh.write(f"raise ImportError('shadowed', name={package!r})\n")
            return subprocess.run(
                [
                    sys.executable,
                    FLOW,
                    os.path.join(FIXTURES, "tier01-clean.html"),
                    "--out",
                    shadow,
                    "--records",
                ],
                capture_output=True,
                check=False,
                text=True,
                timeout=SHADOWED_TIMEOUT_S,
                env={**os.environ, "PYTHONPATH": shadow},
            )

    def test_a_check_needing_a_part_is_unmet_without_it(self):
        self.assertIn("carousel", records.missing("carousel", {}))
        self.assertIsNone(records.missing("carousel", {"carousel": ".c"}))


class Judgements(unittest.TestCase):
    def scrolls(self, **over):
        still = {"before": 0, "after": 0, "room": 500, "cancelled": ""}
        got = {
            "wheel": {**still, "after": 100},
            "key": {**still, "after": 400},
            "touch": {**still, "after": 120},
        }
        for name, read in over.items():
            got[name] = {**got[name], **read}
        return records.native_scroll_faults(got, V["native-scroll"])

    def test_a_native_scroll_by_wheel_key_and_touch_passes(self):
        self.assertEqual(self.scrolls(), [])
        self.assertEqual(self.scrolls(wheel={"after": 101}), [])

    def test_a_cancelled_or_misjudged_scroll_fails_naming_the_way_out(self):
        cancel = "drop the handler's preventDefault()"
        for name, read, words, fix in (
            (
                "wheel",
                {"after": 160},
                "moves the page 160 px",
                "by the wheel's own distance",
            ),
            ("wheel", {"cancelled": "wheel"}, "cancels the wheel turn", cancel),
            ("key", {"cancelled": "keydown PageDown"}, "cancels the Page Down", cancel),
            ("touch", {"cancelled": "touchmove"}, "cancels the touch drag", cancel),
            (
                "key",
                {"after": 0},
                "Page Down does not scroll",
                "let the browser scroll",
            ),
            (
                "touch",
                {"after": 0},
                "touch drag does not scroll",
                "let the browser scroll",
            ),
        ):
            with self.subTest(name=name, read=read):
                faults = self.scrolls(**{name: read})
                self.assertEqual(len(faults), 1)
                self.assertIn(words, faults[0]["detail"])
                self.assertIn(fix, faults[0]["fix"])

    def test_a_page_with_no_room_to_scroll_is_not_judged(self):
        none = {"room": 0, "after": 0}
        self.assertIsNone(self.scrolls(wheel=none, key=none, touch=none))

    def test_a_key_or_touch_scroll_is_judged_where_a_wheel_turn_has_no_room(self):
        self.assertEqual(self.scrolls(wheel={"room": 50, "after": 0}), [])
        short = {"room": 50, "after": 0}
        self.assertEqual(len(self.scrolls(wheel=short, key=short, touch=short)), 2)

    def track(self, kind, rate, steps):
        scrolls = [k * 100 for k in range(steps + 1)]
        return {
            "scrolls": scrolls,
            "elements": [
                {"label": "x", "kind": kind, "tops": [500 + rate * s for s in scrolls]}
            ],
        }

    def test_parallax_text_fails_and_an_image_passes(self):
        v = V["parallax"]
        need = int(v["steps"])
        faults, seen = records.parallax_faults(self.track("text", -0.6, need), v)
        self.assertEqual((len(faults), seen), (1, ["x"]))
        faults, seen = records.parallax_faults(self.track("image", -0.6, need), v)
        self.assertEqual((faults, seen), ([], ["x"]))

    def test_parallax_needs_its_run_of_steps(self):
        v = V["parallax"]
        faults, seen = records.parallax_faults(
            self.track("text", -0.6, int(v["steps"]) - 1), v
        )
        self.assertEqual((faults, seen), ([], []))
        for rate in (-1, 0, -1 + v["slack"] / 2):
            with self.subTest(rate=rate):
                self.assertEqual(
                    records.parallax_faults(self.track("text", rate, 10), v), ([], [])
                )

    def test_a_parallax_layer_that_animates_on_a_second_pass_replays(self):
        first = {"a": ["opacity"], "b": ["x"], "c": ["y"]}
        again = {"a": ["opacity"], "c": ["y"]}
        faults = records.replay_faults(first, again, ["a", "b"])
        self.assertEqual([f["subject"] for f in faults], ["a"])
        self.assertEqual(records.replay_faults({"a": ["opacity"]}, {}, ["a"]), [])

    def test_a_layer_smoothing_its_own_scroll_motion_is_no_replay(self):
        both = {"a": ["transform", "translate", "top"]}
        self.assertEqual(records.replay_faults(both, both, ["a"]), [])
        later = {"a": ["transform", "opacity"]}
        self.assertEqual(records.replay_faults(both, later, ["a"]), [])

    def test_motion_the_clock_starts_is_no_replay(self):
        ran = {
            "down": {"a": ["opacity"], "tick": ["opacity"]},
            "idle": {"tick": ["opacity"]},
            "again": {"a": ["opacity"], "tick": ["opacity"]},
        }
        self.assertEqual(records.replays(ran), ({"a": ["opacity"]}, {"a": ["opacity"]}))

    def carousel(self, **over):
        got = {
            "label": ".c",
            "phone_advances": False,
            "phone_width": 390,
            "frames": [
                {"from": 0, "words": 2},
                {"from": 5000, "words": 30},
                {"from": 15000, "words": 2},
            ],
            "hovered": False,
            "focused": False,
            "after_change": False,
            "control": "button",
        }
        return records.carousel_faults({**got, **over}, V["carousel"], 0.1)

    def test_a_frame_held_under_its_words_time_fails(self):
        self.assertEqual(self.carousel(), [])
        short = [
            {"from": 0, "words": 2},
            {"from": 5000, "words": 30},
            {"from": 14000, "words": 2},
        ]
        self.assertIn("30-word", self.carousel(frames=short)[0]["detail"])
        self.assertIn(
            "2-word",
            self.carousel(frames=[{"from": 0, "words": 2}, {"from": 4800, "words": 2}])[
                0
            ]["detail"],
        )

    def test_a_carousel_advancing_on_a_phone_hovered_focused_or_after_a_change_fails_once_each(
        self,
    ):
        for key in ("phone_advances", "hovered", "focused", "after_change"):
            with self.subTest(key=key):
                self.assertEqual(len(self.carousel(**{key: True})), 1)

    def test_the_loads_must_sit_either_side_of_the_phone_width(self):
        v = V["carousel"]
        self.assertIsNone(records.carousel_widths(390, 1920, v))
        self.assertIn("phone load", records.carousel_widths(600, 1920, v))
        self.assertIn("--viewport", records.carousel_widths(390, 599, v))

    def test_a_carousel_that_never_advances_has_only_its_phone_fault(self):
        self.assertEqual(
            self.carousel(frames=[{"from": 0, "words": 2}], hovered=True), []
        )

    def drag(self, end, path=None, velocity=-1000):
        got = {
            "label": "card",
            "snaps": [0, 300],
            "fling": {
                "at": 260,
                "velocity": velocity,
                "path": path or [260, 200, 100, end],
            },
        }
        return records.drag_faults(got, V["drag-release"])

    def test_drag_settles_where_its_projection_picks(self):
        self.assertAlmostEqual(records.projected(260, -1000, 0.998), 260 - 499)
        self.assertEqual(self.drag(0), [])
        missed = self.drag(300, [260, 280, 300])[0]
        self.assertIn("projection", missed["detail"])
        self.assertEqual(
            missed["fix"], "settle on the snap point nearest its projection, 0 px"
        )

    def test_rests_within_slack_count_as_one_snap_point(self):
        self.assertEqual(
            records.snap_points([300, 0, 1, 299.5, 150], 2), [0, 150, 299.5]
        )

    def test_a_fling_heads_for_the_farther_snap_point(self):
        self.assertEqual(records.fling_way([0, 300], 40), 1)
        self.assertEqual(records.fling_way([0, 300], 260), -1)

    def test_release_velocity_is_along_its_axis_and_zero_over_no_time(self):
        release = {"at": 60, "moves": [[0, 10, 50], [50, 30, 40]]}
        self.assertEqual(records.release_velocity(release, "left", 100), 400)
        self.assertEqual(records.release_velocity(release, "top", 100), -200)
        still = {"at": 5, "moves": [[5, 0, 0], [5, 9, 9]]}
        self.assertEqual(records.release_velocity(still, "top", 100), 0)

    def test_release_velocity_reads_only_the_horizon_before_the_release(self):
        release = {"at": 460, "moves": [[0, 0, 0], [400, 0, 0], [450, 50, 0]]}
        self.assertEqual(records.release_velocity(release, "left", 100), 1000)
        late = {"at": 650, "moves": release["moves"]}
        self.assertEqual(records.release_velocity(late, "left", 100), 0)

    def test_a_fling_serves_only_where_its_projection_picks_another_snap(self):
        fast = {"at": 260, "velocity": -1000}
        slow = {"at": 260, "velocity": -10}
        self.assertTrue(records.picks_another_snap([0, 300], fast, 0.998))
        self.assertFalse(records.picks_another_snap([0, 300], slow, 0.998))
        self.assertTrue(records.picks_another_snap([300], slow, 0.998))

    def test_a_slow_fling_still_names_a_bounce_but_not_where_it_settles(self):
        self.assertEqual(self.drag(0, [260, 200, 0], velocity=-10), [])
        bounce = self.drag(300, [260, 320, 300], velocity=10)
        self.assertEqual(len(bounce), 1)
        self.assertIn("bounce", bounce[0]["detail"])

    def test_a_release_that_overshoots_or_turns_back_fails_naming_the_bounce_or_the_turn(
        self,
    ):
        bounce = self.drag(0, [260, 100, -20, 0])[0]
        self.assertIn("bounce", bounce["detail"])
        self.assertIn("no bounce", bounce["fix"])
        turned = self.drag(300, [260, 260, 290, 300], velocity=1000)
        self.assertEqual(turned, [])
        back = self.drag(0, [260, 260, 290, 150, 0])[0]
        self.assertIn("turns back", back["detail"])
        self.assertEqual(back["fix"], "start the settle from the release velocity")

    def test_hover_or_press_motion_of_150_ms_or_more_fails(self):
        v = V["frequent"]
        faults = records.frequent_faults(
            [
                {"label": "a", "state": "hover", "motion": records.ENDS, "ms": 149},
                {"label": "b", "state": "press", "motion": records.ENDS, "ms": 150},
                {"label": "c", "state": "hover", "motion": records.ENDLESS},
                {"label": "d", "state": "keyboard", "motion": records.ENDS, "ms": 400},
            ],
            v,
        )
        self.assertEqual([f["subject"] for f in faults], ["b", "c", "d"])
        self.assertEqual(
            faults[2]["detail"],
            "opened from the keyboard, its motion runs 400 ms, not under 150 ms",
        )

    def test_each_rule_and_script_animation_outside_update_fast_fails(self):
        got = {
            "rules": [{"where": "s: .a", "sets": "transition opacity"}],
            "scripted": [{"label": "div"}],
        }
        self.assertEqual(len(records.slow_update_faults(got)), 2)

    def test_a_loop_the_brief_does_not_name_ends_inside_its_limit_945(self):
        def faults(**over):
            loop = {
                "label": "i",
                "endless": False,
                "long": False,
                "stopped": False,
                "ms": 5000,
                "named": False,
                "offScreen": False,
                "hidden": False,
                "endsHidden": False,
            }
            return [
                f["detail"]
                for f in motion_access.loop_faults([{**loop, **over}], V["loop-end"])
            ]

        self.assertEqual(faults(), [])
        self.assertEqual(faults(ms=5100, long=True), ["repeats for 5.1 s"])
        self.assertEqual(
            faults(endless=True, long=True, ms=None), ["repeats without end"]
        )
        self.assertEqual(faults(endless=True, long=True, ms=None, named=True), [])
        self.assertEqual(
            faults(endless=True, long=True, ms=None, named=True, hidden=True),
            ["goes on in a hidden tab"],
        )

    def test_an_entering_part_the_page_lacks_is_listed_not_failed_945(self):
        whole = {"opacity": 1, "placed": ["transform"], "pulses": False}
        part = [{"label": "p", "chain": [{"state": whole}]}]

        def read(got):
            return motion_access.entrance_faults(
                part, [got], "with script off", "show it"
            )

        self.assertEqual(read(None), ([], ["p"]))
        self.assertEqual(read({"at": 0, **whole}), ([], []))
        self.assertEqual(
            read({"at": 0, "opacity": 0.4, "placed": ["transform"], "pulses": False})[
                0
            ][0]["detail"],
            "is at opacity 0.4 with script off",
        )
        self.assertEqual(
            read({"at": 0, "opacity": 1, "placed": [], "pulses": False})[0][0][
                "detail"
            ],
            "is off its final place (transform) with script off",
        )

    def test_a_fault_outranks_not_judged_which_outranks_a_pass(self):
        lines = [
            records.Line("r1", "frequent", None, "r1 | frequent"),
            records.Line("r2", "carousel", None, "r2 | carousel"),
            records.Line("r3", "flash", None, "r3 | flash"),
            records.Line("r4", "slow-update", None, "r4 | slow-update"),
        ]
        answer = records.Answer
        got = records.answers(
            lines,
            {
                "frequent": answer([1], True, None),
                "carousel": answer(None, False, "why"),
                "flash": answer([], True, None),
                "slow-update": answer([], False, None),
            },
        )
        self.assertEqual(
            got, {"r1": "fail", "r2": "not judged", "r3": "pass", "r4": "no match"}
        )
        both = [
            records.Line("r5", "parallax", None, "r5 | parallax"),
            records.Line("r5", "replay", None, "r5 | replay"),
        ]
        self.assertEqual(
            records.answers(
                both,
                {
                    "parallax": answer([], True, None),
                    "replay": answer(None, False, "why"),
                },
            ),
            {"r5": "not judged"},
        )


class Sweeps(unittest.TestCase):
    def test_each_page_opens_at_its_own_scroll_and_the_dwells_overlap_849(self):
        clock, log = [0.0], []
        timer_ms = 4000

        class Page:
            def __init__(self, name):
                self.name = name
                log.append(("open " + name, clock[0]))

            def evaluate(self, js, arg=None):
                if js == motion_access.TIMERS_JS:
                    return timer_ms
                if js == motion_access.BUSY_JS:
                    return False
                return [0, 700]

            def wait_for_timeout(self, ms):
                clock[0] += ms / 1000

        def read(page):
            log.append((page.name, clock[0]))
            return page.name.upper()

        got = motion_access.sweep_together(
            ((Page(name), read) for name in "abc"),
            cap_ms=1000,
            clock=lambda: clock[0],
        )
        self.assertEqual(got, ["A", "B", "C"])
        self.assertEqual(
            [event for event, _ in log],
            ["open a", "a", "open b", "b", "open c", "c", "a", "b", "c"],
        )
        stop, dwell = motion_access.POLL_MS / 1000, timer_ms / 1000
        for name in "abc":
            stopped, dwelt = [at for seen, at in log if seen == name]
            self.assertGreaterEqual(dwelt - stopped, dwell)
        self.assertLess(clock[0], 2 * dwell + 6 * stop)

    def test_a_clocked_page_gets_its_page_time_without_the_real_wait_1119(self):
        waits, advanced = [], []

        class Page:
            def evaluate(self, js, arg=None):
                if js == motion_access.TIMERS_JS:
                    return 0
                return False if js == motion_access.BUSY_JS else [0, 700]

            def wait_for_timeout(self, ms):
                waits.append(ms)

        motion_access.sweep_together(
            [
                (
                    Page(),
                    lambda page: None,
                    None,
                    lambda ms, stride=0: advanced.append((ms, stride)),
                )
            ],
            cap_ms=1000,
            clock=lambda: 0,
        )
        self.assertGreater(sum(ms for ms, _ in advanced), 10000)
        self.assertLess(sum(ms for ms, stride in advanced if not stride), 5000)
        self.assertLess(sum(waits), 2 * motion_access.DWELL_MS)


def strobe(hz, *, seconds=2, size=(48, 64), fps=60, colours=((0, 0, 0), (1, 1, 1))):
    t = np.arange(0, seconds, 1 / fps)
    on = (t * hz * 2).astype(int) % 2
    rgb = np.empty((len(t), *size, 3))
    rgb[on == 0], rgb[on == 1] = colours
    return rgb, t


def flash_faults(rgb, times, px, v):
    return records.flash_faults(records.transitions(rgb, v), times, px, v)


class Flash(unittest.TestCase):
    v = V["flash"]

    def test_three_flashes_a_second_pass_and_more_fail(self):
        for hz, fails in ((3, False), (3.5, True), (10, True)):
            with self.subTest(hz=hz):
                self.assertEqual(bool(flash_faults(*strobe(hz), 16, self.v)), fails)

    def test_a_small_change_is_no_transition(self):
        rgb, t = strobe(10, colours=((0.5, 0.5, 0.5), (0.55, 0.55, 0.55)))
        self.assertEqual(flash_faults(rgb, t, 16, self.v), [])

    def test_a_flash_between_two_bright_states_is_none(self):
        rgb, t = strobe(10, colours=((0.92, 0.92, 0.92), (1, 1, 1)))
        self.assertEqual(flash_faults(rgb, t, 16, self.v), [])

    def test_a_saturated_red_flash_with_little_luminance_change_fails_as_a_red_flash(
        self,
    ):
        rgb, t = strobe(10, colours=((0.8, 0, 0), (0, 0, 0.8)))
        self.assertEqual({f["kind"] for f in flash_faults(rgb, t, 16, self.v)}, {"red"})

    def test_a_flash_under_a_quarter_of_the_field_passes(self):
        px = 4
        fh, fw = round(self.v["field_h"] / px), round(self.v["field_w"] / px)
        side = int((self.v["share"] * fh * fw) ** 0.5)
        for n, fails in ((side - 1, False), (side + 2, True)):
            rgb, t = strobe(10, size=(fh, fw))
            rgb[:, n:, :] = 0
            rgb[:, :, n:] = 0
            with self.subTest(n=n):
                self.assertEqual(bool(flash_faults(rgb, t, px, self.v)), fails)


# measured, #955: at 26 fps, the speed that catches a judge with no averaging
TEXT_PX_S = 400


def sliding_text(fps):
    line = Image.new("L", (3000, 140), 255)
    ImageDraw.Draw(line).text(
        (0, 0), "Millimi" * 6, font=ImageFont.load_default(120), fill=0, stroke_width=3
    )
    t = np.arange(0, 2, 1 / fps)
    rgb = [
        line.crop((x, 0, x + 600, 140)).resize(
            (600 // flow.CELL_PX, 140 // flow.CELL_PX), Image.BOX
        )
        for x in (int(TEXT_PX_S * at) for at in t)
    ]
    return np.repeat(np.stack(rgb)[..., None] / 255, 3, -1), t


class Flicker(unittest.TestCase):
    v = V["flash"]

    def steady(self, rgb, times):
        found, _ = records.flickers(
            records.transitions(rgb, self.v), times, flow.CELL_PX, self.v
        )
        return {(x, y) for f in found for x, y in f["points"]}

    def test_text_sliding_past_is_no_flicker_at_any_film_rate_955(self):
        for fps in (60, 30, 26, 15):
            with self.subTest(fps=fps):
                self.assertEqual(len(self.steady(*sliding_text(fps))), 0)

    def test_dots_blinking_near_each_other_are_each_a_flicker_955(self):
        for name, dots in {
            "in turn": ((10, 0), (10, 0.5)),
            "at two rates": ((4, 0), (8, 0)),
            "staggered": ((5, 0), (5, 1 / 3), (5, 2 / 3)),
        }.items():
            for fps, ground in itertools.product((60, 30), ("still", "cut", "pulsing")):
                t = np.arange(0, 2, 1 / fps)
                rgb = np.ones((len(t), 30, 64, 3))
                rgb[
                    {"still": t < 0, "cut": t >= 1, "pulsing": t % 1 >= 0.5}[ground]
                ] = 0.6
                for i, (hz, lag) in enumerate(dots):
                    on = (t * hz + lag) % 1 >= 0.5
                    rgb[:, 10:14, 10 + 5 * i : 14 + 5 * i] = on[:, None, None, None]
                with self.subTest(name=name, fps=fps, ground=ground):
                    self.assertEqual(
                        {
                            int(x / flow.CELL_PX - 10) // 5
                            for x, _ in self.steady(rgb, t)
                        },
                        set(range(len(dots))),
                    )

    def test_a_picture_is_read_once_per_change_and_keeps_its_time_1096_paired_with_test_a_small_change_is_no_transition(
        self,
    ):
        def png(grey):
            out = io.BytesIO()
            Image.new("RGB", (8, 8), (grey,) * 3).save(out, "PNG")
            return base64.b64encode(out.getvalue()).decode()

        rgb, times = records.read_pictures(
            [None, png(60), None, png(60), png(180)],
            {"width": 8, "height": 8},
            4,
            flow.stepped.FRAME_MS,
        )
        self.assertEqual([round(t * 60) for t in times], [1, 4])
        self.assertEqual([round(g * 255) for g in rgb[:, 0, 0, 0]], [60, 180])


def table_of(where, *checks):
    path = os.path.join(where, "-".join(checks) + ".table")
    with (
        open(flow.TABLE, encoding="utf8") as src,
        open(path, "w", encoding="utf8") as fh,
    ):
        for raw in src:
            fields = raw.split("|")
            if (
                not raw.lstrip().startswith("#")
                and len(fields) == 3
                and fields[1].strip() in checks
            ):
                fh.write(raw)
    return path


# guess, #318
RUN_TIMEOUT_S = 240


def run(page, out, *extra, script=FLOW, parts="tier01-parts.json"):
    done = child.run(
        [
            sys.executable,
            script,
            page,
            "--out",
            out,
            "--records",
            "--parts",
            os.path.join(FIXTURES, parts),
            *extra,
        ],
        timeout=RUN_TIMEOUT_S,
    )
    with open(os.path.join(out, "motion.json"), encoding="utf8") as fh:
        return done.returncode, json.load(fh)["records"], done.stdout


PLANTS = {
    "vault.native-scroll": ["the page"],
    "vault.parallax": ["h2.drift", "div.layer.reveal"],
    "vault.carousel-timing": [".carousel"],
    "vault.flash-limit": ["div.strobe"],
    "vault.drag-release": [".card"],
    "vault.motion-frequency": [
        "button.buy",
        "button.menu",
        "button.search",
        "summary",
        "button.tip-open",
    ],
    "vault.slow-update": [".note"],
    "vault.motion-base": [".spinner", "h2.drift"],
    "vault.flicker-contrast": ["div.dot", "div.strobe"],
    "vault.loop-end": ["div.spinner"],
    "vault.entrance-visible": ["div.layer.reveal", "p.enter"],
}


FIXES = {
    "vault.native-scroll": ["drop the handler's preventDefault()"],
    "vault.parallax": [
        "scroll the text at the page's own speed",
        "run it once and leave it at its end state",
    ],
    "vault.carousel-timing": [
        "turn auto-advance off under 600 px",
        "hold each frame 5 s or its words ÷ 3 s",
        "pause it while hovered",
        "pause it while focused",
        "stop auto-advancing once the visitor changes frame",
    ],
    "vault.flash-limit": ["flash at most 3 times in any second"],
    "vault.drag-release": [],
    "vault.motion-frequency": ["end it under 150 ms, or drop it"],
    "vault.slow-update": ["move it inside @media (update: fast)"],
    "vault.motion-base": [
        "move it inside @media (prefers-reduced-motion: no-preference)",
        "start it only where matchMedia('(prefers-reduced-motion: no-preference)') matches",
    ],
    "vault.flicker-contrast": ["slow it to 3 flashes in any second"],
    "vault.loop-end": ["end it within 5 s on a complete frame"],
    "vault.entrance-visible": ["leave it visible in the base styles"],
}


def page_runs(where):
    return {
        "fault": (os.path.join(FIXTURES, "tier01-fault.html"),),
        "clean": (
            os.path.join(FIXTURES, "tier01-clean.html"),
            "--brief",
            "loop=.spinner",
        ),
        "access-fault": (
            os.path.join(FIXTURES, "access-fault.html"),
            "--brief",
            "loop=.brand",
            "--table",
            table_of(where, "motion-base", "loop-end", "entrance", "slow-update"),
        ),
        "access-clean": (
            os.path.join(FIXTURES, "access-clean.html"),
            "--brief",
            "loop=.brand",
            "--table",
            table_of(where, "motion-base", "loop-end", "entrance"),
        ),
        "flicker": (
            os.path.join(FIXTURES, "flicker.html"),
            "--table",
            table_of(where, "flash", "flicker"),
        ),
        "keys": (
            os.path.join(FIXTURES, "scrolljack-keys.html"),
            "--table",
            table_of(where, "native-scroll"),
        ),
        "map": (
            os.path.join(FIXTURES, "touch-map.html"),
            "--table",
            table_of(where, "native-scroll"),
        ),
        "narrow": (
            os.path.join(FIXTURES, "tier01-clean.html"),
            "--viewport",
            "500x800",
            "--table",
            table_of(where, "carousel"),
        ),
        "late-edge": (
            os.path.join(FIXTURES, "tier01-clean.html"),
            "--table",
            table_of(where, "carousel"),
        ),
        "late-built": (
            os.path.join(FIXTURES, "carousel-late-built.html"),
            "--table",
            table_of(where, "carousel"),
        ),
        "smooth": (
            os.path.join(FIXTURES, "carousel-smooth.html"),
            "--table",
            table_of(where, "carousel"),
        ),
        "slow": (
            os.path.join(FIXTURES, "slow-script.html"),
            "--table",
            table_of(where, "slow-update"),
        ),
        "late": (
            os.path.join(FIXTURES, "tier01-clean.html"),
            "--table",
            table_of(where, "drag-release"),
        ),
        "drift": (
            os.path.join(FIXTURES, "scroll-smoothed-drift.html"),
            "--table",
            table_of(where, "parallax"),
        ),
        "timer": (
            os.path.join(FIXTURES, "scroll-timer-drift.html"),
            "--table",
            table_of(where, "parallax"),
        ),
        "snap": (
            os.path.join(FIXTURES, "scroll-timer-snap.html"),
            "--table",
            table_of(where, "parallax"),
        ),
        "ticker": (
            os.path.join(FIXTURES, "scroll-timer-ticker.html"),
            "--table",
            table_of(where, "parallax"),
        ),
        "rest": (
            os.path.join(FIXTURES, "tier01-fault.html"),
            "--table",
            table_of(where, "drag-release"),
        ),
        "lag": (
            os.path.join(FIXTURES, "tier01-fault.html"),
            "--table",
            table_of(where, "drag-release"),
        ),
    }


PAGE_OPTIONS = {
    "late": {"script": LATE_INPUT},
    "late-edge": {"script": LATE_EDGE},
    "rest": {"parts": "tier01-rest-parts.json"},
    "lag": {"parts": "tier01-lag-parts.json"},
}


def fixture_url(name):
    return "file://" + os.path.abspath(os.path.join(FIXTURES, f"tier01-{name}.html"))


def pause_job(url, init=None, watch_ms=access.WATCH_MS, carousels=()):
    return {
        "url": url,
        "init": init,
        "watch_ms": watch_ms,
        "carousels": list(carousels),
    }


def without_pause(script):
    return f"addEventListener('DOMContentLoaded', () => {{ document.querySelector('.pause').remove(); {script} }});"


PAST_MS = 500  # guess, #628
LATE_PAINT_MS = 500  # guess, #922
LATE_MS = access.prelude.LONG_MS + PAST_MS
PAST_ROTATE_MS = access.PAUSE_WINDOW[1] + PAST_MS
LATER_MS = access.prelude.LONG_MS + access.keys.ROTATE_MS + 4 * PAST_MS
DEBOUNCED = "addEventListener('resize', () => setTimeout(() => requestAnimationFrame(() => %s.setAttribute('data-w', String(Math.random()))), 50));"  # guess, #646
TALL_PX = 3000  # guess, #647: past the 720 px window of a default context
TALL = f"document.head.insertAdjacentHTML('beforeend', '<style>.carousel {{ height: {TALL_PX}px; }}</style>');"
STOPS_EVERYTHING = """
  const intervals = [], set = window.setInterval;
  window.setInterval = function (...a) { const id = set.apply(this, a); intervals.push(id); return id; };
  addEventListener('DOMContentLoaded', () => document.querySelector('.pause').addEventListener('click', () => {
    intervals.forEach((id) => clearInterval(id));
    document.querySelector('.carousel').dispatchEvent(new Event('focusin'));
  }));
"""
CLEAN_FIRST_SLIDE_HOLD_MS = 5000
FIRST_SLIDE_TURN_MS = access.prelude.LONG_MS + PAST_MS // 2
FIRST_SLIDE_HELD = f"""const wait = window.setTimeout;
window.setTimeout = function (fn, t, ...a) {{ return wait.call(this, fn, t === {CLEAN_FIRST_SLIDE_HOLD_MS} ? {FIRST_SLIDE_TURN_MS} : t, ...a); }};"""
PAUSE_JOBS = {
    "fault": pause_job(fixture_url("fault")),
    "clean": pause_job(fixture_url("clean")),
    "stops": pause_job(fixture_url("clean"), STOPS_EVERYTHING),
    "late": pause_job(fixture_url("clean"), watch_ms=LATE_MS),
    "debounced": pause_job(
        fixture_url("clean"),
        without_pause(DEBOUNCED % "document.querySelector('.lane')"),
        LATE_MS,
    ),
    "onresize": pause_job(
        fixture_url("clean"),
        without_pause(
            "document.body.onresize = () => document.querySelector('.lane').setAttribute('data-w', String(Math.random()));"
        ),
        LATE_MS,
    ),
    "past-rotate": pause_job(
        fixture_url("clean"),
        without_pause(
            f"setTimeout(() => {{ document.querySelector('.lane').setAttribute('data-late', 'on'); console.log('late'); }}, {PAST_ROTATE_MS});"
        ),
        LATER_MS,
    ),
    "tall": pause_job(
        fixture_url("clean"), without_pause(TALL), carousels=[".carousel"]
    ),
    "tall-handler": pause_job(
        fixture_url("clean"),
        without_pause(TALL + DEBOUNCED % "document.body"),
        carousels=[".carousel"],
    ),
    "turning": pause_job(
        fixture_url("clean"), FIRST_SLIDE_HELD, LATE_MS, carousels=[".carousel"]
    ),
    "interval": pause_job(
        "data:text/html,"
        + f"<p>Hostel</p><script>setInterval(() => {{}}, {PAST_ROTATE_MS});</script>",
        watch_ms=LATER_MS,
    ),
}
PARALLEL = 4  # measured 156 s, #654
PAUSE_TIMEOUT_S = 240  # guess, #760: its 11 jobs measured 27 to 34 s in all
SCRATCH = tempfile.TemporaryDirectory()
FUTURES = {}
PAUSE_RUN = os.path.basename(PAUSE_HELPER)
POOL = concurrent.futures.ThreadPoolExecutor(PARALLEL)


@functools.cache
def runs():
    return page_runs(SCRATCH.name)


def page(name):
    fixture, *extra = runs()[name]
    return run(
        fixture,
        os.path.join(SCRATCH.name, name),
        *extra,
        **PAGE_OPTIONS.get(name, {}),
    )


def pause():
    return child.run(
        [sys.executable, PAUSE_HELPER, json.dumps(PAUSE_JOBS)],
        timeout=PAUSE_TIMEOUT_S,
    )


def started(name):
    if name not in FUTURES:
        job = (pause,) if name == PAUSE_RUN else (page, name)
        FUTURES[name] = POOL.submit(*job)
    return FUTURES[name]


DONE = child.Fetched(lambda name: started(name).result(), ahead=FUTURES)


def start_runs():
    longest = ("fault", "clean") if child.SELECTED else ("fault", "clean", PAUSE_RUN)
    rest = [n for n in runs() if n not in longest]
    for name in child.wanted((*longest, *rest)):
        started(name)


def tearDownModule():
    for future in FUTURES.values():
        future.cancel()
    concurrent.futures.wait(FUTURES.values())
    SCRATCH.cleanup()


def write_part_table(path):
    with open(path, "w", encoding="utf8") as fh:
        fh.write(
            "vault.carousel-timing | carousel | "
            + "phone under 600, at least 5 s, words per second 3, watch 30 s\n"
        )
        fh.write("vault.drag-release | drag-release | deceleration 0.998, slack 2\n")


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        start_runs()

    def test_the_fault_page_names_every_plant(self):
        code, got, out = DONE["fault"]
        self.assertEqual(code, 1, out)
        self.assertEqual(set(got), set(PLANTS))
        for rid, subjects in PLANTS.items():
            with self.subTest(record=rid):
                self.assertEqual(got[rid]["answer"], "fail", out)
                for s in subjects:
                    self.assertTrue(
                        any(s in f["subject"] for f in got[rid]["faults"]),
                        f"{rid} missed {s}: {out}",
                    )

    def test_the_fault_page_prints_each_fault_with_its_way_out(self):
        _, got, out = DONE["fault"]
        for rid, fixes in FIXES.items():
            with self.subTest(record=rid):
                printed = [
                    f"{f['subject']}: {f['detail']}. Fix: {f['fix']}."
                    for f in got[rid]["faults"]
                ]
                for line in printed:
                    self.assertIn(line, out)
                for fix in fixes:
                    self.assertTrue(
                        any(f"Fix: {fix}" in line for line in printed),
                        f"{rid} printed no {fix!r}: {out}",
                    )

    def test_the_fault_page_names_each_carousel_fault(self):
        details = " | ".join(
            f["detail"] for f in DONE["fault"][1]["vault.carousel-timing"]["faults"]
        )
        for part in (
            "at phone width",
            "holds a",
            "while hovered",
            "while focused",
            "after the visitor",
        ):
            with self.subTest(part=part):
                self.assertIn(part, details)

    def test_the_clean_page_names_nothing(self):
        code, got, out = DONE["clean"]
        self.assertEqual(code, 0, out)
        for rid in PLANTS:
            with self.subTest(record=rid):
                self.assertEqual(got[rid]["answer"], "pass", out)

    def test_scrolling_a_card_under_the_pointer_is_no_move_of_its_own_478_paired_with_the_clean_page_names_nothing(
        self,
    ):
        _, got, out = DONE["fault"]
        self.assertEqual(got["vault.drag-release"]["not_judged"], [], out)

    def test_late_input_is_not_read_into_the_clean_pages_fling_478_510_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["late"]
        self.assertEqual(code, 0, out)
        self.assertEqual(got["vault.drag-release"]["answer"], "pass", out)

    def test_a_settle_from_rest_on_the_projected_snap_passes_the_script_428_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["rest"]
        self.assertEqual(code, 0, out)
        self.assertEqual(got["vault.drag-release"]["answer"], "pass", out)

    def test_a_card_following_the_pointer_late_is_read_at_its_held_rest_730_paired_with_test_a_settle_from_rest_on_the_projected_snap_passes_the_script_428_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["lag"]
        self.assertEqual(code, 1, out)
        faults = got["vault.drag-release"]["faults"]
        self.assertTrue(any(".lag-card" in f["subject"] for f in faults), out)

    def test_a_drift_the_scroll_starts_late_is_read_once_it_settles_750_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["drift"]
        self.assertEqual(code, 1, out)
        faults = got["vault.parallax"]["faults"]
        self.assertTrue(any("h2.drift" in f["subject"] for f in faults), out)

    def test_a_drift_a_timer_starts_after_the_scroll_is_read_once_it_has_run_762_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["timer"]
        self.assertEqual(code, 1, out)
        faults = got["vault.parallax"]["faults"]
        self.assertTrue(any("h2.drift" in f["subject"] for f in faults), out)

    def test_a_snap_a_timer_scrolls_is_no_drift_762_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["snap"]
        self.assertEqual(code, 0, out)
        self.assertEqual(got["vault.parallax"]["faults"], [], out)

    def test_a_pages_own_timer_loop_is_no_drift_762_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        code, got, out = DONE["ticker"]
        self.assertEqual(code, 0, out)
        self.assertEqual(got["vault.parallax"]["faults"], [], out)

    def test_a_part_record_without_parts_is_not_judged(self):
        tmp = os.path.join(SCRATCH.name, "bare")
        table = os.path.join(SCRATCH.name, "parts.table")
        write_part_table(table)
        with contextlib.redirect_stdout(io.StringIO()):
            code = flow.main(
                [
                    os.path.join(FIXTURES, "tier01-fault.html"),
                    "--out",
                    tmp,
                    "--records",
                    "--table",
                    table,
                ]
            )
        with open(os.path.join(tmp, "motion.json"), encoding="utf8") as fh:
            written = json.load(fh)
        got = written["records"]
        self.assertEqual(code, 0)
        self.assertEqual({r["answer"] for r in got.values()}, {"not judged"})
        self.assertEqual(
            written["answers"], {rid: r["answer"] for rid, r in got.items()}
        )
        self.assertIn("run_at", written)
        self.assertEqual(
            written["url"], "file://" + os.path.join(FIXTURES, "tier01-fault.html")
        )
        self.assertEqual(written["table"], table)
        self.assertEqual(
            got["vault.carousel-timing"]["not_judged"],
            ["carousel: no carousel part declared, by selector or null (--parts)"],
        )
        self.assertEqual(
            got["vault.drag-release"]["not_judged"],
            [
                "drag-release: no bottom-sheet or card part declared, by selector or null (--parts)"
            ],
        )

    def test_a_part_declared_null_is_no_match_1015_paired_with_test_a_part_record_without_parts_is_not_judged(
        self,
    ):
        table = os.path.join(SCRATCH.name, "null.table")
        write_part_table(table)
        card = "drag-release: no card part declared, by selector or null (--parts)"
        for name, parts, drag, why in (
            ("all-null", ("carousel", "bottom-sheet", "card"), "no match", []),
            ("card-undeclared", ("carousel", "bottom-sheet"), "not judged", [card]),
        ):
            with self.subTest(name):
                out = os.path.join(SCRATCH.name, name)
                declared = os.path.join(SCRATCH.name, name + ".json")
                with open(declared, "w", encoding="utf8") as fh:
                    json.dump({"declared": dict.fromkeys(parts)}, fh)
                page = os.path.join(FIXTURES, "tier01-fault.html")
                with contextlib.redirect_stdout(io.StringIO()):
                    code = flow.main(
                        [page, "--out", out, "--records", "--table", table]
                        + ["--parts", declared]
                    )
                with open(os.path.join(out, "motion.json"), encoding="utf8") as fh:
                    written = json.load(fh)
                self.assertEqual(code, 0)
                self.assertEqual(
                    written["answers"],
                    {"vault.carousel-timing": "no match", "vault.drag-release": drag},
                )
                self.assertEqual(
                    written["records"]["vault.drag-release"]["not_judged"], why
                )

    def test_a_cancelled_key_and_touch_scroll_fail(self):
        code, got, out = DONE["keys"]
        self.assertEqual(code, 1, out)
        details = " | ".join(f["detail"] for f in got["vault.native-scroll"]["faults"])
        self.assertIn("cancels the Page Down (keydown PageDown)", details)
        self.assertIn("cancels the touch drag (touchmove)", details)
        self.assertNotIn("wheel", details)

    def test_a_touch_on_a_part_that_pans_itself_is_not_judged(self):
        code, got, out = DONE["map"]
        self.assertEqual(code, 0, out)
        self.assertEqual(got["vault.native-scroll"]["faults"], [])

    def test_a_carousel_read_narrower_than_its_phone_width_is_not_judged(self):
        _, got, out = DONE["narrow"]
        self.assertEqual(
            got["vault.carousel-timing"]["not_judged"],
            [
                "carousel: the viewport is 500 px wide, under the 600 px the wide load needs (--viewport)"
            ],
            out,
        )

    def test_a_late_read_of_one_frame_edge_still_passes_the_clean_carousel_697_paired_with_test_a_carousel_built_after_load_is_still_timed_697(
        self,
    ):
        code, got, out = DONE["late-edge"]
        self.assertIn("late edge planted", out)
        self.assertEqual(code, 0, out)
        self.assertEqual(got["vault.carousel-timing"]["answer"], "pass", out)

    def test_a_carousel_built_after_load_is_still_timed_697(self):
        code, got, out = DONE["late-built"]
        self.assertEqual(code, 1, out)
        self.assertIn(
            "holds a 2-word frame 2.0 s",
            " | ".join(f["detail"] for f in got["vault.carousel-timing"]["faults"]),
            out,
        )

    def test_a_carousel_turned_by_a_smooth_scroll_is_timed_696(self):
        code, got, out = DONE["smooth"]
        self.assertEqual(code, 1, out)
        self.assertIn(
            "holds a 2-word frame 2.0 s",
            " | ".join(f["detail"] for f in got["vault.carousel-timing"]["faults"]),
            out,
        )

    def test_a_script_animation_a_slow_screen_still_runs_fails(self):
        code, got, out = DONE["slow"]
        self.assertEqual(code, 1, out)
        self.assertEqual(
            [f["subject"] for f in got["vault.slow-update"]["faults"]], ["div.pulse"]
        )
        self.assertIn("Fix: skip it where matchMedia('(update: slow)') matches.", out)

    def subjects(self, name, rid):
        _, got, out = DONE[name]
        return [f["subject"].split(" > ")[-1] for f in got[rid]["faults"]], out

    def test_a_length_held_in_a_custom_property_is_read_945(self):
        found, out = self.subjects("access-fault", "vault.slow-update")
        self.assertIn("the page's <style>: .slid", found, out)

    def test_each_move_that_plays_with_neither_motion_value_matched_fails_945(self):
        found, out = self.subjects("access-fault", "vault.motion-base")
        rules = (
            "html",
            ".slid",
            ".grows",
            ".opens",
            ".negated",
            ".either",
            ".nested",
            ".own",
            ".doubled",
            ".hops",
            "u",
            ".drawer",
            ".track",
            ".utility",
            ".blurred",
            ".flown",
            ".wiped",
        )
        self.assertEqual(
            found,
            [f"the page's <style>: {s}" for s in rules]
            + [
                "div.box.nudged:nth-of-type(1)",
                "p.steered:nth-of-type(13)",
                "div.box.framed:nth-of-type(2)",
            ],
            out,
        )

    def test_a_long_loop_a_named_loop_that_never_stops_and_one_left_hidden_fail_945(
        self,
    ):
        _, got, out = DONE["access-fault"]
        details = [f["detail"] for f in got["vault.loop-end"]["faults"]]
        self.assertEqual(
            details,
            [
                "repeats for 8.0 s, and goes on off screen and in a hidden tab",
                "goes on off screen and in a hidden tab",
                "comes to rest hidden",
            ],
            out,
        )

    def test_an_entrance_hidden_without_script_or_without_its_animation_fails_945(self):
        _, got, out = DONE["access-fault"]
        self.assertEqual(
            {
                f["subject"].split(" > ")[-1].split(":")[0]: f["detail"]
                for f in got["vault.entrance-visible"]["faults"]
            },
            {
                "p.wiped.in": "is off its final place (clip-path) with script off",
                "p.drawn": "is hidden with script off",
                "p.flown.in": "is hidden with script off",
                "p.late.in": "is hidden with script off",
                "b.cell.lost": "is hidden with script off",
                "p.enter": "is hidden with every animation and transition removed",
            },
            out,
        )

    def run_page(self, record, body, *brief):
        page = os.path.join(SCRATCH.name, f"{record}.html")
        with open(page, "w", encoding="utf8") as fh:
            fh.write(
                "<!doctype html><style>@keyframes k { 50% { opacity: 0.5; } }</style>"
                + body
            )
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = flow.main(
                [page, "--out", os.path.join(SCRATCH.name, record), "--records"]
                + ["--table", table_of(SCRATCH.name, record), *brief]
            )
        return code, out.getvalue(), err.getvalue()

    LOOP = "<style>p { animation: k 1s infinite; }</style><p class='on'>On</p>"

    def test_an_entrance_is_matched_past_a_sibling_script_removed_955(self):
        code, out, err = self.run_page(
            "entrance",
            "<style>div { width: 40px; height: 40px; background: #000; } .faint { opacity: 0.5; }</style>"
            "<div class='box gone'></div><div class='box faint'></div><div class='box moved'></div>"
            "<script>document.querySelector('.gone').remove();"
            "document.querySelector('.moved').animate([{ transform: 'none' }, { transform: 'translateX(20px)' }], 400)</script>",
        )
        self.assertEqual(code, 0, out + err)
        self.assertIn("vault.entrance-visible: pass", out)

    def reveal(self, script, css=""):
        return self.run_page(
            "entrance",
            "<style>section { height: 900px; } .js .reveal { opacity: 0; } .js .reveal.in { opacity: 1; }"
            "@media (prefers-reduced-motion: no-preference) { .js .reveal { transition: opacity 0.4s; } }"
            f"{css}</style><script>document.documentElement.classList.add('js')</script>"
            "<section><h1>Top</h1></section><p class='reveal'>Hidden</p>"
            "<script>const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;"
            "const show = () => { const o = new IntersectionObserver((es) => es.forEach("
            "(e) => e.isIntersecting && e.target.classList.add('in')));"
            "document.querySelectorAll('.reveal').forEach((e) => o.observe(e)); };"
            f"{script}</script>",
        )

    def test_an_entrance_left_hidden_under_reduced_motion_fails_802(self):
        code, out, err = self.reveal("if (!reduced) show();")
        self.assertEqual(code, 1, out + err)
        self.assertIn("p.reveal", out)
        self.assertIn("is hidden under reduced motion", out)
        self.assertIn("show the part when the entrance is skipped", out)

    def test_an_entrance_shown_to_every_visitor_passes_802(self):
        fade = (
            "@media (prefers-reduced-motion: reduce) { .js .reveal, .js .reveal.in"
            " { opacity: 1; animation: fade 0.3s; } } @keyframes fade { from { opacity: 0; } }"
        )
        for name, script, css in (
            ("observer", "show();", ""),
            ("fade", "if (!reduced) show();", fade),
        ):
            with self.subTest(name):
                code, out, err = self.reveal(script, css)
                self.assertEqual(code, 0, out + err)
                self.assertIn("vault.entrance-visible: pass", out)

    def test_a_part_absent_under_reduced_motion_is_not_judged_802(self):
        code, out, err = self.reveal(
            "if (reduced) document.querySelector('.reveal').remove(); else show();"
        )
        self.assertEqual(code, 0, out + err)
        self.assertIn("cannot be found on the page under reduced motion", out)

    def test_a_part_swapped_for_a_still_twin_is_not_judged_802(self):
        gone = "@media (prefers-reduced-motion: reduce) { .reveal { display: none !important; } }"
        twin = "if (reduced) document.body.insertAdjacentHTML('beforeend', '<p>Hidden</p>'); else show();"
        code, out, err = self.reveal(twin, gone)
        self.assertEqual(code, 0, out + err)
        self.assertIn("cannot be found on the page under reduced motion", out)
        code, out, err = self.reveal("if (!reduced) show();", gone)
        self.assertEqual(code, 1, out + err)
        self.assertIn("is hidden under reduced motion", out)

    def test_a_part_hidden_without_script_is_named_beside_a_shown_sibling_955(self):
        style = (
            "<style>div { width: 40px; height: 40px; background: #000; } .moved, .wait { opacity: 0; }"
            " .shown { opacity: 1; transition: opacity 300ms; }</style>"
        )
        for name, body, reveal in (
            (
                "a sibling removed",
                "<div class='box gone'></div><div class='box faint'></div><div class='box moved'></div>",
                "document.querySelector('.gone').remove();"
                "setTimeout(() => document.querySelector('.moved').classList.add('shown'), 100)",
            ),
            (
                "no sibling removed",
                "<div class='box shown'></div><div class='box wait'></div>",
                "setTimeout(() => document.querySelector('.wait').classList.replace('wait', 'shown'), 100)",
            ),
        ):
            with self.subTest(name=name):
                code, out, err = self.run_page(
                    "entrance", f"{style}{body}<script>{reveal}</script>"
                )
                self.assertEqual(code, 1, out + err)
                self.assertIn("is hidden with script off", out)

    def test_a_named_loop_past_the_cap_is_not_judged_945(self):
        with unittest.mock.patch.object(motion_access, "LOOPS_CAP", 0):
            code, out, err = self.run_page("loop-end", self.LOOP, "--brief", "loop=.on")
        self.assertEqual(code, 0, err)
        self.assertIn("vault.loop-end: not judged", out)
        self.assertIn("p.on not tried off screen", out)

    def test_a_loop_inside_the_declared_carousel_is_left_to_its_own_record_793(self):
        body = (
            "<style>.car p { animation: k 8s infinite; }</style>"
            '<div class="car"><p>Slide</p></div>'
        )
        code, out, err = self.run_page("loop-end", body)
        self.assertEqual(code, 1, err)
        parts = os.path.join(SCRATCH.name, "loop-carousel-parts.json")
        with open(parts, "w", encoding="utf8") as fh:
            json.dump({"declared": {"carousel": ".car"}}, fh)
        code, out, err = self.run_page("loop-end", body, "--parts", parts)
        self.assertEqual(code, 0, out + err)
        self.assertIn("in the carousel, which vault.carousel-timing times", out)

    def test_a_brief_loop_that_is_no_selector_is_a_usage_error_945(self):
        code, _, err = self.run_page("loop-end", self.LOOP, "--brief", "loop=.on[")
        self.assertEqual(code, 2, err)
        self.assertIn("--brief loop= is not a CSS selector", err)

    def test_a_loop_over_the_limit_that_ended_before_its_turn_fails_945(self):
        code, out, err = self.run_page(
            "loop-end",
            "<style>p { animation: k 1.02s 5; }</style><p>On</p>"
            "<script>setTimeout(() => {}, 4990)</script>",
        )
        self.assertEqual(code, 1, err)
        self.assertIn("repeats for 5.1 s", out)

    def test_a_selector_it_cannot_read_is_named_not_passed_945(self):
        code, out, err = self.run_page(
            "motion-base",
            "<style>slot::slotted(:is(:not(.x))) { transition: all 1s; }</style><p>On</p>",
        )
        self.assertEqual(code, 0, err)
        self.assertIn("vault.motion-base: not judged", out)
        self.assertIn("cannot match the selector(s) slot::slotted", out)

    def test_gated_moves_stopped_loops_and_script_set_starts_pass_945(self):
        code, got, out = DONE["access-clean"]
        self.assertEqual(code, 0, out)
        self.assertEqual({r["answer"] for r in got.values()}, {"pass"}, out)

    def test_984_a_background_keyframe_moves_only_where_it_sets_a_position(self):
        gradient = "linear-gradient(#fff, #eee)"
        for frame, answer in (
            ("background: #fff", 0),
            ("background: none; background-color: var(--c)", 0),
            (f"background: {gradient}, {gradient}", 0),
            ("background: url(a.png) 10px 0", 1),
            ("background-position: 0% 0%", 1),
        ):
            with self.subTest(frame):
                code, out, err = self.run_page(
                    "motion-base",
                    f"<style>@keyframes k {{ from {{ {frame}; }} }}"
                    " p { animation: k 300ms; }</style><p>On</p>",
                )
                self.assertEqual(code, answer, out + err)

    def test_1004_a_background_hover_moves_only_where_it_sets_a_position(self):
        for hover, answer in (
            ("background: #dbeafe", 0),
            ("background-position: 10px 0", 1),
            ("background: url(a.png) 10px 0", 1),
        ):
            with self.subTest(hover):
                code, out, err = self.run_page(
                    "motion-base",
                    "<style>p { background: url(a.png); transition: all 200ms; }"
                    f" p:hover {{ {hover}; }}</style><p>On</p>",
                )
                self.assertEqual(code, answer, out + err)

    def test_a_flicker_of_any_size_fails_and_a_low_swing_a_slow_one_or_sliding_text_does_not_945(
        self,
    ):
        found, out = self.subjects("flicker", "vault.flicker-contrast")
        self.assertEqual(
            set(found),
            {
                "div.spark:nth-of-type(1)",
                "div.ember:nth-of-type(2)",
                "span.lamp:nth-of-type(1)",
                "span.lamp:nth-of-type(2)",
            },
            out,
        )
        _, got, _ = DONE["flicker"]
        details = " | ".join(
            f["detail"] for f in got["vault.flicker-contrast"]["faults"]
        )
        self.assertIn("saturated red", details)
        self.assertIn(
            "p.headline", " ".join(got["vault.flicker-contrast"]["not_judged"])
        )


class Pause(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        started(PAUSE_RUN)

    TRIED = "changes what it shows more than 5 s after the page's load, and none of the 1 control(s) named for pausing it stops it, clicked; no carousel was declared, so whether the change shows cannot be told"

    def read(self, name):
        self.assertEqual(DONE[PAUSE_RUN].returncode, 0, DONE[PAUSE_RUN].stderr)
        got = json.loads(DONE[PAUSE_RUN].stdout)[name]
        self.assertNotIn("error", got, got.get("error"))
        return got

    def pause_answer(self, name):
        got = self.read(name)
        return got["faults"], got["unmeasured"]

    def clean_answer(self):
        return (
            [],
            [
                f"section:nth-of-type(1) {self.TRIED}",
                f"section:nth-of-type(2) > div.carousel {self.TRIED}",
            ],
        )

    def test_check_access_answers_the_pause_plant_545(self):
        faults, _unmeasured = self.pause_answer("fault")
        self.assertEqual(
            [f["subject"] for f in faults],
            ["section:nth-of-type(1) > div.spinner:nth-of-type(1)"],
        )
        self.assertEqual(self.pause_answer("clean"), self.clean_answer())

    def test_the_clean_page_passes_where_its_pause_control_also_stops_the_dot_and_the_carousel_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        self.assertEqual(self.pause_answer("stops"), ([], []))

    def test_a_read_reaching_5_s_late_still_sees_the_carousel_turn_628_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        self.assertEqual(self.pause_answer("late"), self.clean_answer())

    def unwatched_after_5_s(self, name):
        faults, unmeasured = self.pause_answer(name)
        self.assertEqual(
            [f["subject"] for f in faults],
            ["section:nth-of-type(1) > div.spinner:nth-of-type(1)"],
        )
        self.assertEqual(
            [u.split(" changes ")[0] for u in unmeasured],
            [
                "section:nth-of-type(1)",
                "section:nth-of-type(2) > div.carousel",
                (
                    "the page still ran a timer that did not run in the 6 s watched past 5 s from its load, "
                    "and no control on the page is named for pausing, stopping or hiding it, so a slower change cannot be ruled out"
                ),
            ],
        )

    def test_a_change_a_debounced_resize_handler_makes_past_5_s_is_no_rotation_646_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        self.unwatched_after_5_s("debounced")

    def test_a_change_a_body_onresize_handler_makes_past_5_s_is_no_rotation_646_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        self.unwatched_after_5_s("onresize")

    def test_a_change_past_rotate_ms_from_5_s_is_not_read_628_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        self.unwatched_after_5_s("past-rotate")
        self.assertIn("late", self.read("past-rotate")["logged"])

    def test_a_change_a_debounced_resize_handler_makes_past_5_s_beside_a_declared_carousel_taller_than_the_window_is_no_rotation_647_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        tall, handled = self.pause_answer("tall"), self.pause_answer("tall-handler")
        self.assertIn(
            "section:nth-of-type(2) > div.carousel",
            [f["subject"] for f in tall[0]],
        )
        self.assertEqual(handled, tall)

    def test_a_declared_carousel_turning_between_5_s_and_a_late_read_fails_642_paired_with_test_check_access_answers_the_pause_plant_545(
        self,
    ):
        faults, _ = self.pause_answer("turning")
        self.assertEqual(
            [f["subject"] for f in faults],
            ["section:nth-of-type(2) > div.carousel"],
        )

    def test_an_interval_first_run_past_rotate_ms_from_5_s_is_unwatched_642_paired_with_test_a_change_past_rotate_ms_from_5_s_is_not_read_628(
        self,
    ):
        self.assertEqual(
            self.pause_answer("interval")[1],
            [
                (
                    "the page still ran a timer that did not run in the 6 s watched past 5 s from its load, "
                    "and no control on the page is named for pausing, stopping or hiding it, so a slower change cannot be ruled out"
                )
            ],
        )


def screens(n):
    return f"<div style='height:calc({n}00vh - 16px)'></div>"


STROBE_HALF_MS = 50  # guess, #1031
LEAVE_MS = 1000  # guess, #1031
HANG_AFTER_MS = 1000  # guess, #1096
HUNG_FETCH_S = 1  # guess, #1096
HUNG_PROBE_S = 3  # guess, #1096


def strobing(where):
    return (
        f"<div id=s style='position:absolute;left:0;{where};width:100vw;height:100vh'></div>"
        "<script>let on = 0; setInterval(() => { document.getElementById('s').style.background"
        f" = (on ^= 1) ? 'black' : 'white' }}, {STROBE_HALF_MS})</script>"
    )


def hanging_from_screen(n):
    return (
        "<script>setTimeout(() => {"
        f" if (scrollY >= {n - 1} * innerHeight) while (true) {{}} }}, {HANG_AFTER_MS})</script>"
    )


EVERY_FRAME = (
    "<div id=s style='width:100vw;height:100vh'></div>"
    "<script>let on = 0; const turn = () => {"
    " document.getElementById('s').style.background = (on ^= 1) ? 'black' : 'white';"
    " requestAnimationFrame(turn) }; turn()</script>"
)


def two_frame_gif():
    frames = [Image.new("RGB", (200, 200), c) for c in ("black", "white")]
    out = io.BytesIO()
    frames[0].save(
        out,
        "GIF",
        save_all=True,
        append_images=frames[1:],
        duration=STROBE_HALF_MS,
        loop=0,
    )
    data = base64.b64encode(out.getvalue()).decode()
    return f"<img src='data:image/gif;base64,{data}' style='width:100vw;height:100vh'>"


class Rest(unittest.TestCase):
    def test_a_slow_tail_is_watched_to_its_end_1047(self):
        creep = (
            "() => { const t0 = performance.now(), box = document.querySelector('p');"
            " const tick = (now) => { const x = Math.min(60, (now - t0) * 0.06);"
            " box.style.marginLeft = `${x}px`; if (x < 60) requestAnimationFrame(tick); };"
            " requestAnimationFrame(tick); }"
        )
        with flow.runner.chromium() as browser:
            page = browser.new_page()
            page.set_content("<body style='margin:0'><p>tail</p>")
            page.evaluate(creep)
            self.assertAlmostEqual(flow._rest(page, "p", "left")[-1], 60, delta=0.5)


class SweptAnswers(unittest.TestCase):
    def test_the_first_loads_are_swept_in_one_wait_1066(self):
        log = []

        class Page:
            def __init__(self, name):
                self.name = name

            def evaluate(self, js, arg=None):
                if js == motion_access.TIMERS_JS:
                    return 0
                if js == motion_access.BUSY_JS:
                    return False
                return [0, 700]

            def wait_for_timeout(self, ms):
                pass

        def fake(name):
            def load(open_page, at, values, phone):
                log.append("load " + name)

                def answer(last):
                    log.append("answer " + last)
                    return {name: True}

                def read(page):
                    log.append("read " + page.name)

                def last(page):
                    log.append("last " + page.name)
                    return page.name

                return flow.FirstLoad(Page(name), read, last, answer)

            return load

        first, second, other = fake("a"), fake("b"), fake("c")
        with unittest.mock.patch.object(flow, "SWEPT", (first, second)):
            group, *rest = flow.grouped([second, other, first])
        self.assertEqual(rest, [other])
        got = group(types.SimpleNamespace(browser=None), None, {}, None)
        self.assertEqual(got, {"a": True, "b": True})
        self.assertEqual(
            log,
            ["load a", "read a", "load b", "read b", "last a", "last b"]
            + ["answer b", "answer a"],
        )

    def test_a_page_left_waiting_is_read_no_more_1066(self):
        class Page:
            waited = False

            def evaluate(self, js, arg=None):
                if self.waited:
                    raise AssertionError("read after its own dwell")
                if js == motion_access.TIMERS_JS:
                    return 0
                if js == motion_access.BUSY_JS:
                    return False
                if js.startswith("(frames) => {"):
                    return {"rules": [], "unread": [], "odd": [], "any": False} | {
                        "scripted": []
                    }
                if "window.__entered.map" in js:
                    return []
                return [0, 700]

            def wait_for_timeout(self, ms):
                pass

        at = types.SimpleNamespace(viewport_size=None, parts={})
        loads = [
            load(lambda *a, **k: Page(), at, {}, None)
            for load in (flow.motion_base_load, flow.entrance_load)
        ]
        read_back = motion_access.sweep_together(
            [(one.page, one.read, one.last) for one in loads], cap_ms=0
        )
        for one, last in zip(loads, read_back, strict=True):
            one.page.waited = True
            one.answer(last)
        self.assertIs(flow.SWEPT[-1], flow.loop_end_load)


SPIN = "for (;;) {}"
CLOCKED_SPIN = "if (window.__pwClock) { for (;;) {} }"
CLOCK_READS = ("performance.now()", "Date.now()", "+new Date()")


def busy_wait(read):
    return (
        f"const wait = () => {{ const t = {read}; while ({read} - t < 60); }};"
        " wait(); requestAnimationFrame(wait); setInterval(wait, 500);"
    )


CLOCK_JS = """
async () => {
  class Stamp extends Date { tag() { return 'stamp'; } }
  const from = performance.now(), perf = [], dates = [];
  for (let i = 0; i < 102000; i++) perf.push(performance.now());
  for (let i = 0; i < 1000; i++) dates.push(Date.now(), +new Date(), +new Stamp());
  const own = new Stamp();
  return { from, perf, dates, tag: own instanceof Stamp && own.tag(), epoch: new Stamp(0).getTime(),
    same: new Date().constructor === Date, text: typeof Date() };
}
"""


def quick_load():
    # guess, #1111
    return unittest.mock.patch.object(flow.runner, "LOAD_TIMEOUT_MS", 3000)


class ClockedLoad(unittest.TestCase):
    def showing(self, page, **also):
        return types.SimpleNamespace(
            url=f"data:text/html,{page}",
            timeout=flow.runner.LOAD_TIMEOUT_MS,
            viewport_size={"width": 800, "height": 600},
            **also,
        )

    def read(self, browser, script, style=""):
        at = self.showing(f"<style>{style}</style><p>On</p><script>{script}</script>")
        got = flow.swept_answers(
            flow.Opener(browser, at), at, {}, None, checks=[flow.motion_base_load]
        )
        return got["motion-base"]

    def moving_every(self, ms):
        return (
            "let n = 0; setInterval(() => {"
            " document.querySelector('p').style.transform = `translateX(${++n}px)`;"
            f" }}, {ms});"
        )

    def easing(self, ms=400, at="100 * gone"):
        return (
            "const from = performance.now(), step = () => {"
            f" const gone = Math.min(1, (performance.now() - from) / {ms});"
            f" document.querySelector('p').style.transform = `translateX(${{{at}}}px)`;"
            " if (gone < 1) requestAnimationFrame(step); }; requestAnimationFrame(step);"
        )

    def test_an_animated_advance_is_faulted_however_slow_and_a_cut_is_not_1119(self):
        part = "const p = document.querySelector('p'); let n = 0;"
        lasting = (
            "p.style.transform = `translateX(${100 * (++n % 3)}px)`;"
            " p.addEventListener('transitionend',"
            " () => { p.style.transitionDuration = '0ms'; }, { once: true });"
        )
        moves = {
            "eased": self.easing(),
            "animated": "p.animate([{ transform: 'none' },"
            " { transform: 'translateX(100px)' }], 400);",
            "cut": "p.style.transform = `translateX(${100 * (++n % 3)}px)`;",
            "transitioned": "p.style.transition = 'transform 0.4s';"
            " p.style.transform = `translateX(${100 * (++n % 3)}px)`;",
            "transitioned then reset": f"{lasting} p.style.transitionDuration = '300ms';",
            "cut in under a frame": f"{lasting} p.style.transitionDuration = '1ms';",
        }
        cases = [(how, ms) for how in moves for ms in (2000, 5000, 10000)]
        with flow.runner.chromium() as browser:
            for how, ms in [*cases, ("cut", 1000), ("cut", 100)]:
                with self.subTest(how=how, every_ms=ms):
                    script = f"{part} setInterval(() => {{ {moves[how]} }}, {ms});"
                    faults = self.read(browser, script).faults
                    self.assertEqual(len(faults), int("cut" not in how or ms == 100))

    def test_a_short_slide_is_faulted_whenever_it_starts_1119(self):
        whole = "Math.round({} * (1 - 2 ** (-10 * gone)))"
        slides = {
            "even": self.easing(200),
            "whole pixels": self.easing(200, whole.format(100)),
            "a few whole pixels": self.easing(300, whole.format(24)),
        }
        cases = [(how, late) for how in slides for late in range(0, 1000, 50)]
        with flow.runner.chromium() as browser:
            at = self.showing("<p>On</p>")
            opener = flow.Opener(browser, at)
            load = flow.motion_base_load(opener, at, {}, None)
            load.advance(motion_access.DWELL_MS)
            for moved, (how, late) in enumerate(cases, 1):
                with self.subTest(how=how, late_ms=late):
                    load.page.evaluate(
                        "() => { const p = document.createElement('p');"
                        " document.querySelector('p').replaceWith(p);"
                        f" setTimeout(() => {{ {slides[how]} }}, {late}); }}"
                    )
                    load.advance(1500, motion_access.STRIDE_MS)
                    found = load.last(load.page)["scripted"]
                    self.assertEqual(len(found), moved)
            opener.close()

    def test_real_waiting_adds_no_page_time_1119(self):
        from playwright.sync_api import Page

        wait = Page.wait_for_timeout
        # guess, #1111
        slowed = unittest.mock.patch.object(
            Page, "wait_for_timeout", lambda page, ms: wait(page, ms + 1500)
        )
        with flow.runner.chromium() as browser, slowed:
            for every_ms, faults in ((10000, 1), (13000, 0)):
                with self.subTest(every_ms=every_ms):
                    slide = f"setInterval(() => {{ {self.easing()} }}, {every_ms});"
                    self.assertEqual(len(self.read(browser, slide).faults), faults)

    def test_a_part_moved_at_each_scroll_stop_is_faulted_1119(self):
        drifting = (
            "document.body.style.height = '6000px';"
            "addEventListener('scroll', () => { document.querySelector('p')"
            ".style.transform = `translateY(${scrollY * 0.4}px)`; });"
        )
        with flow.runner.chromium() as browser:
            self.assertEqual(len(self.read(browser, drifting).faults), 1)

    def test_a_page_whose_own_timer_throws_is_still_read_1111(self):
        slide = f"setInterval(() => {{ {self.easing()} }}, 9000);"
        with flow.runner.chromium() as browser:
            for first_ms, moving in ((50, self.moving_every(200)), (6000, slide)):
                with self.subTest(first_throws_ms=first_ms):
                    broken = f"setInterval(() => {{ null.x }}, {first_ms});"
                    got = self.read(browser, broken + moving)
                    self.assertEqual((len(got.faults), got.unmet), (1, None))

    def test_a_page_that_hangs_on_a_stopped_clock_keeps_its_style_faults_1111(self):
        moving = "p { transition: transform 1s; } p:hover { transform: scale(2); }"
        with flow.runner.chromium() as browser, quick_load():
            got = self.read(browser, self.moving_every(200) + CLOCKED_SPIN, moving)
        self.assertEqual(len(got.faults), 1)
        self.assertIn("hung loading on a stopped clock", got.unmet)

    def carousel(self, browser, script):
        page = (
            "<div class=c style='overflow:hidden;width:300px;height:99px'></div>"
            f"<script>{script}</script>"
        )
        at = self.showing(page, parts={"carousel": ".c"})
        values = {"carousel": {"least": 5, "wps": 3, "phone": 600, "watch": 6}}
        opener = flow.Opener(browser, at)
        try:
            got = flow.carousel_check(opener, at, values, (390, 844, {}))
        finally:
            opener.close()
        return got["carousel"]

    def test_a_carousel_on_a_page_whose_own_timer_throws_is_judged_1118(self):
        turning = (
            "setInterval(() => { null.x }, 50);"
            "setTimeout(() => {"
            " const c = document.querySelector('.c');"
            " c.innerHTML = '<div style=display:flex>"
            "<p style=flex:none;width:300px>One</p>"
            "<p style=flex:none;width:300px>Two</p></div>';"
            " let at = 0;"
            " if (innerWidth >= 600) setInterval(() => {"
            " at = 1 - at; c.firstChild.style.translate = `${-300 * at}px`; }, 2000);"
            "}, 300);"
        )
        with flow.runner.chromium() as browser:
            got = self.carousel(browser, turning)
        self.assertIsNone(got.unmet)
        self.assertTrue(got.faults)

    def test_a_carousel_page_that_hangs_on_a_stopped_clock_is_not_judged_1118(self):
        slides = "document.querySelector('.c').innerHTML = '<p>One</p><p>Two</p>';"
        with flow.runner.chromium() as browser, quick_load():
            for when in ("true", "innerWidth >= 600"):
                with self.subTest(hangs_where=when):
                    got = self.carousel(browser, f"{slides} if ({when}) {{ {SPIN} }}")
                    self.assertIsNone(got.faults)
                    self.assertIn("hung loading on a stopped clock", got.unmet)

    def test_a_busy_wait_on_the_clock_leaves_motion_base_answered_1127(self):
        with flow.runner.chromium() as browser:
            for read in CLOCK_READS:
                with self.subTest(read=read):
                    got = self.read(browser, busy_wait(read))
                    self.assertEqual((got.faults, got.unmet), ([], None))
                    slide = f" setTimeout(() => {{ wait(); {self.easing()} }}, 9000);"
                    got = self.read(browser, busy_wait(read) + slide)
                    self.assertEqual((len(got.faults), got.unmet), (1, None))

    def test_a_slide_that_reads_the_clock_often_is_still_faulted_1127(self):
        often = (
            "(() => { for (let i = 0; i < 2000; i++) performance.now();"
            " return 100 * gone; })()"
        )
        with flow.runner.chromium() as browser:
            slide = f"setTimeout(() => {{ {self.easing(at=often)} }}, 9000);"
            got = self.read(browser, slide)
        self.assertEqual((len(got.faults), got.unmet), (1, None))

    def test_a_carousel_on_a_busy_waiting_page_is_judged_1127(self):
        turning = (
            "document.querySelector('.c').innerHTML = '<div style=display:flex>"
            "<p style=flex:none;width:300px>One</p>"
            "<p style=flex:none;width:300px>Two</p></div>';"
            "let at = 0; if (innerWidth >= 600) setInterval(() => { at = 1 - at;"
            " document.querySelector('.c div').style.translate = `${-300 * at}px`; }, 2000);"
        )
        with flow.runner.chromium() as browser:
            for read in CLOCK_READS:
                with self.subTest(read=read):
                    got = self.carousel(browser, turning + busy_wait(read))
                    self.assertIsNone(got.unmet)
                    self.assertTrue(got.faults)

    def check_clock(self, page, play):
        got = page.evaluate(CLOCK_JS)
        for times in (got["perf"], got["dates"]):
            self.assertEqual(times, sorted(times))
            self.assertGreater(times[-1], times[0])
        self.assertEqual(
            (got["tag"], got["epoch"], got["same"], got["text"]),
            ("stamp", 0, True, "string"),
        )
        play(10000)
        after = page.evaluate("() => performance.now()")
        self.assertGreaterEqual(after, got["perf"][-1])
        # guess, #1127
        self.assertAlmostEqual(after - got["from"], 10000, delta=100)

    def test_a_playwright_clock_moves_under_reads_and_gives_the_time_back_1127(self):
        at = self.showing("<p>On</p>")
        with flow.runner.chromium() as browser:
            opener = flow.Opener(browser, at)
            page = opener(at.viewport_size, clock=True)
            self.check_clock(page, page.clock.run_for)
            opener.close()

    def test_virtual_time_moves_under_reads_and_gives_the_time_back_1127(self):
        with stepping_browser() as browser:
            for shift in (None, 86400000):
                with self.subTest(date_shift=shift), browser.new_context() as context:
                    if shift:
                        context.add_init_script(
                            flow.runner.SHIFT_DATE_JS.replace("SHIFT_MS", str(shift))
                        )
                    player = flow.stepped.Stepped(context)
                    player.load("data:text/html,<p>On</p>", 5000)
                    self.check_clock(player.page, player.play)


class FilmOrder(unittest.TestCase):
    def ran(self, *, jobs, free, film_waits_s):
        log, other_ran = [], threading.Event()

        def film():
            log.append("film starts")
            other_ran.wait(film_waits_s)
            log.append("film ends")
            return []

        def others(jobs):
            log.append(f"others run on {jobs}")
            other_ran.set()
            return []

        flow.film_beside(film, others, jobs, lambda *_: [io.StringIO()][:free])
        return log

    def test_with_a_free_slot_the_film_and_the_other_checks_overlap_1111(self):
        # guess, #1111
        got = self.ran(jobs=3, free=1, film_waits_s=10)
        self.assertEqual(got, ["film starts", "others run on 2", "film ends"])

    def test_with_no_slot_or_one_job_the_film_ends_first_1111(self):
        for jobs, free in ((3, 0), (1, 1)):
            with self.subTest(jobs=jobs, free=free):
                # guess, #1111
                got = self.ran(jobs=jobs, free=free, film_waits_s=0.5)
                self.assertEqual(
                    got, ["film starts", "film ends", f"others run on {jobs}"]
                )


def stepping_browser():
    return flow.runner.chromium(flow.stepped.ARGS)


class Filmed(unittest.TestCase):
    def filmed(self, browser, html):
        at = types.SimpleNamespace(
            url=f"data:text/html,{html}", timeout=flow.runner.LOAD_TIMEOUT_MS
        )
        open_page = flow.Opener(browser, at)
        got = flow.flash_check(open_page, at, V, None)
        open_page.close()
        return got

    def answered(self, got):
        lines = [line for line in LINES if line.mode in ("flash", "flicker")]
        return records.answers(lines, got)

    def test_a_busy_wait_on_the_clock_leaves_the_film_answered_1127(self):
        sooner = unittest.mock.patch.multiple(
            flow.stepped, FETCH_WAIT_S=HUNG_FETCH_S, PROBE_S=HUNG_PROBE_S
        )
        with sooner, stepping_browser() as browser:
            for read in CLOCK_READS:
                with self.subTest(read=read):
                    got = self.filmed(
                        browser, f"<p>still</p><script>{busy_wait(read)}</script>"
                    )
                    self.assertEqual(set(self.answered(got).values()), {"pass"})
                    self.assertEqual(
                        (got["flash"].unmet, got["flicker"].unmet), (None, None)
                    )
            flashing = (
                strobing("top:0") + f"<script>{busy_wait(CLOCK_READS[0])}</script>"
            )
            got = self.filmed(browser, flashing)
            self.assertEqual(self.answered(got)["vault.flash-limit"], "fail")

    def still_answers(self, browser, html=""):
        return self.answered(self.filmed(browser, f"<p>still</p>{html}"))

    def test_a_page_with_no_flashing_passes_with_or_without_a_late_paint_922_paired_with_the_fault_page_names_every_plant(
        self,
    ):
        late = f"<script>setTimeout(() => {{ document.body.style.background = 'silver' }}, {LATE_PAINT_MS})</script>"
        with stepping_browser() as browser:
            for paint in ("", late, screens(8)):
                with self.subTest(paint=paint):
                    self.assertEqual(
                        set(self.still_answers(browser, paint).values()), {"pass"}
                    )

    def test_a_page_that_navigates_under_its_film_is_not_judged_1031_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        leave = f"<script>setTimeout(() => location.replace('about:blank'), {LEAVE_MS})</script>"
        with stepping_browser() as browser:
            got = self.filmed(browser, f"<p>still</p>{leave}")
        self.assertIn("screen 1 left its page", got["flash"].unmet)

    def test_a_screen_that_gave_no_frame_is_not_judged_922_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        unfilmed = unittest.mock.patch.object(
            flow.stepped.Stepped, "picture", lambda player: player.frame()
        )
        with stepping_browser() as browser, unfilmed:
            self.assertEqual(set(self.still_answers(browser).values()), {"not judged"})

    def test_a_page_flashing_only_on_its_eighth_screen_fails_1031_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        with stepping_browser() as browser:
            got = self.filmed(browser, screens(8) + strobing("top:700vh"))
        self.assertEqual(self.answered(got)["vault.flash-limit"], "fail")
        self.assertIn("(screen 8)", got["flash"].faults[0]["detail"])

    def test_a_page_that_hangs_during_its_film_is_named_and_a_fault_before_it_still_fails_1096_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        err = io.StringIO()
        sooner = unittest.mock.patch.multiple(
            flow.stepped, FETCH_WAIT_S=HUNG_FETCH_S, PROBE_S=HUNG_PROBE_S
        )
        with sooner, stepping_browser() as browser, contextlib.redirect_stderr(err):
            got = self.filmed(
                browser, screens(3) + strobing("top:0") + hanging_from_screen(2)
            )
        self.assertIn(
            "fail-open: only the pictures taken before a hung frame", err.getvalue()
        )
        self.assertEqual(self.answered(got)["vault.flash-limit"], "fail")
        self.assertIn("screen 2 hung during its film", got["flash"].unmet)
        self.assertIn("screen 2 hung during its film", got["flicker"].unmet)
        self.assertIn("no screen after 2 was filmed", got["flash"].unmet)

    def test_a_flash_before_a_hung_frame_of_the_same_screen_fails_1096_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        sooner = unittest.mock.patch.multiple(
            flow.stepped, FETCH_WAIT_S=HUNG_FETCH_S, PROBE_S=HUNG_PROBE_S
        )
        err = io.StringIO()
        with sooner, stepping_browser() as browser, contextlib.redirect_stderr(err):
            got = self.filmed(browser, strobing("top:0") + hanging_from_screen(1))
        self.assertEqual(set(self.answered(got).values()), {"fail"}, got["flash"].unmet)
        self.assertIn("only what came before was judged", got["flash"].unmet)

    def test_a_page_that_hangs_while_loading_frame_by_frame_is_not_judged_1096_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        waiting = f"<script>{SPIN}</script>"
        sooner = unittest.mock.patch.multiple(
            flow.stepped, FETCH_WAIT_S=HUNG_FETCH_S, PROBE_S=HUNG_PROBE_S
        )
        err = io.StringIO()
        with sooner, stepping_browser() as browser, contextlib.redirect_stderr(err):
            got = self.filmed(browser, f"<p>still</p>{waiting}")
        self.assertEqual(set(self.answered(got).values()), {"not judged"})
        self.assertIn("hung while loading frame by frame", got["flash"].unmet)

    def test_every_frame_of_the_film_is_counted_1096_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        with stepping_browser() as browser:
            got = self.filmed(browser, EVERY_FRAME)
        self.assertIn("up to 60 transitions", got["flicker"].faults[0]["detail"])

    def test_an_animated_gif_is_filmed_at_its_own_rate_1096_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        with stepping_browser() as browser:
            got = self.filmed(browser, two_frame_gif())
        self.assertRegex(got["flicker"].faults[0]["detail"], "up to 2[01] transitions")

    def test_a_screen_beside_a_playing_video_is_not_judged_1096_paired_with_a_page_with_no_flashing_passes(
        self,
    ):
        canvas = (
            "<p>still</p><script>const c = document.createElement('canvas');"
            "const v = document.createElement('video'); v.muted = true;"
            "v.srcObject = c.captureStream(); c.getContext('2d').fillRect(0, 0, 9, 9);"
            "SHOW</script>"
        )
        pages = {
            "autoplaying": "<video autoplay muted src='none.webm'></video>",
            "played off the page": canvas.replace("SHOW", "v.play()"),
            "in a closed shadow root": canvas.replace(
                "SHOW",
                "const h = document.body.appendChild(document.createElement('div'));"
                "h.attachShadow({ mode: 'closed' }).append(v); v.play()",
            ),
            "in a declarative shadow root": "<div><template shadowrootmode=open>"
            "<video autoplay muted></video></template></div>",
        }
        with stepping_browser() as browser:
            for name, page in pages.items():
                with self.subTest(name):
                    got = self.filmed(browser, page)
                    self.assertEqual(set(self.answered(got).values()), {"not judged"})
                    self.assertIn("playing video", got["flash"].unmet)
            # measured: this far to the side the frame stays unloaded on a one-screen page, #1125
            lazy = (
                "<div style='position:relative'><iframe loading=lazy "
                "style='position:absolute;left:3000vw' "
                "src='https://unloaded.invalid/'></iframe></div>"
            )
            for name, still in (
                ("an unplayed video", "<video></video>"),
                ("an unloaded lazy frame", lazy),
            ):
                with self.subTest(name):
                    self.assertEqual(
                        set(self.still_answers(browser, still).values()), {"pass"}
                    )


if __name__ == "__main__":
    child.main()
