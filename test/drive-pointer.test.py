import os
import pathlib
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

PAGE = pathlib.Path(HERE, "fixtures", "drivers", "pointer.html").resolve().as_uri()


RUNNER = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "runner.py"
)
DRIVER = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "drive-pointer.py"
)
SCRIPTS = os.path.dirname(RUNNER)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

runner = siblings.load(SCRIPTS, os.path.basename(RUNNER))
pointer = siblings.load(SCRIPTS, os.path.basename(DRIVER))
# measured 0 failed of 12 runs at load 13-21, #763
TEST_CAP_MS = 800
# measured 0 failed of 12 runs at load 14-18, #1018
TEST_QUIET_MS = 150
# measured 0 failed and 0 mutants survived of 24 runs at load 16-22, #852
TEST_UNSETTLED_CAP_MS = 300
# guess, #852
TEST_DRAG_MS = 2 * pointer.FRAME_MS
browser = child.per_process(runner.chromium)
pages = {}


def page_for(init_script):
    page = pages.get(init_script)
    if page is None:
        page = pages[init_script] = browser().new_page()
        if init_script:
            page.add_init_script(init_script)
    return page


def reload(page):
    page.unroute_all()
    for button in ("left", "right", "middle"):
        page.mouse.up(button=button)
    page.mouse.move(0, 0)
    page.__dict__.pop("_drive_pointer_at", None)
    page.__dict__.pop("_drive_pointer_still", None)
    page.goto(PAGE)


def reloaded(init_script):
    from playwright.sync_api import Error as PlaywrightError

    page = page_for(init_script)
    try:
        reload(page)
    except PlaywrightError as exc:
        if not runner.says_crashed(exc):
            raise
        del pages[init_script]
        page.close()
        page = page_for(init_script)
        reload(page)
    return page


class OnThePage(unittest.TestCase):
    def setUp(self, quiet_ms=TEST_QUIET_MS, init_script=None):
        self.patch("QUIET_MS", quiet_ms)
        self.page = reloaded(init_script)

    def patch(self, name, value):
        self.addCleanup(setattr, pointer, name, getattr(pointer, name))
        setattr(pointer, name, value)

    def unsettled_cap(self):
        self.patch("SETTLE_CAP_MS", TEST_UNSETTLED_CAP_MS)

    def assert_held(self):
        self.unsettled_cap()
        self.assertFalse(pointer.settle(self.page))

    def style(self, selector, prop):
        return self.page.eval_on_selector(
            selector, f"el => getComputedStyle(el).{prop}"
        )

    def knob_x(self):
        return self.page.evaluate(
            "() => document.getElementById('knob').getBoundingClientRect().left"
            " - document.getElementById('track').getBoundingClientRect().left"
        )


class Reload(OnThePage):
    def test_a_reloaded_page_carries_nothing_from_the_case_before(self):
        self.page.route(PAGE, lambda route: route.abort())
        pointer.press(self.page, "#press")
        self.page.mouse.down(button="right")
        self.page.mouse.down(button="middle")
        self.page._drive_pointer_still = False
        self.page.evaluate("scrollTo(0, 2000)")
        reload(self.page)
        self.assertEqual(self.page.evaluate("scrollY"), 0)
        self.page.evaluate(
            "() => addEventListener('mousemove', (e) => { window.got ??= [e.clientX, e.clientY, e.buttons]; })"
        )
        self.page.mouse.move(10, 10, steps=2)
        self.assertEqual(self.page.evaluate("window.got"), [5, 5, 0])
        self.assertEqual(pointer.release(self.page), (0, 0, True))

    def test_a_page_whose_renderer_died_is_replaced(self):
        with self.page.expect_event("crash"):
            with self.assertRaisesRegex(Exception, "ERR_ABORTED|crashed"):
                self.page.goto("chrome://crash")
        self.assertIsNot(reloaded(None), self.page)


