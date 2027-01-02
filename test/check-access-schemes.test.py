import concurrent.futures
import json
import os
import re
import sys
import tempfile
import types
import unittest
import unittest.mock

import numpy as np
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(__file__)
SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-access.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "access")
sys.path.insert(0, HERE)
import child  # noqa: E402
import refused_styles  # noqa: E402

SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

schemes = siblings.load(SCRIPTS, "access-schemes.py")
contrasts, answering = schemes.contrasts, schemes.answering
with open(contrasts.TABLE, encoding="utf8") as fh:
    TABLE = contrasts.parse_table(fh.read())

PALETTE, MORE, FORCED = schemes.QUESTION_IDS
RUN_S = 300  # guess, #938
SCRATCH = tempfile.TemporaryDirectory()
DONE = {}
NONE = dict.fromkeys(("carousel", "chart", "swatch", "colour-picker", "brand-fill"))
CHART = {**NONE, "chart": "#chart"}


def built(name, body, css=""):
    path = os.path.join(SCRATCH.name, f"schemes-{name}.html")
    with open(path, "w", encoding="utf8") as fh:
        fh.write(
            '<!doctype html><html lang="en"><meta charset="utf-8"><title>Panels</title><style>'
            ":root { color-scheme: light dark; --page: #fff; --ink: #111 }"
            "@media (prefers-color-scheme: dark) { :root { --page: #121212; --ink: #eee } }"
            "body { margin: 24px; background: var(--page); color: var(--ink); font: 16px/1.5 sans-serif }"
            f"summary {{ min-height: 48px }} {css}</style><main>{body}</main></html>"
        )
    return path


def details_with_dark_values():
    with open(os.path.join(FIXTURES, "schemes-details.html"), encoding="utf8") as fh:
        page = fh.read()
    page = page.replace(
        "#opt, .held { forced-color-adjust: none; }",
        "@media (prefers-color-scheme: dark) { a { color: #a8c7fa } .card { background: #1c2f52 } }",
    ).replace('fill="#000"', 'fill="currentColor"')
    path = os.path.join(SCRATCH.name, "schemes-held.html")
    with open(path, "w", encoding="utf8") as fh:
        fh.write(page)
    return path


def panel(summary, inside, attributes=""):
    return f"<details {attributes}><summary>{summary}</summary>{inside}</details>"


def run(key, page, declared=None):
    path = os.path.join(FIXTURES, f"schemes-{page}.html")
    if os.path.isabs(page):
        path = page
    if key == "refused":
        path = refused_styles.refusing(path, SCRATCH.name)
    out = os.path.join(SCRATCH.name, key)
    args = []
    if declared:
        parts = os.path.join(SCRATCH.name, f"{key}.json")
        with open(parts, "w", encoding="utf8") as fh:
            json.dump({"declared": declared}, fh)
        args = ["--parts", parts]
    r = child.run(
        [sys.executable, SCRIPT, path, "--out", out, "--schemes", *args],
        timeout=RUN_S,
    )
    with open(os.path.join(out, "schemes.json"), encoding="utf8") as fh:
        return r.returncode, r.stdout + r.stderr, json.load(fh)["answers"]


