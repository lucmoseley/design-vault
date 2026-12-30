import collections
import contextlib
import os
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

layout = siblings.load(SCRIPTS, "check-layout.py")
loads = layout.loads
conditions = layout.conditions
MODES = layout.parse_table(pathlib.Path(layout.TABLE).read_text())
OPEN = contextlib.ExitStack()
BROWSER = None
FILL = "<p>Quiet rooms a short walk from the harbour.</p>" * 40


def setUpModule():
    global BROWSER
    BROWSER = OPEN.enter_context(layout.runner.chromium())


def tearDownModule():
    OPEN.close()


def layout_args(url, checks, parts=None):
    return types.SimpleNamespace(
        url=url,
        checks=checks,
        modes=MODES,
        text=(),
        parts=parts or {},
        brief={},
        cta=None,
        focal=(),
        heights=conditions.HEIGHTS,
        devices=(conditions.LOW, conditions.HIGH),
        timeout=layout.runner.LOAD_TIMEOUT_MS,
    )


class Case(unittest.TestCase):
    def judged(self, body, css="", *, widths=(390,), head="", root="", parts=None):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text(
                f'<!doctype html><html lang="en" {root}><meta charset="utf-8">'
                "<title>Page</title>"
                '<meta name="viewport" content="width=device-width, initial-scale=1'
                f'{head}"><style>body {{ margin: 0 }} {css}</style><body>{body}',
                encoding="utf8",
            )
            at = layout_args(
                page.as_uri(),
                {name: MODES[name] for name in ("phone-width", self.MODE)},
                parts,
            )
            rec = layout.Records(at)
            viewer = layout.Viewer(BROWSER, at, rec)
            self.addCleanup(lambda: [p.context.close() for p in viewer.pages.values()])
            for width in widths:
                rec.take(layout.at_width(viewer, at, width, rec)[4])
            layout.records_after(
                BROWSER, at, rec, viewer.page_as, tick=lambda **_: None
            )
        self.unmet = rec.unmet
        self.seen = self.MODE in rec.seen
        return [
            (width, f["subject"], f["detail"])
            for width, faults in [*rec.found.items(), *rec.in_views]
            for f in faults
        ]

    def passes(self, body, css="", **given):
        self.assertEqual(self.judged(body, css, **given), [])
        self.assertTrue(self.seen)

    def fails(self, subject, says, body, css="", **given):
        got = self.judged(body, css, **given)
        self.assertTrue(
            any(subject in s and says in detail for _, s, detail in got), got
        )
        return got


TALLY_CLIPS_JS = """() => {
  const own = Element.prototype.matches, times = new Map();
  Element.prototype.matches = function (selector) {
    if (selector.includes(':popover-open')) times.set(this, (times.get(this) ?? 0) + 1);
    return own.call(this, selector);
  };
  window.clipsMeasured = () => [times.size, Math.max(...times.values())];
}"""