class Hover(OnThePage):
    def test_a_hover_only_tooltip_shows_faded_in_and_goes_on_leaving_301(self):
        self.assertEqual(self.style("#tip", "opacity"), "0")
        moved = pointer.hover(self.page, "#tip-trigger")
        self.assertTrue(moved.settled)
        self.assertEqual(
            (self.style("#tip", "opacity"), self.style("#tip", "visibility")),
            ("1", "visible"),
        )
        away = pointer.leave(self.page, "#tip-trigger")
        self.assertEqual(self.style("#tip", "opacity"), "0")
        size = self.page.viewport_size
        inset = pointer.AUTOSCROLL_BELT_PX
        self.assertEqual(
            (away.x, away.y), (size["width"] - 1 - inset, size["height"] - 1 - inset)
        )

    def test_a_held_press_slid_off_scrolls_nothing_844_paired_with_the_tooltip_leaving_case(
        self,
    ):
        self.page.locator("#bottom").scroll_into_view_if_needed()
        pointer.settle(self.page)
        y0 = self.page.evaluate("scrollY")
        pointer.press(self.page, "#bottom")
        away = pointer.leave(self.page, "#bottom")
        pointer.release(self.page)
        self.assertTrue(away.settled)
        self.assertEqual(self.page.evaluate("scrollY"), y0)

    def test_a_tooltip_shown_after_a_delay_is_waited_for(self):
        pointer.hover(self.page, "#late-trigger")
        self.assertTrue(self.page.is_visible("#late-tip"))

    def test_returns_where_the_pointer_rests(self):
        box = self.page.locator("#tip-trigger").bounding_box()
        moved = pointer.hover(self.page, "#tip-trigger", at=(0, 1))
        self.assertEqual(
            (round(moved.x), round(moved.y)),
            (round(box["x"]), round(box["y"] + box["height"] - 1)),
        )

    def test_a_target_off_the_screen_is_scrolled_to_first(self):
        self.page.evaluate("scrollTo(0, 2000)")
        pointer.settle(self.page)
        pointer.hover(self.page, "#tip-trigger")
        self.assertEqual(self.style("#tip", "opacity"), "1")


class Press(OnThePage):
    def test_a_press_only_style_shows_while_held_and_goes_on_release(self):
        before = self.style("#press", "backgroundColor")
        pointer.press(self.page, "#press")
        held = self.style("#press", "backgroundColor")
        pointer.release(self.page)
        self.assertEqual(
            (before, held, self.style("#press", "backgroundColor")),
            ("rgb(240, 240, 240)", "rgb(0, 0, 128)", "rgb(240, 240, 240)"),
        )

    def test_a_click_lands_on_release_not_on_press(self):
        def clicks():
            return self.page.get_attribute("#count", "data-clicks")

        pointer.press(self.page, "#count")
        self.assertEqual(clicks(), "0")
        pointer.release(self.page)
        self.assertEqual(clicks(), "1")
        pointer.click(self.page, "#count")
        self.assertEqual(clicks(), "2")

    def test_a_click_on_a_moving_target_waits_for_it_to_come_to_rest_458(self):
        self.page.evaluate("sendGlider()")
        pointer.click(self.page, "#glider")
        self.assertEqual(self.page.get_attribute("#glider", "data-clicked-at"), "400px")

    def test_a_click_that_leaves_the_page_is_read_on_the_next(self):
        self.assertTrue(pointer.click(self.page, "#next").settled)
        self.assertTrue(self.page.url.endswith("pointer.html?next"))