def setUpModule():
    runs = {
        "fault": lambda: run("fault", "fault", CHART),
        "refused": lambda: run("refused", "fault", CHART),
        "clean": lambda: run(
            "clean",
            "clean",
            {
                **CHART,
                "swatch": "#swatch",
                "brand-fill": "#brand",
                "unneeded-mark": ".grid",
            },
        ),
        "edge": lambda: run("edge", "edge"),
        "root": lambda: run("root", "root", CHART),
        "scrolled": lambda: run("scrolled", "scrolled", CHART),
        "edge-declared": lambda: run("edge-declared", "edge", NONE),
        "details": lambda: run("details", "details", NONE),
        "held": lambda: run("held", details_with_dark_values(), NONE),
        "panel-rung": lambda: run(
            "panel-rung",
            built(
                "panel-rung",
                panel("Hours", '<p id="dim">Reception shuts at ten</p>'),
                "#dim { color: #666 }"
                "@media (prefers-color-scheme: dark) { #dim { color: #ddd } }",
            ),
            NONE,
        ),
        "moved": lambda: run(
            "moved",
            built(
                "moved",
                "<script>if (matchMedia('(prefers-color-scheme: dark)').matches) "
                "document.querySelector('main').prepend(document.createElement('hr'));</script>"
                + "".join(
                    f'<section class="{kind}"><div><div>'
                    + panel(
                        "More", '<div><div><div class="card">Tint</div></div></div>'
                    )
                    + "</div></div></section>"
                    for kind in ("lost", "kept")
                ),
                ".card { background: #e8f0fe }"
                "@media (prefers-color-scheme: dark) { .kept .card { background: #1c2f52 } }",
            ),
            NONE,
        ),
        "panel-rise": lambda: run(
            "panel-rise",
            built(
                "panel-rise",
                '<p id="out">Secondary</p>'
                + panel(
                    "Hours",
                    '<p id="dim">Reception shuts at ten</p>'
                    + panel("Holidays", '<p id="dim-deep">Shut in May</p>'),
                )
                + panel("Dorms", "<p>Six beds</p>", 'name="rooms"')
                + panel("Privates", '<p id="dim-second">Two beds</p>', 'name="rooms"'),
                "#out, [id^=dim] { color: #666 }"
                "@media (prefers-color-scheme: dark) { #out, [id^=dim] { color: #ddd } }"
                "@media (prefers-contrast: more) { #out { color: #222 } }",
            ),
            NONE,
        ),
        "panel-turned": lambda: run(
            "panel-turned",
            built(
                "panel-turned",
                '<p><a id="outside" href="#a">Read</a></p>'
                + panel(
                    "Map",
                    "",
                    """ontoggle="if (this.open && !this.drawn) { this.drawn = 1; """
                    """this.insertAdjacentHTML('beforeend', '<div id=turned>Streets</div>'); }" """,
                ),
                "a { color: #0645ad } #turned { height: 3000px }"
                "@media (prefers-color-scheme: dark) { #turned { filter: invert(1) } }",
            ),
            NONE,
        ),
        "panel-held": lambda: run(
            "panel-held",
            built(
                "panel-held",
                "<script>addEventListener('resize', () => document.querySelectorAll('details[open]')"
                ".forEach((d) => { d.open = false; }));</script>"
                + panel("One", "<p>Six beds</p>")
                + panel("Two", '<p><a id="second" href="#a">Read</a></p>')
                + '<div style="height: 3000px"></div>',
                "a { color: #0645ad }",
            ),
            NONE,
        ),
        "panel-replaced": lambda: run(
            "panel-replaced",
            built(
                "panel-replaced",
                panel(
                    "Swapped",
                    "<p>Six beds</p>",
                    'ontoggle="if (this.open) { const copy = this.cloneNode(true); '
                    'copy.open = false; this.replaceWith(copy); }"',
                ),
            ),
            NONE,
        ),
        "panel-ids": lambda: run(
            "panel-ids",
            built(
                "panel-ids",
                panel("Hours", '<p><a href="#a">Read</a></p>')
                + "<script>document.querySelector('summary').id = 's' + Math.random().toString(36).slice(2);</script>",
                "a { color: #0645ad }"
                "@media (prefers-color-scheme: dark) { a { color: #a8c7fa } }",
            ),
            NONE,
        ),
        "panel-dark-only": lambda: run(
            "panel-dark-only",
            built(
                "panel-dark-only",
                '<p id="dim">Secondary</p>'
                + panel("Night", "<p>Six beds</p>", 'class="night"'),
                "#dim { color: #666 } .night { display: none }"
                "@media (prefers-color-scheme: dark) { .night { display: block } #dim { color: #888 } }"
                "@media (prefers-contrast: more) { .night { display: none !important } main { color: #000 } }",
            ),
            NONE,
        ),
        "panel-lost": lambda: run(
            "panel-lost",
            built(
                "panel-lost",
                panel("Shuts", "<p>Gone again</p>", 'ontoggle="this.open = false"')
                + panel("Lit", "<p>Light only</p>", 'class="lit"'),
                "@media (prefers-color-scheme: dark) { .lit { display: none } }",
            ),
            NONE,
        ),
    }
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        DONE.update(zip(runs, pool.map(lambda go: go(), runs.values()), strict=True))