class WorkDone(unittest.TestCase):  # #833
    BODY = (
        "<header><nav><a href='/'>Home</a><a href='/b'>Book</a></nav></header><main>"
        + "<section><h2>Rooms</h2><div><div><p>Quiet <b>rooms</b>.</p></div></div></section>"
        * 12
        + "<table border=1><tr><td><svg width='20' height='20'></svg> Open late</table>"
        + "</main><footer><p>Lisbon</p></footer>"
    )

    def viewer_on_page(self, *modes, body=BODY):
        folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        page = folder / "page.html"
        page.write_text(f'<!doctype html><html lang="en"><title>Page</title>{body}')
        at = layout_args(page.as_uri(), {name: MODES[name] for name in modes or MODES})
        rec = layout.Records(at)
        viewer = layout.Viewer(BROWSER, at, rec)
        self.addCleanup(lambda: [p.context.close() for p in viewer.pages.values()])
        return viewer, at, rec

    def test_one_read_measures_each_elements_clip_once(self):
        viewer, at, rec = self.viewer_on_page()
        page = viewer.page_at(1440)
        layout.load_drawn(page, at.url, 1440, at.heights)
        page.evaluate(TALLY_CLIPS_JS)
        args = layout.record_args(at, 1440, rec)
        page.evaluate(rec.read, {**args, "lines": rec.lines()})
        everything = page.evaluate("document.querySelectorAll('*').length")
        inside_head = page.evaluate("document.querySelectorAll('head, head *').length")
        elements, most = page.evaluate("clipsMeasured()")
        self.assertEqual(elements, everything - inside_head)
        self.assertEqual(most, 1)

    def test_the_page_at_one_larger_text_is_loaded_once_a_width(self):
        viewer, _, _ = self.viewer_on_page("phone-width", "text-resize")
        raised = viewer.record_sizes["text-resize"]
        page, loaded = viewer.page_as(conditions.device(390), raised), []
        page.on(
            "domcontentloaded", lambda _: loaded.append(page.viewport_size["width"])
        )
        for width in (390, 390, 400, 400):
            self.assertIs(viewer.page_raised(width, raised), page)
        self.assertEqual(loaded, [390, 400])

    BODY_PAIRED = (
        "<main><h1>Today</h1><div style='display:flex;gap:24px'>"
        "<span>Weight</span><span>80 kg</span></div></main>"
    )

    def test_the_larger_text_page_no_read_moved_is_not_loaded_again(self):
        viewer, at, rec = self.viewer_on_page(body=self.BODY_PAIRED)
        raised = viewer.record_sizes["text-resize"]
        page, loaded = viewer.page_as(conditions.device(390), raised), []
        page.on(
            "domcontentloaded", lambda _: loaded.append(page.viewport_size["width"])
        )
        _, _, _, _, part, _ = layout.at_width(viewer, at, 390, rec)
        self.assertIn("label-value", part.seen)
        self.assertEqual(loaded, [390])

    def test_a_width_s_other_pages_load_while_its_first_is_read_975(self):
        viewer, at, rec = self.viewer_on_page(body=self.BODY_PAIRED)
        own, started = layout.measure, []

        def measure(page, *args):
            started.append((page, set(viewer.loading)))
            return own(page, *args)

        with mock.patch.object(layout, "measure", measure):
            layout.at_width(viewer, at, 390, rec)
        raised = viewer.page_as(
            conditions.device(390), viewer.record_sizes["text-resize"]
        )
        mobile = viewer.page_as(conditions.MOBILE)
        first, waiting = started[0]
        self.assertIs(first, viewer.page_at(390))
        self.assertEqual(waiting, {raised, mobile, viewer.safe})
        self.assertEqual(viewer.loading, set())

    def test_every_page_of_a_width_is_loaded_afresh_975(self):
        viewer, at, rec = self.viewer_on_page(body=self.BODY_PAIRED)
        at.text = ("spacing",)
        loaded = collections.Counter()
        for page in (
            viewer.page_at(390),
            viewer.page_as(conditions.MOBILE),
            viewer.safe,
            viewer.page_as(conditions.device(390), viewer.record_sizes["text-resize"]),
        ):
            page.on("load", lambda page: loaded.update([page]))
        for width in (390, 400):
            layout.at_width(viewer, at, width, rec)
        self.assertEqual(sorted(loaded.values()), [2, 2, 2, 4])

    BODY_RESTARTED = (
        "<style>*{box-sizing:border-box}body{margin:0;height:100vh;display:flex;"
        "flex-direction:column;font:1rem/1.5 sans-serif}"
        "main{flex:1;overflow:auto;padding:16px;min-height:0}"
        "nav{height:56px;display:flex;gap:16px;background:#eee}"
        "@keyframes in{from{transform:translateY(150px)}to{transform:none}}"
        "main>section:first-child{animation:in 700ms both}"
        ".row{display:flex;gap:24px}</style><main><section><h1>Today</h1>"
        "<div class=row><span>Weight</span><span>80 kg</span></div>"
        "<p>Quiet rooms a short walk from the harbour, each set logged.</p></section>"
        "<section><h2>Earlier</h2><dl><dt>Sets</dt><dd>12</dd></dl>"
        "<p>Text goes here.</p></section></main>"
        "<nav aria-label=Main><a href=/>Home</a><a href=/log>Log</a></nav>"
    )

    def test_a_read_that_moves_the_larger_text_page_is_not_measured_after(self):
        viewer, at, rec = self.viewer_on_page(body=self.BODY_RESTARTED)
        _, _, _, _, part, _ = layout.at_width(viewer, at, 390, rec)
        self.assertEqual([f for f in part.found[390] if f["kind"] == "text-resize"], [])


