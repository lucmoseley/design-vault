import contextlib
import datetime
import http.server
import io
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
import child  # noqa: E402
import localhost  # noqa: E402
import siblings  # noqa: E402

slicer = siblings.load(SCRIPTS, "page-slices.py")

LAPTOP, PHONE = "1536x889", "390x664"
STRIPE = 4
RED, BLUE, GREEN = (255, 0, 0), (0, 0, 255), (0, 255, 0)
HEADER = "<header style='position:sticky;top:0;height:60px;background:#f00;z-index:1'></header>"
FOOTBAR = "<nav style='position:fixed;bottom:0;left:0;right:0;height:50px;background:#00f'></nav>"
MARK = "<u style='position:fixed;left:100px;top:0;width:9px;height:9px;background:#fff;z-index:1'></u>"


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

    def slice(self, doc, *devices, flags=(), code=0, now=None):
        url = os.path.join(self.dir, "page.html")
        with open(url, "w", encoding="utf8") as fh:
            fh.write(doc)
        windows = [f for d in devices or (PHONE,) for f in ("--device", d)]
        with mock.patch("builtins.print") as said:
            got = slicer.main([url, "--out", self.out, *windows, *flags], now)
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

    def assert_ground(self, css, cases):
        for flags, ground in cases:
            with self.subTest(flags=flags):
                shots = self.slice(page("<p>Open daily</p>", css), flags=flags)
                file = shots[PHONE]["slices"][0]["file"]
                self.assertEqual(
                    tuple(pixels(os.path.join(self.out, file))[5, 5]), ground
                )

    def assert_drew_nothing(self, doc, blank, *devices):
        self.slice(doc, *devices, code=6)
        self.assertIn(f"drew nothing at {blank}", self.said)
        self.assertEqual(os.listdir(self.out), [])

    def test_a_page_that_draws_nothing_is_refused(self):
        doc = page("<div id=root></div>", script="throw new Error('boot')")
        self.assert_drew_nothing(doc, PHONE)

    def test_a_page_blank_at_one_device_is_refused_naming_it(self):
        doc = page("<p>Open daily</p>", "@media (max-width:500px){p{display:none}}")
        self.assert_drew_nothing(doc, PHONE, LAPTOP, PHONE)

    def test_a_blank_first_screen_above_content_is_sliced(self):
        got = self.slice(page("<div style='height:700px'></div><p>Open daily</p>"))
        self.assertGreater(len(got[PHONE]["slices"]), 1)

    def test_flat_bands_of_different_colours_are_sliced(self):
        css = "div{height:100vh;background:#c33} div+div{background:#36c}"
        got = self.slice(page("<div></div><div></div>", css))
        self.assertEqual(len(got[PHONE]["slices"]), 2)

    def test_one_short_line_on_a_plain_ground_is_sliced(self):
        got = self.slice(page("<p>Open daily</p>", "body{background:#234;color:#fff}"))
        self.assertEqual(len(got[PHONE]["slices"]), 1)

    def test_a_scheme_shoots_the_page_in_that_theme(self):
        self.assert_ground(
            "body{height:100vh;background:#00f} @media (prefers-color-scheme:dark){body{background:#0f0}}",
            (
                ((), BLUE),
                (("--scheme", "dark"), GREEN),
                (("--scheme", "light"), BLUE),
            ),
        )

    def test_reduced_motion_shoots_the_reduced_version(self):
        self.assert_ground(
            "body{height:100vh;background:#00f} @media (prefers-reduced-motion:reduce){body{background:#0f0}}",
            (((), BLUE), (("--reduced-motion",), GREEN)),
        )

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
        self.assertGreaterEqual(shot.call_count, len(got["slices"]))
        for call in shot.call_args_list:
            self.assertEqual(call.kwargs, {})

    def test_a_page_that_scrolls_inside_a_panel_is_sliced_there(self):
        css = "body{height:100vh;overflow:hidden} main{height:100%;overflow-y:auto}"
        got = self.slice(page(f"<main id=app>{HEADER}{stripes(700)}</main>", css))
        self.assertEqual({s["scrolls"] for s in got[PHONE]["slices"]}, {"main#app"})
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
        self.assertIn("will not stop at", self.said)

    def test_a_timed_reveal_is_shot_at_its_end(self):
        css = "div{height:900px;background:#0f0;opacity:0;transition:opacity 30s} .in{opacity:1}"
        script = """
          const io = new IntersectionObserver((seen) => seen.forEach((s) => s.target.classList.toggle('in', s.isIntersecting)));
          document.querySelectorAll('div').forEach((d) => io.observe(d));
        """
        got = self.slice(page(MARK + "<div></div>" * 3, css, script))[PHONE]
        for column in self.columns(got):
            self.assertTrue((column == GREEN).all())

    def test_a_scroll_driven_move_is_shot_where_the_scroll_puts_it(self):
        css = (
            "@keyframes on{from{background:rgb(0,0,0)}to{background:rgb(200,0,0)}}"
            "body{height:3000px}"
            "p{position:fixed;top:0;margin:0;width:100%;height:664px;animation:on linear;animation-timeline:scroll()}"
        )
        got = self.slice(page(MARK + "<p></p>", css))[PHONE]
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
        self.assertIn(f"runs past {slicer.conditions.SCREENS_MOST} screens", self.said)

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
        later = datetime.datetime(2099, 1, 1, tzinfo=datetime.UTC)
        second = self.slice(page(stripes(100)), now=later)[PHONE]
        self.assertGreater(len(first["slices"]), 1)
        self.assertEqual(
            set(os.listdir(self.out)),
            {"note.png", "slices.json", second["slices"][0]["file"], *second["show"]},
        )

    def test_every_part_that_scrolls_is_sliced(self):
        body_scrolls = "html,body{height:100%;overflow-x:hidden}"
        beside_footer = "html,body{height:100%} main{height:100%;overflow-y:auto}"
        footer = "<footer style='height:40px;background:#0f0'></footer>"
        for name, css, body in (
            ("body", body_scrolls, stripes(700)),
            ("panel and page", beside_footer, f"<main>{stripes(700)}</main>{footer}"),
        ):
            with self.subTest(name):
                got = self.slice(page(body, css))[PHONE]
                self.assert_every_row_shows(self.moved(got), 700)
        self.assertTrue((self.columns(got)[-1][-40:] == GREEN).all())

    def moved(self, shot):
        inner = [s for s in shot["slices"] if s["scrolls"]]
        return {**shot, "slices": inner}

    def test_what_a_fixed_part_hides_shows_on_the_next_slice(self):
        cookie = "position:fixed;bottom:0;left:0;right:0;height:300px;background:#00f"
        button = "position:fixed;bottom:0;left:0;width:60px;height:60px;background:#00f"
        for style, tall in ((cookie, 300), (button, 60)):
            for shadow in (False, True):
                with self.subTest(tall, shadow=shadow):
                    bar = f'<b style="{style}"></b>'
                    script = f"document.querySelector('span').attachShadow({{mode:'open'}}).innerHTML = '{bar}';"
                    doc = page(
                        stripes(700)
                        + f"<div style='height:{tall}px'></div>"
                        + ("<span></span>" if shadow else bar),
                        script=script if shadow else "",
                    )
                    self.assert_every_row_shows(self.slice(doc)[PHONE], 700)

    def test_a_fixed_part_no_scroll_moves_clear_is_reported(self):
        style = (
            "position:fixed;top:100px;left:0;width:100px;height:500px;background:#00f"
        )
        self.slice(page(stripes(700) + f"<b id=chat style='{style}'></b>"))
        self.assertIn("b#chat is fixed over the page", self.said)
        self.slice(page(stripes(700) + f"<b style='{style};z-index:-1'></b>"))
        self.assertNotIn("is fixed over the page", self.said)

    def test_bars_that_leave_no_room_are_refused(self):
        bar = "position:fixed;left:0;right:0;height:332px"
        body = f"<b style='{bar};top:0'></b><b style='{bar};bottom:0'></b>"
        self.slice(page(stripes(700) + body), code=6)
        self.assertIn("leave no room to read between them", self.said)

    def test_a_reveal_a_script_draws_is_shot_at_its_end(self):
        css = "div{height:2000px;background:#0f0}"
        script = """
          let from;
          const draw = (now) => {
            const shown = Math.min(1, (now - from) / 1000);
            document.querySelector('div').style.opacity = shown;
            if (shown < 1) requestAnimationFrame(draw);
          };
          addEventListener('scroll', () => { from = performance.now(); requestAnimationFrame(draw); });
        """
        got = self.slice(page(MARK + "<div></div>", css, script))[PHONE]
        for column in self.columns(got):
            self.assertTrue((column == GREEN).all())
        self.assertTrue(all(s["still"] for s in got["slices"]))

    def test_a_page_that_never_stops_moving_is_shot_and_reported(self):
        css = "b{display:block;height:664px;animation:hue 1s linear infinite} @keyframes hue{from{background:#f00}to{background:#00f}}"
        with mock.patch.object(slicer, "MOVING_S", 0.5):
            got = self.slice(page(MARK + "<b></b>", css))[PHONE]
        self.assertEqual([s["still"] for s in got["slices"]], [False])
        self.assertIn("still moving when shot: slice 1", self.said)

    def test_an_animation_held_at_rate_0_does_not_stop_the_run(self):
        script = "document.body.animate({opacity:[1,1]}, 1000).playbackRate = 0;"
        self.slice(page(stripes(100), script=script))

    def test_a_run_that_fails_leaves_no_images(self):
        css = "@media (min-width:1000px){html{scroll-snap-type:y mandatory!important} section{height:900px;scroll-snap-align:start}}"
        doc = page("<section></section>" * 4, css)
        self.slice(doc, PHONE, "1536x800", code=6)
        self.assertEqual(os.listdir(self.out), [])

    def test_a_live_site_sees_a_plain_browser_and_an_error_page_is_refused(self):
        class Site(localhost.Quiet, http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                refused = "Headless" in self.headers["User-Agent"] or self.path == "/x"
                self.send_response(403 if refused else 200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(page(stripes(300)).encode())

        with localhost.served(Site) as home:
            flags = ["--out", self.out, "--device", PHONE]
            with mock.patch("builtins.print") as said:
                self.assertEqual(slicer.main([home + "/", *flags]), 0)
                self.assertEqual(slicer.main([home + "/x", *flags]), 6)
            self.assertIn("answered HTTP 403", str(said.call_args_list))

    def test_the_images_are_priced_in_full_sheets(self):
        self.slice(page(stripes(700)), LAPTOP)
        self.assertIn("4 image(s) for a critic, counting as 5 sheet(s)", self.said)

    def test_a_slices_json_it_did_not_write_stops_the_run(self):
        os.makedirs(self.out, exist_ok=True)
        path = os.path.join(self.out, "slices.json")
        for text in ("{", "{}", "[]"):
            with self.subTest(text), open(path, "w", encoding="utf8") as fh:
                fh.write(text)
            with (
                self.assertRaises(SystemExit) as stop,
                contextlib.redirect_stderr(io.StringIO()) as said,
            ):
                slicer.main([__file__, "--out", self.out, "--device", PHONE])
            self.assertEqual(stop.exception.code, 2)
            self.assertIn(f"{path} is not a run", said.getvalue())
            self.assertTrue(os.path.exists(path))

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
    child.main(workers=child.CHROMIUM_WORKERS)