def tearDownModule():
    SCRATCH.cleanup()


def faults(key, qid):
    return {
        f["subject"].rsplit("#", 1)[-1]: f["detail"]
        for f in DONE[key][2][qid]["faults"]
    }


class Faults(unittest.TestCase):
    def test_every_plant_is_named_under_its_record_and_nothing_else(self):
        code, said, _ = DONE["fault"]
        self.assertEqual(code, 1, said)
        for qid, plants in {
            PALETTE: {
                "rung-link",
                "rung-status",
                "hue-status",
                "pale-card",
                "white-field",
                "hue-card",
                "dot-plant",
                "gone-plant",
            },
            MORE: {"rung-status", "hue-status", "more-kept"},
            FORCED: {
                "mask-plant",
                "art-plant",
                "gradient-plant",
                "bar-plant",
                "pseudo-plant::before",
                "dot-plant",
                "fill-plant",
                "opt-plant",
                "tab-plant",
                "bar-a",
                "bar-b",
                "gone-plant",
            },
        }.items():
            with self.subTest(qid):
                self.assertEqual(set(faults("fault", qid)), plants)

    def test_a_palette_fault_says_what_the_colour_lost(self):
        found = faults("fault", PALETTE)
        self.assertIn("2.20:1 in the dark theme (#0645ad)", found["rung-link"])
        self.assertIn("off the 7:1 rung", found["rung-link"])
        self.assertIn("changes hue in the dark theme", found["hue-status"])
        self.assertIn("still filled at a light tone", found["pale-card"])
        self.assertIn("changes its fill's hue", found["hue-card"])

    def test_more_contrast_is_asked_of_each_theme(self):
        said = " ".join(
            f["detail"]
            for f in DONE["fault"][2][MORE]["faults"]
            if f["subject"].endswith("#more-kept")
        )
        for theme in ("light", "dark"):
            self.assertIn(f"in the {theme} theme", said)

    def test_a_black_svg_vanishes_on_a_dark_contrast_theme_alone(self):
        found = faults("fault", FORCED)
        self.assertIn("with a dark contrast theme", found["fill-plant"])
        self.assertNotIn("with a light contrast theme", found["fill-plant"])
        for plant in ("mask-plant", "gradient-plant"):
            for theme in ("light", "dark"):
                self.assertIn(f"with a {theme} contrast theme", found[plant])

    def test_a_mark_scrolled_out_of_view_is_scrolled_to_and_read(self):  # #1085
        found = faults("scrolled", FORCED)
        icons = (
            "side-icon",
            "down-icon",
            "covered-icon",
            "side-long::after",
            "down-long::after",
            "away::after",
            "swipe::after",
        )
        plants = (*icons, "side-tab", "side-tick")
        self.assertEqual(set(found), {*plants, "side-labelled"})
        for plant in icons:
            self.assertIn("with a dark contrast theme", found[plant])
        for plant in ("side-tab", "side-tick", "side-labelled"):
            self.assertIn("is a state drawn at", found[plant])

    def test_a_pseudo_icon_its_own_scrolling_box_hides_is_said_to_be_unread(self):
        unread = [u["reason"] for u in DONE["scrolled"][2][FORCED]["unmeasured"]]
        self.assertEqual(len(unread), 1, unread)
        self.assertIn("button#own-scroller::after could not be read", unread[0])

    def test_a_state_and_an_opt_out_are_named_as_such(self):
        found = faults("fault", FORCED)
        self.assertIn("is a state drawn at", found["tab-plant"])
        self.assertIn("is no declared chart, swatch", found["opt-plant"])
        self.assertIn("1.11:1 against its ground", found["opt-plant"])

    def test_a_page_that_refuses_added_styles_gets_the_same_answers(self):
        self.assertEqual(DONE["refused"][2], DONE["fault"][2])