class Drag(OnThePage):
    def quick_drag(self, to, **kwargs):
        return pointer.drag(self.page, "#knob", to, duration_ms=TEST_DRAG_MS, **kwargs)

    def test_a_dragged_knob_is_read_once_it_has_snapped(self):
        self.assertEqual(self.knob_x(), 0)
        moved = self.quick_drag((130, 0))
        self.assertTrue(moved.settled)
        self.assertEqual(self.knob_x(), 100)

    def test_a_drag_moves_once_a_frame_for_its_duration(self):
        pointer.drag(self.page, "#knob", (130, 0))
        moves, gap = self.page.eval_on_selector(
            "#knob", "el => [Number(el.dataset.moves), Number(el.dataset.gap)]"
        )
        self.assertEqual(moves, round(pointer.DRAG_MS / pointer.FRAME_MS))
        # guess, #501
        self.assertGreaterEqual(gap, pointer.FRAME_MS - 1)

    def test_a_drag_held_is_read_where_the_pointer_is(self):
        self.quick_drag((130, 0), hold=True)
        self.assertEqual(self.knob_x(), 130)
        pointer.release(self.page)
        self.assertEqual(self.knob_x(), 100)

    def test_a_drag_told_not_to_wait_returns_while_the_knob_still_snaps_730(self):
        # guess, #730: far past any wait, so a drag that waited would read the knob at rest
        self.page.add_style_tag(content="#knob.snapping { transition-duration: 60s; }")
        moved = self.quick_drag((130, 0), wait=False)
        self.assertIsNone(moved.settled)
        # guess, #730: one pixel past the 100 px snap it rests at
        self.assertGreater(self.knob_x(), 101)

    def test_a_drag_to_an_element_ends_on_its_centre(self):
        moved = self.quick_drag("#covered", hold=True)
        box = self.page.locator("#covered").bounding_box()
        self.assertEqual(
            (round(moved.x), round(moved.y)),
            (
                round(box["x"] + (box["width"] - 1) / 2),
                round(box["y"] + (box["height"] - 1) / 2),
            ),
        )

    def test_refuses_a_drop_point_off_the_screen(self):
        with self.assertRaisesRegex(pointer.PointerError, "p#bottom is off the screen"):
            pointer.drag(self.page, "#knob", "#bottom")


class Wheel(OnThePage):
    def layer_y(self):
        return self.page.evaluate(
            "() => new DOMMatrix(getComputedStyle(layer).transform).m42"
        )

    def test_a_scroll_linked_layer_is_read_once_the_scroll_has_settled(self):
        self.assertEqual(self.layer_y(), 0)
        moved = pointer.wheel(self.page, "#scene", dy=300)
        self.assertTrue(moved.settled)
        self.assertEqual(self.page.evaluate("scrollY"), 300)
        self.assertEqual(self.layer_y(), 150)

    def test_an_animation_the_scroll_drives_does_not_hold_the_wait(self):
        self.assertTrue(pointer.wheel(self.page, "#scene", dy=300).settled)
        self.assertNotEqual(
            self.style("#progress", "transform"), "matrix(1, 0, 0, 0, 0, 0)"
        )

    def test_a_sideways_wheel_scrolls_the_strip(self):
        pointer.wheel(self.page, "#strip", dx=200)
        self.assertEqual(
            self.page.eval_on_selector("#strip", "el => el.scrollLeft"), 200
        )
        self.assertEqual(self.page.evaluate("scrollY"), 0)

    def test_a_scroll_eased_by_script_is_waited_for(self):
        self.assertTrue(pointer.wheel(self.page, "#glide", dx=200).settled)
        self.assertEqual(
            self.page.eval_on_selector("#glide", "el => el.scrollLeft"), 200
        )

    def test_a_wheel_with_no_target_scrolls_the_page_from_where_it_stands(self):
        self.page.evaluate("scrollTo(0, 100)")
        pointer.settle(self.page)
        pointer.wheel(self.page, dy=300)
        self.assertEqual(self.page.evaluate("scrollY"), 400)

    def test_refuses_a_wheel_that_does_not_turn(self):
        with self.assertRaisesRegex(ValueError, "needs a dx or a dy"):
            pointer.wheel(self.page, "#scene")


class Refusals(OnThePage):
    def test_refuses_a_covered_target_naming_the_cover(self):
        with self.assertRaisesRegex(
            pointer.PointerError, r"#covered is covered at .* by div#veil"
        ) as caught:
            pointer.press(self.page, "#covered")
        self.assertEqual(
            (caught.exception.target, caught.exception.cover), ("#covered", "div#veil")
        )

    def test_a_target_in_a_shadow_tree_is_not_covered_by_its_host(self):
        pointer.press(self.page, "#shadowed")
        self.assertEqual(
            self.page.evaluate(
                "() => getComputedStyle(host.shadowRoot.querySelector('button')).backgroundColor"
            ),
            "rgb(0, 0, 128)",
        )

    def test_refuses_a_target_the_page_lacks(self):
        with self.assertRaisesRegex(
            pointer.PointerError, "no element matches #nowhere"
        ):
            pointer.hover(self.page, "#nowhere")

    def test_refuses_a_target_with_no_box(self):
        with self.assertRaisesRegex(pointer.PointerError, "span#late-tip has no box"):
            pointer.hover(self.page, "#late-tip")

    def test_refuses_a_point_outside_the_box(self):
        with self.assertRaisesRegex(ValueError, "two fractions"):
            pointer.hover(self.page, "#tip-trigger", at=(1.5, 0.5))

    def test_takes_an_element_handle(self):
        pointer.hover(self.page, self.page.query_selector("#tip-trigger"))
        self.assertEqual(self.style("#tip", "opacity"), "1")


