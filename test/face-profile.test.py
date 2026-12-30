import contextlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import conditions  # noqa: E402
import runner  # noqa: E402
import siblings  # noqa: E402

SCRIPT = os.path.join(SCRIPTS, "face-profile.py")
face = siblings.load(SCRIPTS, "face-profile.py")
SETTING = ("family", "size", "weight", "style", "variation", "optical_sizing")
FIXTURES = os.path.join(HERE, "fixtures", "face")
CLOSE = 0.002  # guess, #501
RUN_S = 180  # guess, #501


def pangram(advance):
    return (35 * advance + 2000) / 43000


def run(page, *args):
    return child.run(
        [sys.executable, SCRIPT, os.path.join(FIXTURES, page), *args],
        timeout=RUN_S,
    )


class Profile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp()
        cls.addClassCleanup(shutil.rmtree, cls.out)
        stale = os.path.join(cls.out, "face-profile.json")
        with open(stale, "w", encoding="utf8") as fh:
            fh.write("{}")
        cls.proc = run("faces.html", "--out", cls.out)
        with open(stale, encoding="utf8") as fh:
            cls.got = json.load(fh)

    def faces(self, width):
        return self.got["widths"][str(width)]

    def one(self, width, **match):
        found = [
            f for f in self.faces(width) if all(f[k] == v for k, v in match.items())
        ]
        self.assertEqual(len(found), 1, f"{match} at {width}px: {found}")
        return found[0]

    def near(self, got, want):
        self.assertAlmostEqual(got, want, delta=CLOSE)

    def test_it_writes_the_profile_at_the_phone_and_desktop_widths_282(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stdout + self.proc.stderr)
        self.assertEqual(sorted(self.got["widths"]), ["1920", "390"])
        self.assertIn("written: ", self.proc.stdout)

    def test_the_body_setting_is_the_one_with_the_most_body_text(self):
        for width, size in ((1920, 16), (390, 18)):
            body = self.faces(width)[0]
            self.assertTrue(body.get("body"), body)
            self.assertEqual(
                (body["family"], body["size"]), ('"Fixture Flex", serif', size)
            )
            self.assertEqual(sum(f.get("body", False) for f in self.faces(width)), 1)

    def test_x_height_is_the_ex_unit_over_the_size(self):
        self.near(self.faces(1920)[0]["xheight"], 0.5)
        self.near(self.one(1920, size=14)["xheight"], 0.4)
        self.near(self.one(1920, size=16, size_adjust="0.6")["xheight"], 0.6)

    def test_width_is_the_face_own_without_the_page_spacing(self):
        self.near(self.faces(1920)[0]["width"], pangram(500 - 40 * 2 / 130))
        self.near(self.one(1920, size=14)["width"], pangram(450))
        self.near(self.one(1920, weight=700)["width"], pangram(530 - 40 * 2 / 130))

    def test_width_and_stem_are_read_at_the_optical_size_in_use(self):
        heading = self.one(1920, size=48, optical_sizing="auto")
        self.near(heading["width"], pangram(500 - 40 * 34 / 130))
        self.near(heading["stem"], (100 - 20 * 34 / 130) / 1000)
        held = self.one(1920, size=48, optical_sizing="none")
        self.near(held["width"], pangram(500))
        self.near(held["stem"], 0.1)

    def test_stem_follows_weight_and_grade(self):
        self.near(self.one(1920, size=14)["stem"], 0.06)
        self.near(self.one(1920, weight=700)["stem"], (160 - 20 * 2 / 130) / 1000)
        graded = self.one(1920, variation='"GRAD" 150')
        self.near(graded["stem"], (140 - 20 * 2 / 130) / 1000)
        self.near(graded["width"], self.faces(1920)[0]["width"])

    def test_axes_are_those_the_font_varies_on(self):
        self.assertEqual(self.faces(1920)[0]["axes"], ["wght", "wdth", "opsz", "GRAD"])
        plain = self.one(1920, size=14)
        self.assertEqual((plain["axes"], plain["opsz"]), ([], None))

    def test_opsz_in_use_is_the_size_unless_held_and_the_range_is_read(self):
        self.assertEqual(self.faces(1920)[0]["opsz"], {"in_use": 16, "range": [8, 144]})
        self.assertEqual(
            self.one(1920, size=12)["opsz"], {"in_use": 12, "range": [8, 144]}
        )
        self.assertEqual(
            self.one(1920, size=48, optical_sizing="none")["opsz"]["in_use"], None
        )
        pinned = self.one(1920, size=24)
        self.assertEqual(pinned["opsz"], {"in_use": 144, "range": [8, 144]})
        self.near(pinned["width"], pangram(460))

    def test_rendered_names_the_face_drawn_and_x_height_is_the_face_drawn(self):
        self.assertEqual(self.faces(1920)[0]["rendered"][0], "Fixture Flex")
        missing = self.one(1920, size=20)
        self.assertEqual(missing["rendered"], ["Fixture Plain"])
        self.near(missing["xheight"], 0.4)

    def test_headings_code_and_controls_are_told_apart_and_text_under_body_size_is_small(
        self,
    ):
        heading = self.one(1920, size=48, optical_sizing="auto")
        self.assertGreater(heading["roles"]["heading"], 0)
        self.assertEqual(heading["roles"]["body"], 0)
        plain = self.one(1920, size=14)
        self.assertEqual(plain["elements"], 2)
        self.assertGreater(plain["roles"]["code"], 0)
        self.assertGreater(plain["roles"]["control"], 0)
        self.assertTrue(plain["small"])
        self.assertTrue(self.one(1920, size=12)["small"])
        self.assertFalse(heading["small"])

    def test_hidden_and_clipped_text_are_not_read(self):
        sizes = {f["size"] for w in (390, 1920) for f in self.faces(w)}
        self.assertFalse(sizes & {30, 34, 36, 40}, sizes)