class Panels(unittest.TestCase):
    def test_what_a_closed_details_holds_is_judged_as_open(self):
        code, said, _ = DONE["details"]
        self.assertEqual(code, 1, said)
        for qid, plants in {
            PALETTE: {
                "outside",
                "drop",
                "deep",
                "second",
                "pale",
                "pale-deep",
                "pale-second",
            },
            FORCED: {"art", "opt", "art-deep", "opt-deep", "art-second", "opt-second"},
        }.items():
            with self.subTest(qid):
                self.assertEqual(set(faults("details", qid)), plants)
        self.assertIn(
            "2.20:1 in the dark theme (#0645ad)", faults("details", PALETTE)["drop"]
        )

    def test_a_panel_is_read_alone_under_its_own_name(self):
        def alike(k):
            return panel("More", f'<p id="in{k}">Six beds</p>')

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.add_init_script(schemes.reveal.WATCH_JS)
            page.goto("about:blank")
            page.set_content(
                "".join(
                    f"<section><div><div>{alike(k)}</div></div></section>"
                    for k in range(2)
                )
            )
            at = types.SimpleNamespace(parts={}, absent=set(), logotype=[])
            reader = schemes.Schemes(browser, at, 390, read=None, scripts=())
            found, _ = reader.read_page_and_panels(
                page,
                lambda page, _: page.evaluate(
                    "() => (window.__scope || []).map((d) => d.querySelector('p').id)"
                ),
            )
            browser.close()
        self.assertEqual(sorted(found.values()), [[], ["in0"], ["in1"]])

    def test_every_reader_of_a_panel_stops_at_what_it_holds(self):
        def plants(k):
            return (
                f'<div id="card{k}" style="background: #eee">Tint</div>'
                f'<div id="opt{k}" style="forced-color-adjust: none">Held</div>'
                f'<svg id="art{k}" width="20" height="20"><rect width="20" height="20"/></svg>'
                f'<div id="turned{k}" style="filter: invert(1); height: 2000px">Map</div>'
            )

        at = types.SimpleNamespace(parts={}, absent={"chart": None}, logotype=[])
        with (
            sync_playwright() as p,
            unittest.mock.patch.object(schemes, "INVERT_SHARE", 0.1),
        ):
            browser = p.chromium.launch()
            page = browser.new_page()
            page.set_content(
                plants("-out")
                + f"<details open><summary>More</summary>{plants('-in')}</details>"
            )
            page.evaluate(
                "() => { window.__scope = [document.querySelector('details')]; }"
            )
            reader = schemes.Schemes(browser, at, 390, read=None, scripts=())
            found = {
                "containers": [c["subject"] for c in reader.containers(page, None)],
                "marks": [m["subject"] for m in reader.marks(page)[0]],
                "inverted": reader.inverted(page),
                "opted out": [
                    o["subject"]
                    for o in page.evaluate(
                        schemes.prelude.labelled_js(schemes.OPTED_OUT_JS),
                        {"allowed": []},
                    )
                ],
            }
            browser.close()
        for name, subjects in found.items():
            with self.subTest(name):
                self.assertTrue(subjects)
                self.assertEqual([s for s in subjects if "-out" in s], [])

    def test_a_part_moved_in_dark_is_found_again_inside_its_own_panel(self):
        _, said, answers = DONE["moved"]
        self.assertEqual(len(answers[PALETTE]["faults"]), 1, said)
        self.assertEqual(answers[PALETTE]["unmeasured"], [], said)

    def test_a_panel_part_must_rise_where_the_page_answers_more_contrast(self):
        self.assertEqual(
            set(faults("panel-rise", MORE)),
            {"dim", "dim-deep", "dim-second"},
            DONE["panel-rise"][1],
        )

    def test_a_panel_that_turns_over_in_dark_fails(self):
        self.assertEqual(
            set(faults("panel-turned", PALETTE)),
            {"turned", "outside"},
            DONE["panel-turned"][1],
        )

    def test_a_panel_the_page_shuts_on_resize_is_still_read(self):
        self.assertIn("second", faults("panel-held", PALETTE), DONE["panel-held"][1])

    def test_a_panel_the_page_replaces_is_unmeasured_under_every_question(self):
        _, said, answers = DONE["panel-replaced"]
        for qid in schemes.QUESTION_IDS:
            with self.subTest(qid):
                self.assertIn("replace", json.dumps(answers[qid]["unmeasured"]), said)

    def test_an_id_drawn_anew_each_load_does_not_part_a_panel_from_itself(self):
        _, said, answers = DONE["panel-ids"]
        self.assertNotIn("was read in", json.dumps(answers), said)

    def test_a_panel_shown_in_dark_alone_is_named_with_the_state_compared(self):
        _, said, answers = DONE["panel-dark-only"]
        why = json.dumps(answers[MORE]["unmeasured"])
        self.assertIn(
            "was read in the dark theme and not in the dark theme under", why, said
        )

    def test_a_panel_run_exits_by_what_it_found(self):
        for key, code in {
            "moved": 1,
            "panel-rung": 1,
            "panel-rise": 1,
            "panel-turned": 1,
            "panel-lost": 6,
            "panel-held": 1,
            "panel-replaced": 6,
            "panel-ids": 6,
            "panel-dark-only": 1,
        }.items():
            with self.subTest(key):
                self.assertEqual(DONE[key][0], code, DONE[key][1])

    def test_dark_values_inside_the_panels_pass(self):
        code, said, _ = DONE["held"]
        self.assertEqual(code, 0, said)

    def test_the_only_lower_rung_part_in_a_panel_must_still_rise(self):
        self.assertIn(
            "p#dim",
            faults("panel-rung", MORE)["the light theme"],
            DONE["panel-rung"][1],
        )

    def test_a_panel_lost_in_one_state_is_unmeasured_under_every_question(self):
        _, said, answers = DONE["panel-lost"]
        for qid in schemes.QUESTION_IDS:
            with self.subTest(qid):
                why = json.dumps(answers[qid]["unmeasured"])
                self.assertIn("Shuts", why, said)
                self.assertIn(
                    "was read in the light theme and not in the dark theme", why, said
                )