class Settle(OnThePage):
    def settled_cap(self):
        self.patch("SETTLE_CAP_MS", TEST_CAP_MS)

    def test_a_target_that_never_holds_still_is_pointed_at_once_the_cap_passes_unsettled(
        self,
    ):
        self.unsettled_cap()
        self.assertFalse(pointer.hover(self.page, "#crawler").settled)
        self.settled_cap()
        self.assertTrue(pointer.hover(self.page, "#count").settled)

    def test_a_target_under_an_animation_that_waits_for_ever_to_start_reads_settled(
        self,
    ):
        self.settled_cap()
        self.assertTrue(pointer.hover(self.page, "#pinned").settled)

    def test_a_page_still_moving_at_the_cap_reads_unsettled(self):
        self.unsettled_cap()
        self.page.evaluate(
            "() => setInterval(() => { document.body.dataset.tick = performance.now(); }, 50)"
        )
        self.assertFalse(pointer.hover(self.page, "#count").settled)

    def test_a_hover_told_not_to_wait_leaves_the_page_unsettled_and_says_so_732(
        self,
    ):
        settled, pointer.settle = pointer.settle, self.fail
        self.addCleanup(setattr, pointer, "settle", settled)
        moved = pointer.hover(self.page, "#tip-trigger", wait=False)
        self.assertIsNone(moved.settled)
        self.assertTrue(
            self.page.eval_on_selector("#tip-trigger", "el => el.matches(':hover')")
        )


