import contextlib
import functools
import http.server
import json
import os
import shutil
import struct
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

shift_window = siblings.load(SCRIPTS, "shift-window.py")

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-load.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "load")
# guess, #170
RUN_TIMEOUT_S = 180


def run(page, *args):
    return child.run(
        [
            sys.executable,
            SCRIPT,
            page if "://" in page else os.path.join(FIXTURES, page),
            *args,
        ],
        timeout=RUN_TIMEOUT_S,
    )


def scratch(test):
    out = tempfile.mkdtemp(prefix="check-load-")
    test.addCleanup(shutil.rmtree, out)
    return out


@contextlib.contextmanager
def serving(handler):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


class Timing(unittest.TestCase):
    def judged(self, page, code, **answers):
        proc = run(page, "--runs", "1")
        said = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, code, said)
        for name, answer in answers.items():
            record = "vault." + name.replace("_", "-")
            self.assertIn(f"\n{record}: {answer}\n", proc.stdout, said)
        return proc.stdout

    def test_an_unsized_image_under_the_heading_shifts_the_layout(self):
        out = self.judged("unsized-image.html", 1, layout_shift="fail")
        self.assertRegex(out, r"  - p[^:]*: CLS 0\.\d+, over 0\.1")

    def test_the_same_image_sized_shifts_nothing(self):
        self.judged("sized-image.html", 0, load="pass", layout_shift="pass")

    def test_a_shift_3_s_after_load_is_caught(self):
        self.judged("shift-late.html", 1, layout_shift="fail")

    def test_a_shift_that_only_scrolling_to_the_foot_brings_on_is_caught(self):
        self.judged("shift-on-scroll.html", 1, layout_shift="fail")

    def test_a_shift_answering_a_tap_is_left_out(self):
        self.judged("shift-on-tap.html", 0, layout_shift="pass", input_delay="pass")

    def test_a_control_that_blocks_on_a_tap_fails(self):
        out = self.judged("slow-control.html", 1, input_delay="fail")
        self.assertIn('button#slow "Check availability"', out)
        self.assertIn("ms to answer a tap after it loaded", out)

    def test_a_control_that_blocks_on_a_key_fails(self):
        out = self.judged("slow-key.html", 1, input_delay="fail")
        self.assertIn("key press", out)

    def test_a_page_that_blocks_only_while_it_loads_fails(self):
        out = self.judged("blocks-while-loading.html", 1, input_delay="fail")
        self.assertIn("while the page loaded", out)
        self.assertNotIn("after it loaded", out)

    def test_links_and_forms_are_pressed_without_leaving_the_page(self):
        out = self.judged("quick-controls.html", 0, input_delay="pass")
        self.assertIn("of 7 interaction(s)", out)

    def test_a_covered_control_leaves_input_delay_not_judged(self):
        out = self.judged("covered-control.html", 0, input_delay="not judged")
        self.assertIn("a control not reached", out)

    def test_controls_off_the_screen_are_brought_on_or_passed_over(self):
        out = self.judged("off-screen-controls.html", 0, input_delay="pass")
        self.assertIn("of 5 interaction(s)", out)

    def test_a_block_is_caught_where_the_first_control_is_below_the_screen(self):
        out = self.judged("blocks-below-screen.html", 1, input_delay="fail")
        self.assertIn("while the page loaded", out)

    def test_a_page_that_sends_itself_on_by_script_is_judged(self):
        self.judged("redirects.html", 0, input_delay="pass")

    def test_a_link_to_a_new_tab_is_not_followed(self):
        asked = []

        class Seen(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                asked.append(self.path)

        with serving(functools.partial(Seen, directory=FIXTURES)) as at:
            proc = child.run(
                [sys.executable, SCRIPT, f"{at}/new-tab.html", "--runs", "1"],
                timeout=RUN_TIMEOUT_S,
            )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse([p for p in asked if "at-once" in p], asked)

    def test_a_control_a_route_change_removed_is_pressed_on_a_fresh_load(self):
        out = self.judged("route-change.html", 0, input_delay="pass")
        self.assertIn("of 5 interaction(s)", out)

    def test_controls_past_the_20th_are_counted_as_not_pressed(self):
        out = self.judged("many-controls.html", 0, input_delay="pass")
        self.assertIn("2 more control(s) not pressed", out)

    def test_a_page_with_nothing_to_press_has_no_input_delay(self):
        self.judged("at-once.html", 0, input_delay="no match")

    def test_a_dev_server_is_not_timed(self):
        for page in (
            "dev-vite.html",
            "dev-next.html",
            "dev-next-old.html",
            "dev-webpack.html",
        ):
            with self.subTest(page):
                out = self.judged(
                    page,
                    8,
                    load="not judged",
                    layout_shift="not judged",
                    input_delay="not judged",
                )
                self.assertIn("serve the production build", out)


def shifts(*at):
    return [{"at": ms, "value": 0.06, "moved": [f"p#{ms}"]} for ms in at]


class Windows(unittest.TestCase):
    def test_shifts_under_1_s_apart_add_up(self):
        self.assertAlmostEqual(shift_window.layout_shift(shifts(0, 900))[0], 0.12)

    def test_a_1_s_gap_starts_another_window(self):
        self.assertAlmostEqual(shift_window.layout_shift(shifts(0, 1000))[0], 0.06)

    def test_a_window_ends_at_5_s(self):
        value, moved = shift_window.layout_shift(shifts(*range(0, 6300, 900)))
        self.assertAlmostEqual(value, 0.36)
        self.assertNotIn("p#5400", moved)

    def test_a_shift_seen_only_in_the_pressing_run_counts(self):
        value, _ = shift_window.worst_shift([[]], [[], shifts(0, 500)])
        self.assertAlmostEqual(value, 0.12)


def bmp(path, width, height):
    size = width * height * 3
    head = b"BM" + struct.pack("<IHHI", 54 + size, 0, 0, 54)
    head += struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, size, 0, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(head + os.urandom(size))


class Files(unittest.TestCase):
    def read(self, page):
        out = scratch(self)
        proc = run(page, "--files", "--out", out)
        with open(os.path.join(out, "files.json"), encoding="utf8") as fh:
            found = {f["id"]: f for f in json.load(fh)["findings"]}
        missed = any(f["answer"] == "fail" for f in found.values())
        self.assertEqual(proc.returncode, int(missed), proc.stdout + proc.stderr)
        return found, proc.stdout + proc.stderr

    def answered(self, page, record, answer):
        found, said = self.read(page)
        self.assertEqual(found[record]["answer"], answer, said)
        return found[record]

    def test_an_unsized_image_has_no_space_reserved(self):
        for page in (
            "unsized-image.html",
            "unsized-below-fold.html",
            "unsized-video.html",
        ):
            with self.subTest(page):
                self.answered(page, "vault.image-space", "fail")

    def test_space_reserved_by_attributes_or_css_passes(self):
        for page in ("sized-image.html", "reserved-by-css.html"):
            with self.subTest(page):
                self.answered(page, "vault.image-space", "pass")

    def page(self, body, **files):
        out = scratch(self)
        for name, data in files.items():
            path = os.path.join(out, name.replace("_", "."))
            if callable(data):
                data(path)
            else:
                with open(path, "wb") as fh:
                    fh.write(data)
        path = os.path.join(out, "page.html")
        with open(path, "w", encoding="utf8") as fh:
            fh.write(f"<!doctype html><title>weight</title>{body}")
        return path

    def test_a_first_load_over_5000_kib_fails_and_names_the_heaviest_file(self):
        page = self.page(
            '<img src="big.bmp" width="200" height="200" alt="">',
            big_bmp=lambda path: bmp(path, 1400, 1300),
        )
        found = self.answered(page, "vault.page-weight", "fail")
        self.assertIn("big.bmp", found["misses"][0]["what"])

    def test_a_file_over_the_limit_that_is_sent_compressed_passes(self):
        page = self.page(
            '<script src="big.js"></script><p>Hello</p>',
            big_js=b"// hello\n" * 700_000,
        )
        self.answered(page, "vault.page-weight", "pass")

    def test_a_web_font_that_is_not_woff2_fails(self):
        for name in ("plain.ttf", "flex.woff"):
            with self.subTest(name):
                with open(os.path.join(FIXTURES, name), "rb") as fh:
                    data = fh.read()
                page = self.page(
                    f"<style>@font-face{{font-family:F;src:url({name})}}"
                    "p{font-family:F}</style><p>Hello</p>",
                    **{name.replace(".", "_"): data},
                )
                found = self.answered(page, "vault.page-weight", "fail")
                self.assertIn(name, found["misses"][0]["where"])

    def test_a_lazy_image_slow_to_arrive_is_still_judged(self):
        class Slow(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                if self.path.endswith("?slow"):
                    time.sleep(3)
                return super().do_GET()

        page = self.page(
            '<div style="height:20000px"></div>'
            '<img src="photo.svg?slow" loading="lazy" alt="">',
            photo_svg=b'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200"/>',
        )
        with serving(functools.partial(Slow, directory=os.path.dirname(page))) as at:
            found, said = self.read(f"{at}/page.html")
        self.assertEqual(found["vault.image-space"]["answer"], "fail", said)

    def test_a_video_whose_size_cannot_be_read_is_not_judged(self):
        page = self.page('<video src="gone.mp4" preload="none"></video>')
        self.answered(page, "vault.image-space", "not judged")

    def test_a_dev_server_is_not_weighed(self):
        found, said = self.read("dev-vite.html")
        self.assertEqual(found["vault.page-weight"]["answer"], "not judged", said)


if __name__ == "__main__":
    # measured: input delay read over 200 ms at 4 workers, lander run 52772673133, #915
    child.main(workers=2)