class Clean(unittest.TestCase):
    def test_the_clean_page_meets_every_record(self):
        code, said, found = DONE["clean"]
        self.assertEqual(code, 0, said)
        for qid in schemes.QUESTION_IDS:
            with self.subTest(qid):
                self.assertEqual(
                    (found[qid]["answer"], found[qid]["unmeasured"]), ("pass", [])
                )

    def test_what_may_stay_is_listed_as_exempt(self):
        found = DONE["clean"][2]
        self.assertEqual(
            [f["subject"] for f in found[PALETTE]["exempt"]],
            ["div#sample", "div#brand"],
        )
        self.assertEqual(
            sorted(f["subject"] for f in found[FORCED]["exempt"]),
            ["div#chart > div.grid", "div#swatch"],
        )


class Edges(unittest.TestCase):
    def test_a_page_inverted_in_dark_fails_by_that_alone(self):
        found = faults("edge", PALETTE)
        self.assertEqual(list(found), ["html"])
        self.assertIn("filter: invert()", found["html"])

    def test_a_theme_more_contrast_leaves_alone_is_one_fault_naming_its_parts(self):
        found = faults("edge", MORE)
        self.assertEqual(list(found), ["the light theme"])
        self.assertIn("p#soft", found["the light theme"])

    def test_a_state_marked_by_a_class_or_a_fill_alone_is_lost(self):
        self.assertEqual(set(faults("edge", FORCED)), {"here", "check"})

    def test_a_root_that_opts_out_is_a_fault_though_the_chart_lies_in_it(self):
        self.assertEqual(DONE["root"][0], 1, DONE["root"][1])
        self.assertEqual(list(faults("root", FORCED)), ["html"])

    def test_what_cannot_be_told_is_not_judged(self):
        reasons = [u["reason"] for u in DONE["edge"][2][FORCED]["unmeasured"]]
        for start in (
            r"canvas#drawn may be a chart",
            r"span#swapped shows on the page and is not found, cannot be scrolled into view, or",
            r"button#mute looks the same with its state turned off",
            r"p#own sets forced-color-adjust: none, and --parts does not say",
        ):
            with self.subTest(start):
                self.assertTrue(any(re.match(start, r) for r in reasons), reasons)

    def test_an_opt_out_faults_once_every_part_it_could_be_is_declared_absent(self):
        self.assertIn("own", faults("edge-declared", FORCED))
        reasons = [u["reason"] for u in DONE["edge-declared"][2][FORCED]["unmeasured"]]
        self.assertFalse([r for r in reasons if "canvas" in r or "p#own" in r])