class FluidWidth(Case):
    MODE = "fluid-width"
    WIDTHS = (390, 700, 1300, 1500)

    def test_a_container_that_grows_to_a_maximum_passes(self):
        for css in (
            "main { padding: 0 24px }",
            "main { max-width: 1200px; margin: auto }",
            "main { max-width: 1200px; margin: auto; padding: 0 24px; border: 1px solid }",
            "main { width: min(92%, 1200px); margin: auto }",
            "main { width: 90%; margin: auto }",
            "body { display: grid; grid-template-columns: 1fr min(60rem, 100%) 1fr }"
            " main { grid-column: 2 }",
        ):
            with self.subTest(css):
                self.passes(f"<main>{FILL}</main>", css, widths=self.WIDTHS)

    def test_a_fixed_width_that_leaves_room_or_runs_off_fails(self):
        got = self.fails(
            "main",
            "is 960 px wide in 390 px of room",
            f"<main>{FILL}</main>",
            "main { width: 960px }",
            widths=self.WIDTHS,
        )
        self.assertIn(
            (
                1500,
                "main",
                "stays 960 px wide from 1300 to 1500 px, with 1500 px to fill",
            ),
            got,
        )

    def test_a_width_stepped_at_breakpoints_fails_at_each_step(self):
        css = (
            "@media (min-width: 600px) { main { width: 560px } }"
            " @media (min-width: 1200px) { main { width: 1140px } }"
        )
        got = self.judged(f"<main>{FILL}</main>", css, widths=(390, 700, 900, 1300))
        self.assertEqual([w for w, _, _ in got], [700, 900])

    def test_the_container_is_found_round_main_in_it_or_with_none(self):
        for body in (
            f'<div id="in"><main>{FILL}</main></div>',
            f'<main><div id="in">{FILL}</div></main>',
            f'<header>Hostel</header><div id="in">{FILL}</div>',
        ):
            with self.subTest(body[:30]):
                got = self.judged(body, "#in { width: 500px }", widths=(700, 900))
                self.assertEqual(
                    [(w, s) for w, s, _ in got], [(700, "div#in"), (900, "div#in")]
                )

    def test_a_box_that_hugs_its_content_is_no_fixed_width(self):
        self.passes(
            "<main><form>Sign in <input></form></main>",
            "body { display: grid; justify-content: center }",
            widths=(700, 900),
        )


