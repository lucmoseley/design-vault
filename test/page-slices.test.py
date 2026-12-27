# #778
import json
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, HERE)
import child
import siblings

slicer = siblings.load(SCRIPTS, "page-slices.py")

LAPTOP, PHONE = "1536x889", "390x664"
STRIPE = 4
RED, BLUE, GREEN = (255, 0, 0), (0, 0, 255), (0, 255, 0)
HEADER = "<header style='position:sticky;top:0;height:60px;background:#f00;z-index:1'></header>"
FOOTBAR = "<nav style='position:fixed;bottom:0;left:0;right:0;height:50px;background:#00f'></nav>"


def colour(n):
    return (n % 250, n // 250, 128)


def stripes(count):
    return "".join(f"<i style='background:rgb{colour(n)}'></i>" for n in range(count))


def page(body, css="", script=""):
    return (
        "<!doctype html><meta name=viewport content='width=device-width'>"
        f"<style>body{{margin:0}} i{{display:block;height:{STRIPE}px}} {css}</style>"
        f"<body>{body}<script>{script}</script></body>"
    )


def pixels(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"))


class Slices(unittest.TestCase):
    def setUp(self):
        self.dir = self.enterContext(tempfile.TemporaryDirectory())
        self.out = os.path.join(self.dir, "slices")

    def slice(self, doc, *devices, code=0):
        url = os.path.join(self.dir, "page.html")
        with open(url, "w", encoding="utf8") as fh:
            fh.write(doc)
        flags = [f for d in devices or (PHONE,) for f in ("--device", d)]
        with mock.patch("builtins.print") as said:
            got = slicer.main([url, "--out", self.out, *flags])
        self.said = "\n".join(str(c.args[0]) for c in said.call_args_list)
        self.assertEqual(got, code, self.said)
        if code:
            return None
        with open(os.path.join(self.out, "slices.json"), encoding="utf8") as fh:
            return {d["device"]: d for d in json.load(fh)["devices"]}

    def columns(self, shot):
        return [pixels(os.path.join(self.out, s["file"]))[:, 5] for s in shot["slices"]]

    def assert_every_row_shows(self, shot, count, below=0):
        shown = set()
        for s, column in zip(shot["slices"], self.columns(shot), strict=True):
            for y, drawn in enumerate(column, round(s["y"]) - below):
                if 0 <= y < count * STRIPE and tuple(drawn) == colour(y // STRIPE):
                    shown.add(y)
        self.assertEqual(sorted(set(range(count * STRIPE)) - shown), [])

    def test_the_slices_cover_the_page_at_each_device_under_a_sticky_header(self):
        got = self.slice(page(HEADER + stripes(1500)), LAPTOP, PHONE)
        self.assertEqual(list(got), [LAPTOP, PHONE])
        for device, shot in got.items():
            with self.subTest(device):
                width, height = map(int, device.split("x"))
                self.assertGreater(len(shot["slices"]), 5)
                self.assert_every_row_shows(shot, 1500, below=60)
                for s in shot["slices"]:
                    self.assertRegex(
                        s["file"],
                        rf"^slice-{device}-{s['n']:02d}-\d{{8}}T\d{{6}}Z\.png$",
                    )
                    drawn = pixels(os.path.join(self.out, s["file"]))
                    self.assertEqual(drawn.shape, (height, width, 3))
                    self.assertTrue((drawn[:60] == RED).all())
                last = shot["slices"][-1]
                self.assertEqual(last["y"] + height, 60 + 1500 * STRIPE)

    def test_a_page_shorter_than_the_window_is_one_slice(self):
        got = self.slice(page(stripes(20)))
        self.assertEqual([s["n"] for s in got[PHONE]["slices"]], [1])

    def test_a_bar_fixed_to_the_bottom_hides_nothing(self):
        doc = page(stripes(900) + "<div style='height:50px'></div>" + FOOTBAR)
        self.assert_every_row_shows(self.slice(doc)[PHONE], 900)

    def test_a_header_that_hides_on_the_way_down_is_met_going_down(self):
        tabs = "<nav style='position:sticky;top:0;height:30px;background:#00f'></nav>"
        script = """
          let last = 0;
          addEventListener('scroll', () => {
            document.querySelector('header').style.visibility = scrollY > last && scrollY > 1200 ? 'hidden' : '';
            last = scrollY;
          });
        """
        got = self.slice(page(HEADER + tabs + stripes(1000), script=script))[PHONE]
        self.assert_every_row_shows(got, 1000, below=90)
        red = [bool((c[0] == RED).all()) for c in self.columns(got)]
        self.assertEqual(red, [s["y"] <= 1200 for s in got["slices"]])

    def test_a_full_window_backdrop_is_no_bar(self):
        back = "<div style='position:fixed;inset:0;background:#eee;z-index:-1'></div>"
        got = self.slice(page(back + stripes(664)))[PHONE]
        self.assertEqual([s["y"] for s in got["slices"]], [0, 664, 1328, 1992])

    def test_a_page_past_20000_px_is_shot_window_by_window(self):
        from playwright.sync_api import Page

        with mock.patch.object(
            Page, "screenshot", autospec=True, side_effect=Page.screenshot
        ) as shot:
            got = self.slice(page(HEADER + stripes(6000)))[PHONE]
        self.assert_every_row_shows(got, 6000, below=60)
        self.assertEqual(shot.call_count, len(got["slices"]))
        for call in shot.call_args_list:
            self.assertEqual(set(call.kwargs), {"path"})

    def test_a_page_that_scrolls_inside_a_panel_is_sliced_there(self):
        css = "body{height:100vh;overflow:hidden} main{height:100%;overflow-y:auto}"
        got = self.slice(page(f"<main id=app>{HEADER}{stripes(700)}</main>", css))
        self.assertEqual(got[PHONE]["scrolls"], "main#app")
        self.assert_every_row_shows(got[PHONE], 700, below=60)
        self.assertIn("scrolling main#app", self.said)

    def test_scroll_snap_leaves_no_gap(self):
        css = "html{scroll-snap-type:y mandatory} section{height:700px;scroll-snap-align:start}"
        rows = stripes(700).split("</i>")
        body = "".join(
            f"<section>{'</i>'.join(rows[k : k + 175])}</i></section>"
            for k in range(0, 700, 175)
        )
        self.assert_every_row_shows(self.slice(page(body, css))[PHONE], 700)

    def test_what_loads_as_the_reader_scrolls_is_in(self):
        script = """
          new IntersectionObserver((seen, watch) => {
            if (!seen.some((s) => s.isIntersecting)) return;
            watch.disconnect();
            document.body.insertAdjacentHTML('beforeend', '<div style="height:2000px;background:#0f0"></div>');
          }).observe(document.querySelector('b'));
        """
        got = self.slice(page(stripes(500) + "<b>end</b>", script=script))[PHONE]
        self.assertTrue((self.columns(got)[-1] == GREEN).all())

    def test_a_part_that_draws_after_a_wait_is_shot_drawn(self):
        script = """
          new IntersectionObserver((seen, watch) => {
            if (!seen.some((s) => s.isIntersecting)) return;
            watch.disconnect();
            setTimeout(() => { document.querySelector('b').style.background = '#0f0'; }, 300);
          }).observe(document.querySelector('b'));
        """
        css = "b{display:block;height:664px}"
        body = stripes(333) + "<b></b>" + stripes(1000)
        got = self.slice(page(body, css, script))[PHONE]
        self.assertTrue((self.columns(got)[2][STRIPE:] == GREEN).all())

    def test_a_page_that_will_not_stop_between_its_snaps_is_refused(self):
        css = "html{scroll-snap-type:y mandatory!important} section{height:700px;scroll-snap-align:start}"
        self.slice(page("<section></section>" * 4, css), code=6)

    def test_a_timed_reveal_is_shot_at_its_end(self):
        css = "div{height:900px;background:#0f0;opacity:0;transition:opacity 30s} .in{opacity:1}"
        script = """
          const io = new IntersectionObserver((seen) => seen.forEach((s) => s.target.classList.toggle('in', s.isIntersecting)));
          document.querySelectorAll('div').forEach((d) => io.observe(d));
        """
        got = self.slice(page("<div></div>" * 3, css, script))[PHONE]
        for column in self.columns(got):
            self.assertTrue((column == GREEN).all())

    def test_a_scroll_driven_move_is_shot_where_the_scroll_puts_it(self):
        css = (
            "@keyframes on{from{background:rgb(0,0,0)}to{background:rgb(200,0,0)}}"
            "body{height:3000px}"
            "p{position:fixed;top:0;margin:0;width:100%;height:664px;animation:on linear;animation-timeline:scroll()}"
        )
        got = self.slice(page("<p></p>", css))[PHONE]
        reds = [int(c[300][0]) for c in self.columns(got)]
        self.assertEqual(reds, sorted(set(reds)))
        self.assertEqual((reds[0], reds[-1]), (0, 200))

    def test_a_page_that_moves_its_own_scroll_is_refused(self):
        script = "addEventListener('scroll', () => scrollTo(0, 0));"
        self.slice(page(stripes(600), script=script), code=6)
        self.assertIn("scrolls itself to 0 px", self.said)

    def test_a_page_that_never_ends_is_refused(self):
        script = """
          addEventListener('scroll', () => {
            const more = document.createElement('div');
            more.style.height = '2000px';
            document.body.append(more);
          });
        """
        self.slice(page(stripes(400), script=script), code=6)
        self.assertIn(f"runs past {slicer.MAX_SLICES} screens", self.said)

    def test_phone_slices_share_a_sheet_at_full_size(self):
        got = self.slice(page(stripes(1000)), LAPTOP, PHONE)
        self.assertEqual(
            got[LAPTOP]["show"], [s["file"] for s in got[LAPTOP]["slices"]]
        )
        slices, show = got[PHONE]["slices"], got[PHONE]["show"]
        self.assertEqual((len(slices), len(show)), (7, 3))
        self.assertRegex(show[0], rf"^sheet-{PHONE}-01-\d{{8}}T\d{{6}}Z\.png$")
        gap, top = slicer.GAP, slicer.GAP + slicer.LABEL
        for i, s in enumerate(slices):
            board = pixels(os.path.join(self.out, show[i // 3]))
            left = gap + i % 3 * (390 + gap)
            want = pixels(os.path.join(self.out, s["file"]))
            self.assertTrue((board[top : top + 664, left : left + 390] == want).all())
        self.assertRegex(self.said, rf"{PHONE}: 7 slice\(s\), 3 image\(s\) to show")

    def test_a_second_run_leaves_only_its_own_images(self):
        first = self.slice(page(stripes(1000)))[PHONE]
        kept = os.path.join(self.out, "note.png")
        open(kept, "w").close()
        with mock.patch.object(
            slicer.conditions, "stamp", return_value="20990101T000000Z"
        ):
            second = self.slice(page(stripes(100)))[PHONE]
        self.assertGreater(len(first["slices"]), 1)
        self.assertEqual(
            set(os.listdir(self.out)),
            {"note.png", "slices.json", second["slices"][0]["file"], *second["show"]},
        )

    def test_a_device_must_be_a_window_the_checks_can_render(self):
        for flags, why in (
            (["--device", "390"], "--device wants WxH"),
            (["--device", "200x600"], "wants a width of 320–2560"),
            (["--device", PHONE, "--device", PHONE], "names one window twice"),
            ([], "the following arguments are required: --device"),
        ):
            with self.subTest(flags):
                proc = child.run(
                    [
                        sys.executable,
                        os.path.join(SCRIPTS, "page-slices.py"),
                        __file__,
                        "--out",
                        self.out,
                        *flags,
                    ],
                    timeout=60,
                )
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertRegex(proc.stderr, re.escape(why))


if __name__ == "__main__":
    child.main()