class Usage(unittest.TestCase):
    def refused(self, *args):
        page = os.path.join(FIXTURES, "schemes-root.html")
        r = child.run(
            [
                sys.executable,
                SCRIPT,
                page,
                "--out",
                os.path.join(SCRATCH.name, "u"),
                *args,
            ],
            timeout=RUN_S,
        )
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        return r.stderr

    def test_a_part_that_is_no_selector_is_named(self):
        parts = os.path.join(SCRATCH.name, "bad.json")
        for part in ("swatch", "colour-picker", "brand-fill"):
            with self.subTest(part):
                with open(parts, "w", encoding="utf8") as fh:
                    json.dump({"declared": {part: "p["}}, fh)
                self.assertIn(
                    "--parts is not a CSS selector: p[",
                    self.refused("--schemes", "--parts", parts),
                )

    def test_two_modes_at_once_are_refused(self):
        self.assertIn("not allowed with", self.refused("--schemes", "--pointer"))


class Accents(unittest.TestCase):
    BLUE = (26, 79, 180)

    def judged(self, was, now, *, link=False, colours=(BLUE, BLUE), unread=False):
        light, dark = (
            schemes.Accent("text", ratio, colour, link)
            for ratio, colour in zip((was, now), colours, strict=True)
        )
        return schemes.accents_judged(
            [("a", light, dark._replace(unread=unread))], TABLE
        )

    def test_a_fall_below_the_floor_or_off_a_rung_faults_and_a_fall_on_it_does_not(
        self,
    ):
        self.assertTrue(self.judged(7.4, 6.9).faults)
        self.assertTrue(self.judged(5, 4.4).faults)
        self.assertFalse(self.judged(6.9, 4.6).faults)
        self.assertFalse(self.judged(4.4, 2).faults)

    def test_a_neutral_part_is_read_only_where_it_is_a_link(self):
        grey = ((80, 80, 80), (80, 80, 80))
        self.assertFalse(self.judged(8, 2, colours=grey).faults)
        self.assertTrue(self.judged(8, 2, link=True, colours=grey).faults)

    def test_a_hue_may_drift_along_a_ramp(self):
        amber = ((180, 83, 9), (251, 191, 36))
        self.assertFalse(self.judged(5, 9, colours=amber).faults)
        self.assertTrue(
            self.judged(5, 9, colours=((179, 38, 30), (107, 214, 138))).faults
        )

    def test_an_accent_that_cannot_be_read_is_unmeasured_and_never_passes(self):
        for was, now, unread, why in (
            (5, None, False, "not found again in the dark theme"),
            (5, None, True, "cannot be read in the dark theme"),
            (5, 6, True, "cannot be read in the dark theme"),
        ):
            with self.subTest(was=was, now=now):
                got = self.judged(was, now, unread=unread)
                self.assertEqual(got.faults, [])
                self.assertIn(why, " ".join(got.unmeasured))
        never = schemes.Accent("text", None, self.BLUE)
        now = schemes.Accent("text", 5, self.BLUE)
        for unread, count in ((True, 1), (False, 0)):
            with self.subTest(light_unread=unread):
                got = schemes.accents_judged(
                    [("a", never._replace(unread=unread), now)], TABLE
                )
                self.assertEqual((len(got.unmeasured), got.faults), (count, []))
        lost = schemes.accents_judged(
            [("a", schemes.Accent("text", 5, self.BLUE), None)], TABLE
        )
        self.assertIn("not found again in the dark theme", lost.unmeasured[0])

    def test_like_named_texts_pair_in_order_and_an_odd_number_pairs_with_nothing(self):
        self.assertEqual(
            schemes.text_pairs({"a": [1, 2]}, {"a": [3, 4]}),
            [("a", 1, 3), ("a", 2, 4)],
        )
        self.assertEqual(
            schemes.text_pairs({"a": [1, 2]}, {"a": [3]}),
            [("a", 1, None), ("a", 2, None)],
        )