class TextResize(Case):
    MODE = "text-resize"

    def test_text_that_wraps_in_a_box_that_grows_passes(self):
        self.passes("<p>Rooms by the sea</p>", "p { width: 160px }")

    def test_text_cut_or_overlapped_at_the_larger_size_alone_fails(self):
        self.fails(
            "p",
            "text at 200%",
            "<p>Rooms by the sea</p>",
            "p { width: 160px; height: 24px; overflow: hidden }",
        )
        self.fails(
            "p",
            "text at 200%",
            "<p>Quiet rooms a short walk from the sea</p><p>Breakfast until noon</p>",
            "p { height: 24px; margin: 0 }",
        )

    def test_text_that_scrolls_clear_of_a_bar_pinned_low_passes_795(self):
        body = "".join(f"<p>Room {n}</p>" for n in range(60))
        bar = '<nav><a href="#a">Rooms</a></nav>'
        css = "nav { position: fixed; left: 0; background: #fff; EDGE: 0 } p { margin: 0 }"
        self.passes(body + bar, css.replace("EDGE", "bottom"))
        self.fails(
            "nav and p",
            "overlap",
            bar + body,
            css.replace("EDGE", "top") + " body { margin: 0; padding-top: 20px }",
        )

    def test_the_last_line_left_under_a_bar_at_the_scrolls_end_fails_795(self):
        steps = "".join(
            f'<p id="s{n}">Step {n}: put the key in the box by the door and pull it to.</p>'
            for n in range(4)
        )
        body = steps + '<nav><a href="#a">Rooms</a><a href="#b">Book a bed</a></nav>'
        css = (
            "* { box-sizing: border-box } body { font: 1rem/1.5 sans-serif }"
            " p { margin: 0 0 1.2rem; padding: 0 1rem }"
            " #s3 { margin: 0 } nav { position: fixed; left: 0; right: 0; bottom: 0;"
            " display: flex; justify-content: space-around; padding: 0.75rem }"
            " body { padding-bottom: PAD }"
        )
        self.fails("p#s3", "overlap", body, css.replace("PAD", "56px"))
        self.passes(body, css.replace("PAD", "7rem"))

    def test_a_side_rails_foot_link_over_the_text_fails_795(self):
        body = "".join(f"<p>Quiet rooms by the harbour {n}</p>" for n in range(60))
        rail = '<nav><a href="#a">Reservations</a></nav>'
        self.fails(
            "nav",
            "overlap",
            body + rail,
            "p { margin: 0 0 0 110px } nav { position: fixed; left: 0; top: 0;"
            " bottom: 0; width: 100px } nav a { position: absolute; bottom: 0 }",
        )

    def test_a_bar_pinned_low_over_photos_that_scroll_clear_passes_795(self):
        photo = '<img alt="Room" width="390" height="320" style="display: block" src="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\'/%3E">'
        self.passes(
            photo * 6 + '<nav><a href="#a">Rooms</a></nav>',
            "body { padding-bottom: 5rem } nav { position: fixed; left: 0; right: 0;"
            " bottom: 0; line-height: 1.5; background: #fff }",
        )

    def test_a_fault_the_page_has_at_its_own_size_is_not_this_records(self):
        self.passes(
            "<p>Rooms by the sea, open all year</p>",
            "p { font-size: 16px; width: 90px; white-space: nowrap; overflow: hidden }",
        )


def icon(css, name=""):
    return (
        f'<svg {name} viewBox="0 0 24 24" style="{css}" fill="none" stroke="currentColor">'
        '<path d="M5 12h14"/></svg>'
    )


class IconGrow(Case):
    MODE = "icon-grow"

    def test_an_icon_sized_in_em_or_rem_grows_with_its_label_947(self):
        for size in ("width: 1.25em; height: 1.25em", "width: 1.5rem; height: 1.5rem"):
            with self.subTest(size):
                self.passes(f"<p>{icon(size)} Lockers</p>")
                self.passes(f'<button aria-label="Menu">{icon(size)}</button>')

    def test_an_icon_that_grows_less_than_its_label_fails_947(self):
        self.fails(
            "svg#i",
            "grows to 100% (20 to 20 px) where its label grows to 200%",
            f"<p>{icon('width: 20px; height: 20px', 'id=i')} Lockers</p>",
        )
        self.fails(
            "svg#i",
            "grows to 150%",
            f"<p>{icon('width: calc(10px + .625rem); height: calc(10px + .625rem)', 'id=i')} Lockers</p>",
        )

    def test_an_icon_alone_on_a_control_is_set_against_the_pages_text_947(self):
        self.fails(
            "svg#i",
            "where the page's text grows to 200%",
            f'<button aria-label="Menu">{icon("width: 20px; height: 20px", "id=i")}</button>',
        )

    def test_an_icon_whose_label_stays_put_need_not_grow_947(self):
        self.passes(
            f"<p>{icon('width: 20px; height: 20px')} Lockers</p>",
            "p { font-size: 16px }",
        )

    def test_an_element_added_at_the_larger_text_moves_no_icon_947(self):
        self.passes(
            f"<main><p>{icon('width: 1.25em; height: 1.25em')} Lockers</p><p>{icon('width: 1.5em; height: 1.5em')} Beds</p></main>"
            "<script>if (parseFloat(getComputedStyle(document.documentElement).fontSize) > 16)"
            " document.querySelector('main').prepend(document.createElement('hr'))</script>"
        )

    def test_a_logo_and_an_icon_beside_no_text_are_not_judged_947(self):
        lone = icon("width: 20px; height: 20px")
        for body, parts in (
            (f"<div>{lone}</div>", None),
            (f'<a class="mark" href="/">{lone} Hostel</a>', {"logo": ".mark"}),
        ):
            with self.subTest(body[:20]):
                self.assertEqual(self.judged(body, parts=parts), [])
                self.assertFalse(self.seen)