class Watched(OnThePage):
    def setUp(self):
        # guess, #501
        super().setUp(quiet_ms=60000, init_script=pointer.WATCH_JS)
        self.patch("SETTLE_CAP_MS", TEST_CAP_MS)

    def test_a_page_with_nothing_queued_settles_before_the_window_closes_462(self):
        self.assertTrue(pointer.settle(self.page))

    def test_a_timer_due_inside_the_window_is_waited_for(self):
        self.page.evaluate(
            "() => setTimeout(() => { document.body.dataset.late = 'yes'; }, 400)"
        )
        self.assertTrue(pointer.settle(self.page))
        self.assertEqual(self.page.evaluate("() => document.body.dataset.late"), "yes")

    def test_a_timer_due_after_the_window_closes_holds_nothing(self):
        self.page.evaluate("() => setTimeout(() => {}, 3600000)")
        self.assertTrue(pointer.settle(self.page))

    def test_a_cleared_timer_holds_nothing(self):
        self.page.evaluate("() => clearTimeout(setTimeout(() => {}, 400))")
        self.assertTrue(pointer.settle(self.page))

    def test_an_interval_due_inside_the_window_holds_it(self):
        self.page.evaluate("() => setInterval(() => {}, 150)")
        self.assert_held()

    def test_an_animation_frame_loop_holds_it(self):
        self.page.evaluate(
            "() => { const loop = () => requestAnimationFrame(loop); loop(); }"
        )
        self.assert_held()

    def test_an_idle_callback_holds_it(self):
        self.page.evaluate(
            "() => { const again = () => requestIdleCallback(again); again(); }"
        )
        self.assert_held()

    def held(self):
        held = []
        self.page.route(
            "http://vault.test/",
            lambda route: route.fulfill(content_type="text/html", body="<p>held</p>"),
        )
        self.page.route("http://vault.test/held", lambda route: held.append(route))
        self.page.goto("http://vault.test/")
        self.addCleanup(lambda: [route.abort() for route in held])
        return held

    def test_a_fetch_in_flight_holds_it(self):
        held = self.held()
        self.page.evaluate("() => { fetch('/held').catch(() => {}); }")
        self.assert_held()
        self.assertEqual(len(held), 1)

    def test_a_request_in_flight_holds_it(self):
        held = self.held()
        self.page.evaluate(
            "() => { const r = new XMLHttpRequest(); r.open('GET', '/held'); r.send(); }"
        )
        self.assert_held()
        self.assertEqual(len(held), 1)

    def test_changes_the_watch_cannot_see_still_hold_it_while_they_last(self):
        self.page.evaluate(
            """() => {
              const { port1, port2 } = new MessageChannel(), end = performance.now() + 300;
              port1.onmessage = () => {
                document.body.dataset.tick = performance.now();
                if (performance.now() < end) port2.postMessage(0);
                else document.body.dataset.done = "yes";
              };
              port2.postMessage(0);
            }"""
        )
        self.assertTrue(pointer.settle(self.page))
        self.assertEqual(self.page.evaluate("() => document.body.dataset.done"), "yes")

    def test_a_timer_given_as_a_string_is_waited_for(self):
        self.page.evaluate(
            "() => setTimeout(\"document.body.dataset.late = 'yes'\", 400)"
        )
        self.assertTrue(pointer.settle(self.page))
        self.assertEqual(self.page.evaluate("() => document.body.dataset.late"), "yes")

    def test_a_timer_runs_with_the_window_as_this(self):
        self.page.evaluate(
            "() => setTimeout(function () { 'use strict'; document.body.dataset.self = String(this === window); }, 0)"
        )
        self.assertTrue(pointer.settle(self.page))
        self.assertEqual(self.page.evaluate("() => document.body.dataset.self"), "true")

    def test_a_scheduler_task_due_inside_the_window_is_waited_for(self):
        self.page.evaluate(
            "() => { scheduler.postTask(() => { document.body.dataset.late = 'yes'; }, { delay: 400 }); }"
        )
        self.assertTrue(pointer.settle(self.page))
        self.assertEqual(self.page.evaluate("() => document.body.dataset.late"), "yes")

    def test_a_fetch_whose_body_is_unread_holds_it(self):
        self.held()
        self.page.route(
            "http://vault.test/reply", lambda route: route.fulfill(body="ready")
        )
        self.page.evaluate("() => fetch('/reply').then((r) => { window.got = r; })")
        self.assert_held()

    def test_a_fetch_whose_body_is_read_holds_nothing(self):
        self.held()
        self.page.route(
            "http://vault.test/reply", lambda route: route.fulfill(body="ready")
        )
        self.page.evaluate(
            "() => { fetch('/reply').then((r) => r.text()).then((t) => { document.body.dataset.got = t; }); }"
        )
        self.assertTrue(pointer.settle(self.page))
        self.assertEqual(self.page.evaluate("() => document.body.dataset.got"), "ready")

    def test_an_image_still_loading_holds_it(self):
        self.held()
        self.page.evaluate(
            "() => { const i = new Image(); i.src = '/held'; document.body.append(i); }"
        )
        self.assert_held()

    def test_a_font_still_loading_holds_it(self):
        self.held()
        self.page.evaluate(
            "() => { const f = new FontFace('Held', 'url(/held)'); document.fonts.add(f); f.load().catch(() => {}); }"
        )
        self.assert_held()

    def test_a_request_whose_send_throws_holds_nothing(self):
        self.page.evaluate("() => { try { new XMLHttpRequest().send(); } catch {} }")
        self.assertTrue(pointer.settle(self.page))

    def test_a_tooltip_shown_after_a_delay_is_still_waited_for(self):
        # measured: fails with the watch's timer tracking off, #763
        self.page.eval_on_selector("#late-trigger", "el => { el.dataset.delay = 400; }")
        pointer.hover(self.page, "#late-trigger")
        self.assertTrue(self.page.is_visible("#late-tip"))

    def test_a_faded_tooltip_is_still_read_faded_in(self):
        pointer.hover(self.page, "#tip-trigger")
        self.assertEqual(self.style("#tip", "opacity"), "1")


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