class Containers(unittest.TestCase):
    YELLOW = (255, 212, 0)

    def judged(self, light, dark, *, ground=(18, 18, 18), brand=False, declared=True):
        was = {"subject": "div", "gradient": None, "fill": light}
        now = {
            "gradient": None,
            "fill": dark,
            "ground": ground,
            "own": False,
            "brand": brand,
        }
        return schemes.containers_judged(
            [was], [now], brand_declared=declared, table=TABLE
        )

    def test_a_light_tone_stays_a_fault_until_past_the_middle(self):
        for after, faulted in (
            ((232, 240, 254), 1),
            ((160, 160, 160), 1),
            ((130, 130, 130), 0),
        ):
            with self.subTest(after):
                got = self.judged((232, 240, 254), after)
                self.assertEqual(len(got.faults), faulted)

    def test_a_fill_dark_in_light_and_its_grounds_own_colour_may_stay(self):
        white = (255, 255, 255)
        for got in (
            self.judged((20, 20, 20), (240, 240, 240)),
            self.judged(white, white, ground=white),
        ):
            self.assertEqual(got, answering.unjudged())

    def test_only_a_declared_brand_fill_may_stay_light(self):
        for fill in (self.YELLOW, (247, 225, 198)):
            with self.subTest(fill):
                self.assertEqual(len(self.judged(fill, fill, brand=True).exempt), 1)
                self.assertEqual(len(self.judged(fill, fill).faults), 1)
        got = self.judged(self.YELLOW, self.YELLOW, declared=False)
        self.assertEqual(got.faults, [])
        self.assertIn("may be a brand fill", got.unmeasured[0])

    def test_a_kept_gradient_or_a_box_gone_in_dark_is_unmeasured(self):
        was = {"subject": "div", "gradient": "linear-gradient(a)", "fill": None}
        for now, count in (
            ({"gradient": "linear-gradient(a)", "brand": False}, 1),
            ({"gradient": "linear-gradient(b)", "brand": False}, 0),
            (None, 1),
        ):
            with self.subTest(now):
                got = schemes.containers_judged(
                    [was], [now], brand_declared=True, table=TABLE
                )
                self.assertEqual((len(got.unmeasured), got.faults), (count, []))


class Raised(unittest.TestCase):
    def test_only_a_part_on_the_lower_rung_owes_a_rise(self):
        part = contrasts.PartReading
        normal = [
            part("low", "text", 5.0),
            part("top", "text", 7.2),
            part("under", "text", 3.0),
        ]
        for more, faulted in ((5.0, 1), (4.8, 1), (5.2, 0)):
            with self.subTest(more):
                found, unread = schemes.raised_faults(
                    "light",
                    normal,
                    [
                        part("low", "text", more),
                        part("top", "text", 7.2),
                        part("under", "text", 3.0),
                    ],
                    TABLE,
                )
                self.assertEqual(
                    ([f["subject"] for f in found], unread), (["low"] * faulted, [])
                )

    def test_one_of_two_like_named_parts_left_alone_is_a_fault(self):
        normal, more = (
            [contrasts.PartReading("low", "text", x) for x in ratios]
            for ratios in ((4.6, 4.8), (7.0, 4.8))
        )
        found, _ = schemes.raised_faults("light", normal, more, TABLE)
        self.assertIn("at 4.80:1 in the light theme", found[0]["detail"])

    def test_a_part_not_found_again_is_unmeasured(self):
        found, (why,) = schemes.raised_faults(
            "dark", [contrasts.PartReading("low", "icon", 3.5)], [], TABLE
        )
        self.assertEqual(found, [])
        self.assertIn("was not read in the dark theme", why)