class ShortViewport(Case):
    MODE = "short-viewport"
    TOP = "#bar { position: sticky; top: 0; background: #fff }"

    @staticmethod
    def page(inside="", after=""):
        bar = f'<header id="bar"><a href="#a">Hostel</a>{inside}</header>'
        return bar + after + FILL

    def test_a_bar_that_stays_fails_in_both_views(self):
        for css in (self.TOP, "#bar { position: fixed; bottom: 0; width: 100% }"):
            with self.subTest(css):
                got = self.judged(self.page(), css)
                self.assertEqual({w for w, _, _ in got}, {320, 844})

    def test_a_bar_static_at_every_height_under_480_px_passes(self):
        static = "@media (height < %dpx) { #bar { position: static } }"
        self.passes(self.page(), self.TOP + static % 480)
        got = self.judged(self.page(), self.TOP + static % 479)
        self.assertEqual([w for w, _, _ in got], [844])

    def test_a_bar_the_visitor_can_hide_passes(self):
        for inside, after in (
            ('<button aria-label="Close">×</button>', ""),
            ("<button>Hide</button>", ""),
            ('<a href="#shut">Close</a>', ""),
            ("", '<button aria-controls="bar">Menu</button>'),
        ):
            with self.subTest(inside + after):
                self.passes(self.page(inside, after), self.TOP)
        for inside in ("<button>Book</button>", '<a href="https://x.com">X</a>'):
            self.fails("#bar", "stays pinned", self.page(inside), self.TOP)

    def test_a_bar_that_leaves_as_the_page_scrolls_passes(self):
        script = (
            "<script>addEventListener('scroll', () => {"
            " document.getElementById('bar').style.top = '-90px' })</script>"
        )
        css = self.TOP + "#bar { position: fixed; width: 100% }"
        self.fails("#bar", "stays pinned", self.page(), css)
        for slow in ("", "#bar { transition: top 0.3s }"):
            self.assertEqual(self.judged(self.page() + script, css + slow), [])

    def test_a_bar_that_scroll_itself_hides_only_at_the_end_fails_795(self):
        css = self.TOP + (
            "#bar { position: fixed; width: 100%; animation: away linear both;"
            " animation-timeline: scroll() }"
            " @keyframes away { 0%, 90% { opacity: 1 } 100% { opacity: 0 } }"
        )
        self.fails("#bar", "stays pinned", self.page(), css)

    def test_small_pinned_boxes_and_table_heads_are_no_bars(self):
        body = (
            '<button style="position: fixed; bottom: 0; right: 0">Chat</button>'
            '<table style="width: 100%"><thead style="position: sticky; top: 0">'
            f"<tr><th>Room</th></tr></thead><tr><td>{FILL}</td></tr></table>"
        )
        self.assertEqual(self.judged(body), [])
        self.assertFalse(self.seen)

    def test_a_control_wholly_under_a_bar_when_focused_fails(self):
        body = '<div id="bar"><button>Close</button></div>' + "".join(
            f'<a href="#{n}">Room {n}</a>' for n in range(40)
        )
        css = (
            "a { display: block; line-height: 24px } #bar { position: fixed;"
            " bottom: 0; width: 100%; height: 60px; background: #fff }"
        )
        self.fails("a", "is wholly under div#bar when focused", body, css)
        self.passes(
            body,
            css + "body, html { padding-bottom: 60px; scroll-padding-bottom: 60px }",
        )


