# #836
import io
import os
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, HERE)
import child  # noqa: E402
import siblings  # noqa: E402

page_shot = siblings.load(SCRIPTS, "page-shot.py")

PAGE = (
    "<!doctype html><body style='margin:0;font:16px serif'>"
    "<header style='position:fixed;top:0;left:0;right:0;height:60px;background:rgba(200,0,0,.6)'>fixed</header>"
    "<nav style='position:sticky;top:0;height:40px;background:#0a0'>sticky</nav>"
    "<div style='height:100vh;background:linear-gradient(#123,#cde)'>hero</div>"
    + "".join(
        f"<p style='margin:0;padding:13.3px;background:hsl({i * 13},60%,70%);box-shadow:0 3px 9px #0008'>row {i}</p>"
        for i in range(60)
    )
    + "<footer style='position:fixed;bottom:0;height:30px;width:100%;background:#00f8'>foot</footer></body>"
)
VIEW = {"width": 320, "height": 400}
# guess: 300 rows a band, so the 60-row page takes more than two (#836)
TILE = VIEW["width"] * 300


def decoded(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))


class Chromium(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        cls.play = sync_playwright().start()
        cls.browser = cls.play.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.play.stop()

    def page(self, scale):
        page = self.browser.new_page(viewport=VIEW, device_scale_factor=scale)
        self.addCleanup(page.close)
        page.set_content(PAGE)
        return page

    def counted(self, page):
        heights, shoot = [], page.screenshot

        def screenshot(**options):
            heights.append(options["clip"]["height"])
            return shoot(**options)

        page.screenshot = screenshot
        return heights

    def test_the_tiles_stitch_to_playwrights_full_page_pixels(self):
        for scale in (1, 1.1, 2):
            with self.subTest(scale=scale):
                page = self.page(scale)
                whole = decoded(page.screenshot(full_page=True, animations="disabled"))
                heights = self.counted(page)
                got = page_shot.rgb(page, tile_pixels=TILE, animations="disabled")
                self.assertGreater(len(heights), 2)
                self.assertEqual(got.shape, whole.shape)
                self.assertTrue((got == whole).all())

    def test_a_clip_with_fractional_edges_matches_playwrights_clip(self):
        clip = {"x": 10.5, "y": 7.25, "width": 200.5, "height": 1500.75}
        for scale in (1.1, 2):
            with self.subTest(scale=scale):
                page = self.page(scale)
                whole = decoded(page.screenshot(full_page=True, clip=clip))
                got = page_shot.rgb(page, clip, tile_pixels=TILE)
                self.assertEqual(got.shape, whole.shape)
                self.assertTrue((got == whole).all())

    def test_836_no_capture_holds_more_device_pixels_than_a_tile(self):
        for scale in (1, 2):
            with self.subTest(scale=scale):
                page = self.page(scale)
                heights = self.counted(page)
                height = page.evaluate("document.documentElement.scrollHeight")
                page_shot.png(page, tile_pixels=TILE)
                self.assertLessEqual(max(heights) * VIEW["width"] * scale * scale, TILE)
                self.assertAlmostEqual(sum(heights), height)

    def test_png_and_save_write_the_stitched_pixels(self):
        page = self.page(1)
        want = page_shot.rgb(page, tile_pixels=TILE)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "page.png")
            page_shot.save(page, path, tile_pixels=TILE)
            with open(path, "rb") as fh:
                self.assertTrue((decoded(fh.read()) == want).all())
        self.assertTrue((decoded(page_shot.png(page, tile_pixels=TILE)) == want).all())

    def test_a_clip_off_the_page_raises_playwrights_own_error(self):
        from playwright.sync_api import Error

        page = self.page(1)
        with self.assertRaisesRegex(Error, "Clipped area is either empty"):
            page_shot.rgb(page, {"x": 0, "y": 99_999, "width": 10, "height": 10})


if __name__ == "__main__":
    child.main()