class Marks(unittest.TestCase):
    def seen(self, box, ratio=5.0):
        return schemes.Seen(ratio, np.zeros(3), box)

    def shown(self, *marks):
        listed = [
            {"kind": kind, "where": where, "chart": 0} for kind, where, _ in marks
        ]
        return schemes.shown_marks(listed, [self.seen(box) for *_, box in marks])

    def test_a_loose_line_or_large_box_is_no_icon_and_a_named_one_is(self):
        for where, box, shown in (
            ("loose", [0, 0, 40, 2], []),
            ("loose", [0, 0, 200, 200], []),
            ("loose", [0, 0, 10, 10], [0]),
            ("control", [0, 0, 20, 2], [0]),
            ("named", [0, 0, 200, 200], [0]),
        ):
            with self.subTest(where=where, box=box):
                self.assertEqual(self.shown(("icon", where, box)), shown)

    def test_what_lies_behind_text_or_a_smaller_icon_is_a_ground(self):
        disc = ("icon", "named", [0, 0, 40, 40])
        self.assertEqual(self.shown(disc, ("text", None, [10, 10, 30, 30])), [1])
        self.assertEqual(self.shown(disc, ("icon", "named", [10, 10, 30, 30])), [1])
        self.assertEqual(self.shown(disc, ("text", None, [50, 0, 80, 20])), [0, 1])

    def test_marks_read_at_different_scroll_positions_are_not_compared(self):  # #1085
        listed = [{"kind": k, "where": "named"} for k in ("icon", "text")]
        disc = self.seen([0, 0, 40, 40])
        words = self.seen([10, 10, 30, 30])._replace(scroller="1,0", shifted=True)
        self.assertEqual(schemes.shown_marks(listed, [disc, words]), [0, 1])
        same = disc._replace(scroller="1,0")
        self.assertEqual(schemes.shown_marks(listed, [same, words]), [1])
        unmoved = words._replace(shifted=False)
        self.assertEqual(schemes.shown_marks(listed, [disc, unmoved]), [1])

    def test_the_box_round_every_other_mark_is_the_plots_ground(self):
        plot = ("chart mark", None, [0, 0, 100, 100])
        bars = [("chart mark", None, [x, 50, x + 10, 100]) for x in (0, 20)]
        self.assertEqual(self.shown(plot, *bars), [1, 2])
        self.assertEqual(self.shown(plot), [0])

    def test_pixels_that_move_by_themselves_are_not_read(self):
        on = np.full((10, 10, 3), 255, dtype=np.uint8)
        off = on.copy()
        off[2:4, 2:4] = 0
        self.assertEqual(schemes.seen(on, on, off, [0, 0, 10, 10]).box, [2, 2, 4, 4])
        self.assertEqual(schemes.seen(on, off, off, [0, 0, 10, 10]), schemes.UNSEEN)

    def test_a_faint_mark_need_only_show_as_it_did(self):
        mark = {"kind": "icon", "subject": "i", "where": "named", "exempt": False}
        for was, now, faulted in (
            (2.0, 2.0, False),
            (2.0, 1.2, True),
            (9, 3, False),
            (9, 2.9, True),
        ):
            with self.subTest(was=was, now=now):
                got = schemes.forced_judged(
                    "dark",
                    [mark],
                    [self.seen([0, 0, 9, 9], was)],
                    [self.seen([0, 0, 9, 9], now)],
                    table=TABLE,
                )
                self.assertEqual(bool(got.faults), faulted)


class Overlap(unittest.TestCase):
    def test_marks_past_the_last_group_are_said_to_be_unread(self):
        stacked = "".join(
            f'<svg id="s{k}" width="20" height="20" style="position:absolute;top:{k}px"><rect width="20" height="20"/></svg>'
            for k in range(3)
        )
        at = types.SimpleNamespace(parts={}, absent={"chart": None}, logotype=[])
        with (
            sync_playwright() as p,
            unittest.mock.patch.object(schemes, "MAX_GROUPS", 2),
        ):
            browser = p.chromium.launch()
            page = browser.new_page()
            page.set_content(stacked)
            read = schemes.Schemes(browser, at, 390, read=None, scripts=())
            _, normal = read.marks(page)
            browser.close()
        self.assertEqual([s is None for s in normal], [False, False, True])
        self.assertTrue(
            read.out[FORCED].unmeasured[0].startswith("svg#s2 could not be read")
        )

    def test_a_pseudo_icon_whose_box_devtools_refuses_is_said_to_be_unread(self):
        with (
            sync_playwright() as p,
            unittest.mock.patch.object(
                schemes.pseudo_boxes, "page_boxes", return_value=[None]
            ),
        ):
            browser = p.chromium.launch()
            page = browser.new_page()
            page.set_content(
                '<style>i::after { content: ""; display: block; width: 9px; height: 9px; background: #000 }</style><i></i>'
            )
            at = types.SimpleNamespace(parts={}, absent={"chart": None}, logotype=[])
            reader = schemes.Schemes(browser, at, 390, read=None, scripts=())
            _, normal = reader.marks(page)
            browser.close()
        self.assertEqual(normal, [None])


if __name__ == "__main__":
    child.main()