class SafeArea(Case):
    MODE = "safe-area"
    COVER = ", viewport-fit=cover"
    PADDED = "".join(
        f"body {{ padding-{edge}: env(safe-area-inset-{edge}) }}"
        for edge in loads.EDGES
    )

    def test_each_edge_left_unpadded_fails_alone(self):
        body = f'<a href="#x" style="float: right">Book</a>{FILL}'
        self.passes(body, self.PADDED, head=self.COVER)
        for edge in loads.EDGES:
            with self.subTest(edge):
                css = f"{self.PADDED} body {{ padding-{edge}: 0 }}"
                got = self.fails("", f"{edge} edge takes", body, css, head=self.COVER)
                for _, _, detail in got:
                    self.assertEqual(detail.count("edge takes"), 1, detail)

    def test_a_page_that_leaves_the_notch_alone_is_no_match(self):
        self.assertEqual(self.judged(FILL), [])
        self.assertFalse(self.seen)

    def test_a_bar_stuck_under_the_notch_fails(self):
        body = f'<header id="bar"><b>Hostel</b></header>{FILL}'
        css = self.PADDED + "#bar { position: sticky; top: 0; background: #fff }"
        self.fails("b", "top edge", body, css, head=self.COVER)
        css += "#bar { padding-top: env(safe-area-inset-top) }"
        self.passes(body, css, head=self.COVER)

    def test_a_full_width_row_padded_clear_of_the_notch_passes_795(self):
        row = '<a href="#x"><img alt="Room" width="40" height="40"> Rooms</a>'
        css = self.PADDED + (
            "body { padding-left: 0; padding-right: 0 } a { display: block;"
            " padding: 0 max(1rem, env(safe-area-inset-right)) 0 PAD }"
            " p { padding: 0 60px }"
        )
        self.passes(
            row + FILL,
            css.replace("PAD", "max(1rem, env(safe-area-inset-left))"),
            head=self.COVER,
        )
        self.fails(
            "a", "left edge", row + FILL, css.replace("PAD", "1rem"), head=self.COVER
        )

    def test_a_filled_button_inside_the_bottom_inset_fails_795(self):
        css = self.PADDED + (
            "body { padding-bottom: 16px } a { display: block; padding: 20px;"
            " background: #024; color: #fff }"
        )
        self.fails(
            "a", "bottom edge", FILL + '<a href="#x">Book</a>', css, head=self.COVER
        )

    def test_a_strip_that_scrolls_sideways_may_run_to_the_edge(self):
        strip = (
            '<div style="overflow-x: auto; margin: 0 -59px">'
            f'<p style="width: 2000px">Rooms</p></div>{FILL}'
        )
        self.passes(strip, self.PADDED, head=self.COVER)