class Shots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser = cls.enterClassContext(runner.chromium())

    @contextlib.contextmanager
    def faces_page(self, page_file=None):
        url = (
            pathlib.Path(page_file or os.path.join(FIXTURES, "faces.html"))
            .resolve()
            .as_uri()
        )
        with conditions.open_page(
            self.browser,
            url,
            width=conditions.DESKTOP_WIDTH,
            timeout=runner.PLAY_TIMEOUT_MS,
        ) as page:
            conditions.settle(page)
            yield page

    def test_stem_samples_share_screenshots_769(self):
        with self.faces_page() as page:
            taken = []
            shot = page.screenshot
            page.screenshot = lambda **k: taken.append(k) or shot(**k)
            faces = face.profile(page)
        self.assertLess(len(taken), len(faces))

    def test_page_css_does_not_reach_the_samples_769(self):
        hostile = (
            "div { box-shadow: 0 0 40px #000; min-height: 100vh; width: 100% }"
            "* { transition: all .3s; outline: 9px solid #000 }"
            "*::before { content: ''; position: fixed; inset: 0; border: 60px solid #000 }"
            "body { contain: content; max-width: 600px; margin: 0 auto }"
            "body > * { animation: in 9s } @keyframes in { from { translate: -60px } }"
        )
        read = []
        for css in (":root {}", hostile):
            with self.faces_page() as page:
                page.add_style_tag(content=css)
                read.append(
                    {
                        tuple(f[k] for k in SETTING): (f["stem"], f["axes"])
                        for f in face.profile(page)
                    }
                )
        plain, styled = read
        self.assertEqual({k: styled[k] for k in plain}, plain)

    def test_samples_inherit_the_body_s_font_synthesis_769(self):
        with self.faces_page() as page:
            page.add_style_tag(
                content="body { font-synthesis: none } body * { font-weight: 700 }"
            )
            (plain,) = [f for f in face.profile(page) if f["size"] == 20]
        self.assertEqual(plain["rendered"], ["Fixture Plain"])
        self.assertAlmostEqual(plain["stem"], 0.06, delta=CLOSE)

    def test_popover_css_a_security_policy_protects_does_not_move_samples_769(self):
        rules = "[popover] { transform: translateY(8px); overflow: hidden; border-radius: 12px }"
        policy = '<meta http-equiv="Content-Security-Policy" content="style-src file:">'
        read = []
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "page.css").write_text(rules)
            for head in ("", policy):
                page_file = pathlib.Path(folder, "page.html")
                page_file.write_text(
                    f'{head}<link rel="stylesheet" href="page.css"><p>Body text</p>'
                )
                with self.faces_page(page_file) as page:
                    read.append([f["stem"] for f in face.profile(page)])
        self.assertEqual(*read)

    def test_samples_a_zoomed_page_would_overlap_are_read_alone_769(self):
        wanted = [
            ({"font-family": "serif", "font-weight": w}, {}) for w in ("400", "700")
        ]
        with self.faces_page() as page:
            zoom = 0.25  # guess, #769
            page.add_style_tag(content=f"html {{ zoom: {zoom} }}")
            page.evaluate(face.RULER_JS)
            ruler = face.Ruler(page)
            alone = [ruler.stems([one])[0] for one in wanted]
            self.assertNotEqual(*alone)
            self.assertEqual(ruler.stems(wanted), alone)


class Exits(unittest.TestCase):
    def test_a_page_with_no_text_exits_6(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run("none.html", "--out", out, "--widths", "1920")
            self.assertEqual(proc.returncode, 6, proc.stdout + proc.stderr)
            self.assertIn("1920px: no text drawn", proc.stdout)

    def test_a_width_outside_the_sweep_is_a_usage_error(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run("faces.html", "--out", out, "--widths", "100")
            self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
            self.assertIn("--widths wants widths from 320 to 2560", proc.stderr)


if __name__ == "__main__":
    child.main()
