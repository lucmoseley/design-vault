import contextlib
import io
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "look-renders.py"
)
SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

look_renders = siblings.load(SCRIPTS, "look-renders.py")
FIXTURES = os.path.join(HERE, "fixtures", "look-renders")
CURVES = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-curves.js"
)
REQUIREMENTS = os.path.realpath(os.path.join(HERE, "..", "plugin", "requirements.txt"))
WHITE = (255, 255, 255)
SIZE = 16


def run(*args):
    # guess, #501
    return child.run([sys.executable, SCRIPT, *args], timeout=180)


# guess, #501
BLOCKED_RUN_S = 60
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


def pixels(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"))


def size(path):
    with Image.open(path) as im:
        return im.size


def white_columns(img):
    return [x for x in range(img.shape[1]) if (img[:, x] == WHITE).all()]


class Siblings(unittest.TestCase):  # #558
    def test_look_renders_and_look_share_one_check_frames(self):
        self.assertIs(look_renders.frames, look_renders.look.frames)


class Contacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.out = cls.dir.name
        cls.proc = run(
            "contacts",
            os.path.join(FIXTURES, "contacts.html"),
            "--contact", "gap=#gap-right@0,20",
            "--contact", "clean=#clean-left@50,20",
            "--contact", "round=120.3,310.3",
            "--contact", "moving=#piece@0,20",
            "--out", cls.out,
        )  # fmt: skip

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def setUp(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stdout + self.proc.stderr)

    def test_every_contact_is_cropped_at_every_scale_and_frame_magnified_4x_228(self):
        for name in ("gap", "clean", "round", "moving"):
            for ms in ("0", "1000"):
                for scale in (1, 2, 3):
                    path = os.path.join(self.out, f"{name}-{ms}ms-{scale}x.png")
                    self.assertTrue(os.path.isfile(path), path)
                    side = SIZE * scale * 4
                    self.assertEqual(size(path), (side, side), path)

    def test_the_gap_shows_at_the_crops_centre_and_the_clean_joint_shows_none(self):
        for scale in (1, 2, 3):
            gap = pixels(os.path.join(self.out, f"gap-0ms-{scale}x.png"))
            centre = SIZE * scale * 4 // 2
            self.assertEqual(
                white_columns(gap), list(range(centre - scale * 4, centre)), scale
            )
            clean = pixels(os.path.join(self.out, f"clean-0ms-{scale}x.png"))
            self.assertEqual(white_columns(clean), [], scale)

    def test_magnifying_repeats_each_pixel_and_never_draws_again(self):
        for scale in (1, 2, 3):
            img = pixels(os.path.join(self.out, f"round-0ms-{scale}x.png")).astype(int)
            h, w, _ = img.shape
            blocks = img.reshape(h // 4, 4, w // 4, 4, 3)
            self.assertTrue((blocks == blocks[:, :1, :, :1]).all(), scale)
            self.assertGreater(
                len(np.unique(blocks[:, 0, :, 0].reshape(-1, 3), axis=0)), 4
            )

    def test_a_contact_on_a_moving_piece_is_followed_to_each_frame(self):
        for ms, colour in (("0", (204, 0, 0)), ("1000", (0, 170, 0))):
            img = pixels(os.path.join(self.out, f"moving-{ms}ms-1x.png"))
            left, right = img[:, : 8 * 4], img[:, 8 * 4 :]
            self.assertTrue((left == WHITE).all(), ms)
            self.assertTrue((right == colour).all(), ms)

    def test_an_unchanged_contact_is_left_off_a_later_frames_sheet(self):
        with open(os.path.join(self.out, "renders.json"), encoding="utf8") as fh:
            renders = json.load(fh)
        self.assertEqual(renders["times"], [0, 1000])
        self.assertEqual(
            sorted(n for n, _ in renders["unchanged"]), ["clean", "gap", "round"]
        )
        self.assertEqual(renders["sheets"], ["sheet-0ms-1.png", "sheet-1000ms-1.png"])

    def test_every_sheet_fits_the_standard_image_tier(self):
        for name in os.listdir(self.out):
            if name.startswith("sheet-"):
                w, h = size(os.path.join(self.out, name))
                self.assertLessEqual(max(w, h), 1568, name)
                self.assertLessEqual(-(-w // 28) * -(-h // 28), 1568, name)


# guess, #501
CURVES_RUN_S = 60


with open(os.path.join(HERE, "fixtures", "tree-pages.json"), encoding="utf8") as fh:
    TREE_PAGES = [(page["name"], page["body"]) for page in json.load(fh)]


class ContactsFromCheckCurves(unittest.TestCase):
    def test_each_printed_contact_is_taken_unchanged_and_cropped_at_the_gap_331(self):
        self.round_trip(os.path.join(FIXTURES, "drawn-contacts.html"), 945)

    def test_a_contact_on_a_bare_svg_file_is_cropped_there_too(self):  # #354
        self.round_trip(os.path.join(FIXTURES, "drawn-contacts.svg"), 1100)

    def test_663_a_contact_on_a_page_with_no_html_or_body_tag_is_cropped_there_too(
        self,
    ):
        self.round_trip(os.path.join(FIXTURES, "bare-contacts.html"), 945)

    def test_668_a_contact_whose_svg_the_html_parser_moves_is_cropped_there_too(
        self,
    ):
        with open(os.path.join(FIXTURES, "bare-contacts.html"), encoding="utf8") as fh:
            head, svg = fh.read().split("<svg", 1)
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in TREE_PAGES:
                page = os.path.join(tmp, f"{name}.html")
                with open(page, "w", encoding="utf8") as fh:
                    fh.write(head + body.format(svg="<svg" + svg))
                with self.subTest(name):
                    self.round_trip(page, 945)

    def round_trip(self, page, height):
        listed = subprocess.run(
            ["node", CURVES, "--contacts", page],
            capture_output=True,
            text=True,
            timeout=CURVES_RUN_S,
            check=False,
        )
        self.assertEqual(listed.returncode, 1, listed.stdout + listed.stderr)
        words = [
            shlex.split(line.rsplit(" --contact ", 1)[1])
            for line in listed.stdout.splitlines()
            if " --contact " in line
        ]
        self.assertEqual(len(words), 1, listed.stdout)
        (word,) = words[0]
        name = word.split("=", 1)[0]
        with tempfile.TemporaryDirectory() as out:
            proc = run("contacts", page, "--contact", word, "--out", out)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                self.assertEqual(json.load(fh)["viewport"]["height"], height)
            self.assertIn(f"x{height}\n", proc.stdout)
            for scale in (1, 2, 3):
                crop = pixels(os.path.join(out, f"{name}-0ms-{scale}x.png"))
                gap = white_columns(crop)
                self.assertEqual(len(gap), 4 * scale, scale)
                self.assertEqual(gap, list(range(gap[0], gap[0] + 4 * scale)), scale)
                middle = (gap[0] + gap[-1] + 1) / 2
                self.assertLessEqual(abs(middle - crop.shape[1] / 2), 4 * scale, scale)


class Bends(unittest.TestCase):
    WIDTH = 1024
    HEIGHT = look_renders.conditions.height_at(
        WIDTH, look_renders.conditions.MOTION_HEIGHTS
    )

    def test_a_bend_outside_the_viewport_on_a_bare_svg_file_is_shot_once_the_viewport_fits_it(
        self,
    ):  # #354
        with tempfile.TemporaryDirectory() as out:
            proc = run(
                "bends", os.path.join(FIXTURES, "drawn-contacts.svg"),
                "--width", str(self.WIDTH), "--out", out,
            )  # fmt: skip
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                renders = json.load(fh)
            self.assertEqual(renders["viewport"], {"width": 1200, "height": 1100})
            (bend,) = [b for b in renders["bends"] if b["shape"] == "circle#dot"]
            self.assertAlmostEqual(bend["radius"], 10, delta=0.05)
            self.assertGreater(bend["at"][0], self.WIDTH)
            self.assertGreater(bend["at"][1], self.HEIGHT)
            self.assertLess(pixels(os.path.join(out, bend["file"])).min(), 64)

    def test_the_tightest_bend_is_shot_at_8x_where_the_curve_turns_hardest(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run("bends", os.path.join(FIXTURES, "bend.html"), "--out", out)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                bends = json.load(fh)["bends"]
            self.assertEqual(len(bends), 1, bends)
            # guess, #501
            self.assertAlmostEqual(bends[0]["at"][0], 160, delta=0.05)
            self.assertAlmostEqual(bends[0]["at"][1], 60, delta=0.05)
            self.assertAlmostEqual(bends[0]["radius"], 5, delta=0.05)
            shot = os.path.join(out, bends[0]["file"])
            self.assertEqual(size(shot), (32 * 8, 32 * 8))
            self.assertLess(pixels(shot)[:, 128].min(), 64)

    def test_every_shape_that_curves_gets_its_bend_where_the_page_draws_it(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run("bends", os.path.join(FIXTURES, "shapes.html"), "--out", out)
            self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
            self.assertIn("path#broken: could not read the path", proc.stdout)
            self.assertNotIn("does not apply", proc.stdout)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                renders = json.load(fh)
            bends = {b["shape"]: b for b in renders["bends"]}
            self.assertEqual(
                sorted(bends),
                [
                    "circle#dot",
                    "ellipse#oval",
                    "path#parabola",
                    "polyline#run",
                    "rect#card",
                ],
            )
            for shape, radius in (
                ("circle#dot", 10), ("ellipse#oval", 5), ("rect#card", 8), ("path#parabola", 10),
            ):  # fmt: skip
                self.assertAlmostEqual(
                    bends[shape]["radius"], radius, delta=0.05, msg=shape
                )
            self.assertIn(bends["ellipse#oval"]["at"], ([130, 50], [170, 50]))
            self.assertEqual(bends["path#parabola"]["at"], [410, 155])
            self.assertEqual(bends["polyline#run"]["at"], [79.5, 153.5])
            self.assertEqual(bends["polyline#run"]["segments"], 5)
            self.assertEqual(renders["unread"][0]["shape"], "path#broken")

    def bends_of(self, body):
        with tempfile.TemporaryDirectory() as out:
            page = os.path.join(out, "p.html")
            with open(page, "w", encoding="utf8") as fh:
                fh.write(f"<!doctype html><style>body {{ margin: 0 }}</style>{body}")
            proc = run("bends", page, "--out", out)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                renders = json.load(fh)
            for b in renders["bends"]:
                self.assertTrue(os.path.isfile(os.path.join(out, b["file"])), b)
            return renders, proc.stdout

    CLIPPED = (
        '<div style="overflow: hidden; width: 600px; height: 100px">'
        '<svg width="4000" height="100" style="display: block">{}</svg></div>'
    )

    def test_a_bend_clipped_off_the_page_is_named_and_the_rest_are_shot_903(self):
        renders, said = self.bends_of(
            self.CLIPPED.format(
                '<circle id="off" cx="3000" cy="50" r="20"/>'
                '<circle id="on" cx="100" cy="50" r="20"/>'
                '<circle id="left" cx="-60" cy="50" r="20"/>'
                '<circle id="above" cx="300" cy="-60" r="20"/>'
                '<circle id="below" cx="300" cy="3000" r="20"/>'
            )
        )
        self.assertEqual([b["shape"] for b in renders["bends"]], ["circle#on"])
        self.assertEqual(
            [b["shape"] for b in renders["outside"]],
            ["circle#off", "circle#left", "circle#above", "circle#below"],
        )
        self.assertIn("4 bend(s) lie outside the page's picture", said)
        self.assertIn("circle#off at (", said)

    def test_a_page_whose_every_bend_is_clipped_off_names_them_and_says_the_question_does_not_apply_903(
        self,
    ):
        renders, said = self.bends_of(
            self.CLIPPED.format('<circle id="off" cx="3000" cy="50" r="20"/>')
        )
        self.assertEqual((renders["bends"], renders["sheets"]), ([], []))
        self.assertIn("1 bend(s) lie outside", said)
        self.assertIn("vault.curves-look does not apply", said)

    def test_a_shape_the_page_does_not_draw_is_not_shot_903(self):
        svg = '<svg width="100" height="100"><circle id="{}" cx="50" cy="50" r="20"/></svg>'
        renders, said = self.bends_of(
            svg.format("drawn")
            + f"<details><summary>More</summary>{svg.format('shut')}</details>"
            + f'<div style="visibility: hidden">{svg.format("hidden")}</div>'
            + f"<details open><summary>More</summary>{svg.format('open')}</details>"
        )
        self.assertEqual(
            [b["shape"] for b in renders["bends"]], ["circle#drawn", "circle#open"]
        )
        self.assertEqual(renders["outside"], [])
        self.assertIn("2 bend(s) shot", said)

    def test_a_bend_below_the_first_screen_is_shot_903(self):
        renders, _ = self.bends_of(
            '<svg width="100" height="100" style="display: block; margin-top: 3000px">'
            '<circle id="low" cx="50" cy="50" r="20"/></svg>'
        )
        self.assertEqual([b["shape"] for b in renders["bends"]], ["circle#low"])
        self.assertEqual(renders["outside"], [])

    def test_a_page_with_no_curve_says_the_question_does_not_apply_and_names_the_route_for_css(
        self,
    ):
        with tempfile.TemporaryDirectory() as out:
            proc = run("bends", os.path.join(FIXTURES, "contacts.html"), "--out", out)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("vault.curves-look does not apply", proc.stdout)
            self.assertIn(
                "look.py zoom --scale 8 --width 1920 --height 945", proc.stdout
            )

    def test_a_second_run_deletes_the_renders_the_first_made(self):
        with tempfile.TemporaryDirectory() as out:
            run("bends", os.path.join(FIXTURES, "shapes.html"), "--out", out)
            stray = os.path.join(out, "notes.txt")
            with open(stray, "w", encoding="utf8") as fh:
                fh.write("not a render")
            proc = run("bends", os.path.join(FIXTURES, "bend.html"), "--out", out)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(
                sorted(os.listdir(out)),
                ["bend-1.png", "notes.txt", "renders.json", "sheet-1.png"],
            )


def clear(out):
    look_renders.conditions.clear_run(
        "look-renders.py", out, "renders.json", look_renders.images_of
    )


class Clear(unittest.TestCase):
    def test_an_out_folder_with_no_earlier_run_is_left_alone(self):
        with tempfile.TemporaryDirectory() as out:
            open(os.path.join(out, "notes.txt"), "w").close()
            clear(out)
            self.assertEqual(os.listdir(out), ["notes.txt"])

    def test_an_unreadable_renders_json_stops_the_run_naming_it(self):
        with tempfile.TemporaryDirectory() as out:
            path = os.path.join(out, "renders.json")
            with open(path, "w", encoding="utf8") as fh:
                fh.write('{"sheets": [')
            with (
                self.assertRaises(SystemExit) as stop,
                contextlib.redirect_stderr(io.StringIO()) as said,
            ):
                clear(out)
            self.assertEqual(stop.exception.code, 2)
            self.assertIn(f"{path} is not a run", said.getvalue())
            self.assertTrue(os.path.exists(path))


class Times(unittest.TestCase):
    def test_times_names_the_frames_rendered(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run(
                "contacts", os.path.join(FIXTURES, "contacts.html"),
                "--contact", "moving=#piece@0,20", "--times", "500,end", "--out", out,
            )  # fmt: skip
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                self.assertEqual(json.load(fh)["times"], [500, 1000])
            self.assertTrue(os.path.isfile(os.path.join(out, "moving-500ms-3x.png")))


class StagedBuilds(unittest.TestCase):
    FRAMES = os.path.join(HERE, "fixtures", "frames")

    def test_a_staggered_start_is_drawn_at_one_place_at_every_scale_259(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run(
                "contacts", os.path.join(self.FRAMES, "staggered.html"),
                "--contact", "late=#bottom@0,0", "--times", "500", "--out", out,
            )  # fmt: skip
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(out, "renders.json"), encoding="utf8") as fh:
                shots = json.load(fh)["shots"]
        self.assertEqual(len(shots), 3)
        self.assertEqual(len({tuple(s["at"]) for s in shots}), 1, shots)

    def test_a_chain_started_by_finish_events_cannot_be_rendered(self):
        for mode, extra in (("contacts", ["--contact", "top=#top@0,0"]), ("bends", [])):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as out:
                proc = run(
                    mode,
                    os.path.join(self.FRAMES, "chained.html"),
                    *extra,
                    "--out",
                    out,
                )
                self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
                self.assertIn(
                    "starts animations when others finish (div#bottom)", proc.stdout
                )

    def test_a_frame_loop_build_cannot_be_rendered_naming_it_unlike_every_contact_cropped(
        self,
    ):  # #546
        for mode, extra in (
            ("contacts", ["--contact", "joint=#logo@105,85"]),
            ("bends", []),
        ):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as out:
                proc = run(
                    mode, os.path.join(self.FRAMES, "raf-asset.html"), *extra, "--out", out
                )  # fmt: skip
                self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
                self.assertIn(
                    "by rewriting their style or attributes from a script, frame by frame (path#arch)",
                    proc.stdout,
                )
                self.assertIn("\nShoot it by hand with look.py zoom", proc.stdout)
                self.assertFalse(os.path.exists(os.path.join(out, "renders.json")))


class Arguments(unittest.TestCase):
    def test_a_contact_without_a_point_is_a_usage_error(self):
        proc = run(
            "contacts", os.path.join(FIXTURES, "contacts.html"),
            "--contact", "gap=#a", "--out", "x",
        )  # fmt: skip
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--contact wants NAME=X,Y", proc.stderr)

    def test_a_contact_whose_point_is_no_number_is_a_usage_error(self):  # #154
        proc = run(
            "contacts", os.path.join(FIXTURES, "contacts.html"),
            "--contact", "gap=1.2.3,4", "--out", "x",
        )  # fmt: skip
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--contact wants NAME=X,Y", proc.stderr)

    def test_times_that_are_not_numbers_are_a_usage_error(self):
        proc = run(
            "contacts", os.path.join(FIXTURES, "contacts.html"),
            "--contact", "gap=0,0", "--times", "soon", "--out", "x",
        )  # fmt: skip
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--times wants numbers of ms", proc.stderr)

    def test_a_contact_on_no_element_cannot_be_rendered(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run(
                "contacts", os.path.join(FIXTURES, "contacts.html"),
                "--contact", "lost=#nowhere@0,0", "--out", out,
            )  # fmt: skip
            self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
            self.assertIn("#nowhere", proc.stdout)
            self.assertIn("Image.NEAREST", proc.stdout)


class MissingPackages(unittest.TestCase):
    def test_a_missing_package_exits_3_naming_the_pinned_requirements(self):  # #256
        for package in ("numpy", "PIL"):
            with self.subTest(package):
                proc = without(package)
                self.assertEqual(proc.returncode, 3, proc.stderr)
                self.assertIn(f"look-renders.py: {package}", proc.stderr)
                self.assertIn(f"-r {REQUIREMENTS}", proc.stderr)


if __name__ == "__main__":
    child.main()