class RtlLayout(Case):
    MODE = "rtl-layout"
    ROW = "<div id=row><div>Book</div><div>Pay</div><div>Stay</div></div>"

    def test_a_row_that_follows_the_direction_passes(self):
        for css in (
            "#row { display: flex }",
            "#row { display: grid; grid-template-columns: 1fr 1fr 1fr }",
            "#row div { display: inline-block }",
            "#row div { float: inline-start }",
        ):
            with self.subTest(css):
                self.passes(self.ROW, css)

    def test_a_row_held_left_to_right_fails(self):
        for css in (
            "#row { display: flex; direction: ltr }",
            "#row div { float: left }",
            "#row { display: flex } [dir=rtl] #row { flex-direction: row-reverse }",
        ):
            with self.subTest(css):
                got = self.judged(self.ROW, css)
                self.assertEqual(
                    {(w, s) for w, s, _ in got}, {(390, "div#row"), (1920, "div#row")}
                )

    def test_links_in_a_sentence_are_no_row_979(self):
        links = "<a href=#>112</a>, or <a href=#>119</a> if it does not answer."
        words = "<a href=#>112</a> <em>or</em> <a href=#>119</a> at any hour."
        css = "a { display: inline-block; padding: 12px }"
        for body in (
            f"<p>Bali: {links}</p>",
            f"<p>Bali: {words}</p>",
            f"<p>Bali: <a href=#>118</a>, {links}</p>",
            f"<div>Bali: {links}<ul><li>Ask for English.</li></ul></div>",
        ):
            with self.subTest(body):
                self.assertEqual(self.judged(body, css), [])

    def test_links_in_a_row_held_left_to_right_still_fail_979(self):
        links = "<div id=row><a href=#>Book</a> or <a href=#>Pay</a></div>"
        bare = links.replace(" or ", " | ")
        inline = "a:not(.plain) { display: inline-block; padding: 12px }"
        held = f"#row {{ direction: ltr }} {inline}"
        badge = "#row span { position: absolute; top: 0 }"
        for body, css in (
            (links.replace(" or ", " <a href=# class=plain>Rooms</a> "), held),
            (links.replace(" or ", " <label>Leave</label> "), held),
            (links.replace(" or ", " <span>New</span> "), f"{held} {badge}"),
            (links, "#row { display: flex; direction: ltr }"),
            (links, "a { float: left; padding: 12px }"),
            (bare, held),
        ):
            with self.subTest(css):
                self.fails("div#row", "left-to-right order", body, css)

    def test_content_that_reads_one_way_everywhere_is_left_alone(self):
        flex = "#row { display: flex }"
        for body, css in (
            (self.ROW.replace("id=row", 'id=row dir="ltr"'), flex),
            (self.ROW.replace("id=row", 'id=row dir="rtl"'), flex),
            (
                '<div style="direction: ltr">' + '<input maxlength="1">' * 4 + "</div>",
                "input { display: inline-block }",
            ),
        ):
            with self.subTest(body):
                self.assertEqual(self.judged(body, css), [])

    def test_the_logo_navigation_and_side_pane_swap_sides(self):
        body = (
            '<header><b id="logo">Hostel</b><nav><a href="#a">Rooms</a></nav></header>'
            '<aside id="side"><p>Filters</p></aside>'
            f'<button aria-controls="side">Filters</button><main>{FILL}</main>'
        )
        held = (
            "header { height: 60px; position: relative }"
            " #logo, nav, aside, button { position: absolute; left: 0 }"
            " nav { left: auto; right: 0 } button { top: 70px }"
            " aside { top: 60px; width: 200px; height: 800px }"
            " main { margin: 0 220px }"
        )
        parts = {"logo": "#logo"}
        got = self.judged(body, held, parts=parts)
        wide = " ".join(detail for w, _, detail in got if w == 1920)
        for what in ("logo", "navigation", "side pane", "pane toggle"):
            self.assertIn(f"the {what} stays at the", wide)
        free = held.replace("left:", "inset-inline-start:").replace(
            "right:", "inset-inline-end:"
        )
        self.passes(body, free, parts=parts)

    def test_a_progress_bar_fills_from_the_right(self):
        bar = '<div role="progressbar" aria-valuenow="40"><i></i></div>'
        css = (
            "[role] { height: 8px; position: relative } i { position: absolute;"
            " height: 8px; width: 40%; background: red; SIDE: 0 }"
        )
        self.passes(bar, css.replace("SIDE", "inset-inline-start"))
        self.fails("div", "still fills from the left", bar, css.replace("SIDE", "left"))

    def test_a_page_written_right_to_left_is_set_against_its_ltr_render_795(self):
        self.passes(self.ROW, "#row { display: flex }", root='dir="rtl"')
        self.fails(
            "div#row",
            "keep their left-to-right order",
            self.ROW,
            "#row { display: flex; direction: ltr }",
            root='dir="rtl"',
        )

    def test_a_page_that_sets_its_own_direction_is_not_judged_795(self):
        for body, says in (
            (
                f'<div id="in">{self.ROW}</div><script>document.body.dir = "rtl"</script>',
                "stays right to left",
            ),
            (
                self.ROW + '<script>document.documentElement.dir = "ltr"</script>',
                "stays left to right",
            ),
        ):
            with self.subTest(says):
                self.assertEqual(self.judged(body, "#row { display: flex }"), [])
                self.assertIn(says, self.unmet["rtl-layout"])

    def test_a_page_its_css_holds_right_to_left_is_not_judged(self):
        css = "html { direction: rtl }"
        self.assertEqual(self.judged(self.ROW, css), [])
        self.assertIn("stays right to left", self.unmet["rtl-layout"])


if __name__ == "__main__":
    child.main()
