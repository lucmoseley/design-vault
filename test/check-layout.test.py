import concurrent.futures
import contextlib
import datetime
import html.parser
import io
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import time
import unittest
import unittest.mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path
from progress_lines import counted, runs, ticks  # noqa: E402
import localhost  # noqa: E402
import refused_styles  # noqa: E402
import roomy  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-layout.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "layout")
SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

layout = siblings.load(SCRIPTS, "check-layout.py")
conditions = siblings.load(SCRIPTS, "conditions.py")

SCRATCH = tempfile.TemporaryDirectory()
TEXT = ["--widths", "620-700", "--step", "40"]
ALL_MODES = ["--text", "spacing", "--text", "zoom", "--text", "size"]
NO_CHANGE = os.path.join(SCRATCH.name, "no-change.table")
pathlib.Path(NO_CHANGE).write_text(
    "vault.text-spacing | spacing | line-height 1, after-paragraph 0, letter-spacing 0, word-spacing 0\n"
    "vault.fluid-type | zoom | 1\n"
    "vault.fluid-type | size | 1\n"
)
SPACING_MODES = (
    "large-spaces",
    "block-space",
    "column-lines",
    "sibling-gap",
    "control-padding",
    "box-padding",
    "text-tracks",
    "gutter-width",
    "side-margin",
    "column-span",
    "translated-column",
)
TIER01 = os.path.join(SCRATCH.name, "tier01.table")
pathlib.Path(TIER01).write_text(
    "".join(
        line
        for line in pathlib.Path(layout.TABLE).read_text().splitlines(keepends=True)
        if not any(f"| {mode} |" in line for mode in SPACING_MODES)
    )
)
RECORDS = ["--widths", "390-1400", "--step", "310", "--records"]
DEVICES = ["--widths", "320-2560", "--step", "320", "--records"]
PHONE = ["--widths", "320-320", "--records"]
OFF_LINE = (
    "starts its text at {} px, off the {} px edge the page's other sections share"
)
# guess, #937: long enough that a reader which does not wait misses the picture
LATE_S = 0.5
NOT_IN_BAR = "sits at {}, not in a bar along the bottom an app's nav takes under 600 px"
RECORD_FACTS = [
    "--parts",
    os.path.join(FIXTURES, "tier01-parts.json"),
    "--brief",
    "kind=site",
]
PHONE_AND_DESK = ["--widths", "320-1280", "--step", "960", "--records"]
FOCAL_BOX = "1100,350,200,200"
RUNS = {
    "overflow": ("overflow.html", ["--widths", "320-620"]),
    "nested": ("nested.html", ["--widths", "320-620"]),
    "probe": ("probe.html", ["--widths", "420-430"]),
    "refused": (
        refused_styles.refusing(os.path.join(FIXTURES, "probe.html"), SCRATCH.name),
        ["--widths", "420-430"],
    ),
    "cut": ("cut.html", ["--widths", "320-520"]),
    "clip": ("clip.html", ["--widths", "320-420", "--step", "100"]),
    "deferred": ("deferred.html", ["--widths", "320-320"]),
    "slide": ("slide.html", ["--widths", "1080-1360"]),
    "under": ("under.html", ["--widths", "780-920"]),
    "crowd": ("crowd.html", ["--widths", "1480-1620"]),
    "sronly": ("sronly.html", ["--widths", "600-610"]),
    "details-closed": ("details-closed.html", ["--widths", "600-610"]),
    "details-open": ("details-open.html", ["--widths", "600-610"]),
    "details-lines": ("details-lines.html", ["--widths", "1600-1600", "--records"]),
    "details-face": ("details-face.html", ["--widths", "1600-1600", "--records"]),
    "details-refuses": (
        "details-refuses.html",
        ["--widths", "1600-1600", "--records"],
    ),
    "touch": ("touch.html", ["--widths", "760-775", "--step", "1"]),
    "nometa": ("nometa.html", ["--widths", "763-772", "--step", "1"]),
    "fixed": ("fixed.html", ["--widths", "595-605"]),
    "fold": ("fold.html", ["--widths", "320-800", "--cta", ".book"]),
    "wide": ("wide.html", ["--widths", "1900-2560"]),
    "missing": (
        "fold.html",
        ["--widths", "320-320", "--cta", ".nowhere", "--focal", ".nowhere=1,1,2,2"],
    ),
    "hidden": ("fold.html", ["--widths", "320-320", "--cta", ".gone"]),
    "clean": ("clean.html", ["--cta", ".book", "--step", "20"]),
    "shots": ("clean.html", ["--step", "400"]),
    "devices": ("clean.html", ["--devices", "1300-1340"]),
    "devices-part": ("clean.html", ["--devices", "1300-1340", "--widths", "1300-1320"]),
    "spacing-fault": ("text-spacing-fault.html", [*TEXT, *ALL_MODES]),
    "spacing-clean": ("text-spacing-clean.html", [*TEXT, *ALL_MODES]),
    "spacing-table": (
        "text-spacing-fault.html",
        [*TEXT, *ALL_MODES, "--table", NO_CHANGE],
    ),
    "size-only": ("text-spacing-fault.html", [*TEXT, "--text", "size"]),
    "records-fault": ("tier01-fault.html", [*RECORDS, *RECORD_FACTS]),
    "records-clean": ("tier01-clean.html", [*RECORDS, *RECORD_FACTS]),
    "records-bare": ("tier01-fault.html", ["--widths", "390-390", "--records"]),
    "apart-plain": (
        "tier01-fault.html",
        [*RECORDS[:4], "--cta", "a", "--focal", "a=1,1,2,2"],
    ),
    "apart-spacing": ("tier01-fault.html", [*RECORDS[:4], "--text", "spacing"]),
    "one-run": (
        "tier01-fault.html",
        [
            *RECORDS,
            *RECORD_FACTS,
            "--cta",
            "a",
            "--focal",
            "a=1,1,2,2",
            "--text",
            "spacing",
        ],
    ),
    "records-site": ("tier01-real-site.html", [*RECORDS, "--brief", "kind=site"]),
    "records-app": ("tier01-real-app.html", [*RECORDS, "--brief", "kind=app"]),
    "records-overlay": ("tier01-real-overlay.html", [*RECORDS, "--brief", "kind=site"]),
    "header-rail-app": ("nav-header-rail.html", [*DEVICES, "--brief", "kind=app"]),
    "header-rail-site": ("nav-header-rail.html", [*DEVICES, "--brief", "kind=site"]),
    "header-rail-bare": ("nav-header-rail.html", DEVICES),
    "header-overlap": ("nav-header-overlap.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-long-rail": ("nav-long-rail.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-no-main-rail": ("nav-no-main-rail.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-menu-in-rail": ("nav-menu-in-rail.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-list-pane": ("nav-list-pane.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-shell-below": ("nav-shell-below.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-escaped": ("nav-escaped.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-escaped-left": ("nav-escaped-left.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-beside-header": ("nav-beside-header.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-collapsed-rail": (
        "nav-collapsed-rail.html",
        [*DEVICES, "--brief", "kind=app"],
    ),
    "nav-over-map": ("nav-over-map.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-content-column": (
        "nav-content-column.html",
        [*DEVICES, "--brief", "kind=app"],
    ),
    "nav-no-main-short": (
        "nav-no-main.html",
        [
            *("--widths", "560-560", "--heights", "400,400,400"),
            *("--records", "--brief", "kind=app"),
        ],
    ),
    "nav-closed-sidebar": (
        "nav-closed-sidebar.html",
        [*DEVICES, "--brief", "kind=app"],
    ),
    "nav-main-column": ("nav-main-column.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-bottom-sheet": ("nav-bottom-sheet.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-card-strip": ("nav-card-strip.html", PHONE),
    "nav-inset": ("nav-inset-wrapper.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-no-main": ("nav-no-main.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-fixed": ("nav-fixed-in-header.html", [*DEVICES, "--brief", "kind=app"]),
    "nav-footer-list": ("nav-footer-list.html", PHONE),
    "nav-rows": ("nav-rows.html", PHONE),
    "nav-bar-then-row": ("nav-bar-then-row.html", [*DEVICES, "--brief", "kind=app"]),
    "columns-clean": ("tier01-columns-clean.html", RECORDS),
    "columns-fault": ("tier01-columns-fault.html", RECORDS),
    "columns-beside": ("tier01-columns-beside.html", RECORDS),
    "cards-clean": ("tier01-cards-clean.html", RECORDS),
    "cards-fault": ("tier01-cards-fault.html", RECORDS),
    "grounds-clean": ("tier01-grounds-clean.html", RECORDS),
    "grounds-fault": ("tier01-grounds-fault.html", RECORDS),
    "paper-fault": ("tier01-paper-fault.html", RECORDS),
    "lines-fault": ("tier01-lines-fault.html", RECORDS),
    "shell-clean": ("tier01-shell-clean.html", RECORDS),
    "screen-clean": ("tier01-screen-clean.html", RECORDS),
    "panels-clean": ("tier01-panels-clean.html", RECORDS),
    "panels-fault": ("tier01-panels-fault.html", RECORDS),
    "bleed-fault": ("tier01-bleed-fault.html", RECORDS),
    "table-wrap-fault": (
        "table-wrap-fault.html",
        ["--widths", "1360-1360", "--records"],
    ),
    "table-wrap-passes": (
        "table-wrap-passes.html",
        ["--widths", "1360-1360", "--records"],
    ),
    "records-gaps": (
        "tier01-gaps.html",
        [*RECORDS, "--parts", os.path.join(FIXTURES, "tier01-gaps-parts.json")],
    ),
    "hidden-labels": ("hidden-labels.html", PHONE),
    "cut-labels": ("cut-labels.html", PHONE),
    "hidden-headings": (
        "hidden-headings.html",
        [
            *("--widths", "1280-1280", "--records", "--brief", "page=default"),
            *("--parts", os.path.join(FIXTURES, "tier01-parts.json")),
        ],
    ),
    "hidden-items": ("hidden-items.html", [*PHONE_AND_DESK, "--brief", "kind=site"]),
    "shut-by-clip": ("shut-by-clip.html", PHONE),
    "shut-items": ("shut-items.html", [*PHONE_AND_DESK, "--brief", "kind=site"]),
    "main-grid": ("tier01-main-grid.html", ["--widths", "700-700", "--records"]),
    "reading-column": (
        "tier01-reading-column.html",
        ["--widths", "1400-1400", "--records", "--brief", "page=reading"],
    ),
    "reading-wide": (
        "tier01-reading-wide.html",
        ["--widths", "1400-1400", "--records", "--brief", "page=reading"],
    ),
    **{
        f"fill-{name}-{role}": (
            f"fill-{name}.html",
            [
                *("--widths", span, "--step", "253", "--records"),
                *("--brief", f"page={role}"),
                *("--parts", os.path.join(FIXTURES, "tier01-parts.json")),
            ],
        )
        for name, span, roles in (
            ("routine", "1536-1536", ("reading", "default", "canvas")),
            ("narrow-list", "1283-1536", ("reading", "default")),
            ("columns", "1030-1536", ("reading", "default")),
            ("index", "1030-1536", ("reading", "default")),
            ("pane", "1100-1353", ("reading", "default")),
            ("gutters", "1024-1024", ("reading", "default")),
            ("article", "1536-1536", ("reading",)),
            ("blocks", "1536-1536", ("reading",)),
            ("essay", "1536-1536", ("reading",)),
            ("table", "1536-1536", ("reading",)),
            ("posts", "1536-1536", ("reading",)),
            ("shell", "1536-1536", ("reading",)),
            ("settings", "1536-1536", ("default",)),
            ("questions", "1536-1536", ("default",)),
            ("one-screen", "1536-1536", ("reading",)),
        )
        for role in roles
    },
    "fill-narrow-window": (
        "fill-routine.html",
        [
            *("--widths", "390-900", "--step", "510"),
            *("--records", "--brief", "page=reading"),
            *("--parts", os.path.join(FIXTURES, "tier01-parts.json")),
        ],
    ),
    "records-narrow": (
        "tier01-fault.html",
        ["--widths", "400-500", "--step", "100", "--records", *RECORD_FACTS],
    ),
    "records-wide": (
        "tier01-fault.html",
        ["--widths", "700-900", "--step", "200", "--records", *RECORD_FACTS],
    ),
    "focal-cover": (
        "focal-cover.html",
        [
            "--widths",
            "430-450",
            "--step",
            "1",
            "--focal",
            f".hero={FOCAL_BOX}",
            "--focal",
            f".inset={FOCAL_BOX}",
            "--focal",
            f".dense={FOCAL_BOX}",
        ],
    ),
    "focal-position": (
        "focal-position.html",
        [
            "--widths",
            "560-590",
            "--step",
            "1",
            "--focal",
            f".hero={FOCAL_BOX}",
            "--focal",
            f".wide={FOCAL_BOX}",
            "--focal",
            f".over={FOCAL_BOX}",
            "--focal",
            f".near={FOCAL_BOX}",
            "--focal",
            f".sized={FOCAL_BOX}",
        ],
    ),
    "focal-kept": (
        "focal-kept.html",
        [
            "--step",
            "20",
            "--focal",
            f".hero={FOCAL_BOX}",
            "--focal",
            f".band={FOCAL_BOX}",
            "--focal",
            f".edge={FOCAL_BOX}",
        ],
    ),
    "focal-unmeasured": (
        "focal-unmeasured.html",
        [
            "--widths",
            "400-420",
            "--step",
            "20",
            "--focal",
            f".turned={FOCAL_BOX}",
            "--focal",
            ".two=1,1,2,2",
            "--focal",
            ".gone=1,1,2,2",
            "--focal",
            ".round=1,1,2,2",
            "--focal",
            ".swap=1,1,2,2",
        ],
    ),
}
PARALLEL = 4  # guess, #501
SWEEP_S = 600  # guess, #501
REFUSED_S = 120  # guess, #501
DONE = child.Fetched(lambda name: sweep(name))


def setUpModule():
    stale = pathlib.Path(SCRATCH.name, "shots", "layout-320-20200101T000000Z.png")
    stale.parent.mkdir(parents=True)
    stale.write_bytes(b"")
    with concurrent.futures.ThreadPoolExecutor(PARALLEL) as pool:
        runs = child.wanted(RUNS)
        DONE.update(zip(runs, pool.map(sweep, runs), strict=True))


def sweep(name):
    fixture, extra = RUNS[name]
    out = os.path.join(SCRATCH.name, name)
    if "--records" in extra and "--table" not in extra:
        extra = [*extra, "--table", TIER01]
    r = child.run(
        [sys.executable, SCRIPT, os.path.join(FIXTURES, fixture), "--out", out, *extra],
        timeout=SWEEP_S,
    )
    found = None
    if os.path.exists(os.path.join(out, "layout.json")):
        with open(os.path.join(out, "layout.json"), encoding="utf8") as fh:
            found = json.load(fh)
    return r.returncode, r.stdout, r.stderr, found, out


def tearDownModule():
    SCRATCH.cleanup()


def spans(name, kind):
    return [
        (r["from"], r["to"], r["subject"], r["detail"])
        for r in DONE[name][3]["ranges"]
        if r["kind"] == kind
    ]


class OneCopy(unittest.TestCase):
    def test_the_probe_parse_loads_shares_this_copy(self):  # #562
        self.assertIs(siblings.load(SCRIPTS, "probe.py").conditions, layout.conditions)


class Ranges(unittest.TestCase):
    def fault(self, kind, subject, detail="d"):
        return {"kind": kind, "subject": subject, "detail": detail}

    def test_consecutive_widths_join_and_a_gap_splits_78(self):
        a = self.fault("scroll", "div.a")
        found = [(320, [a]), (325, [a]), (330, []), (335, [a])]
        self.assertEqual(
            [(r["from"], r["to"]) for r in layout.ranges(found)],
            [(320, 325), (335, 335)],
        )

    def test_the_detail_is_the_first_widths(self):
        found = [
            (320, [self.fault("cta", ".b", "first")]),
            (325, [self.fault("cta", ".b", "second")]),
        ]
        self.assertEqual(layout.ranges(found)[0]["detail"], "first")

    def test_subjects_and_kinds_are_apart(self):
        found = [
            (
                320,
                [
                    self.fault("overlap", "x"),
                    self.fault("scroll", "x"),
                    self.fault("scroll", "y"),
                ],
            )
        ]
        self.assertEqual(
            [(r["kind"], r["subject"]) for r in layout.ranges(found)],
            [("scroll", "x"), ("scroll", "y"), ("overlap", "x")],
        )


class Zoom(unittest.TestCase):
    def test_each_value_is_judged_as_the_act_rule_judges_it(self):
        cases = {
            None: [],
            "": [],
            "width=device-width, initial-scale=1": [],
            "user-scalable=no": ["user-scalable=no"],
            "user-scalable=0": ["user-scalable=0"],
            "user-scalable=0.5": ["user-scalable=0.5"],
            "user-scalable=1": [],
            "user-scalable=-1": [],
            "user-scalable=yes": [],
            "user-scalable=device-width": [],
            "maximum-scale=1.9": ["maximum-scale=1.9"],
            "maximum-scale=2": [],
            "maximum-scale=-1": [],
            "maximum-scale=yes": ["maximum-scale=yes"],
            "maximum-scale=device-height": [],
            "Width=device-width; MAXIMUM-SCALE = 1": ["maximum-scale=1"],
            "initial-scale=1 maximum-scale=1 user-scalable=no": [
                "maximum-scale=1",
                "user-scalable=no",
            ],
        }
        for content, want in cases.items():
            self.assertEqual(layout.zoom_blocks(content), want, content)


class Scale(unittest.TestCase):
    def test_a_page_laid_out_at_the_phones_width_but_shown_zoomed_is_a_fault(self):
        got = {
            "metas": ["width=device-width, initial-scale=2"],
            "laidWidth": 390,
            "scale": 2,
        }
        [fault] = layout.viewport_faults(390, got)
        self.assertEqual(fault["kind"], "viewport")
        self.assertIn(
            "lay the page out 390 px wide and show it at 200%", fault["detail"]
        )

    def test_a_scale_within_rounding_of_1_is_not(self):
        got = {"metas": ["width=device-width"], "laidWidth": 390, "scale": 1.004}
        self.assertEqual(layout.viewport_faults(390, got), [])


def run_it(*args):
    return child.run([sys.executable, SCRIPT, *map(str, args)], timeout=REFUSED_S)


class Spread(unittest.TestCase):
    def test_three_browsers_find_what_one_finds_833(self):
        roomy.browsers(self)
        got = []
        for jobs in (1, 3):
            with tempfile.TemporaryDirectory() as out:
                _, at = layout.parse(
                    [
                        os.path.join(FIXTURES, "tier01-fault.html"),
                        "--out",
                        out,
                        *RECORDS,
                        *RECORD_FACTS,
                        "--text",
                        "spacing",
                        "--jobs",
                        str(jobs),
                    ]
                )
                with contextlib.redirect_stderr(io.StringIO()):
                    found, _, looping, text, raised, rec = layout.run(
                        at, datetime.datetime(2020, 1, 1, tzinfo=datetime.UTC)
                    )
                got.append(
                    (
                        found,
                        looping,
                        text,
                        raised,
                        dict(rec.found),
                        rec.seen,
                        rec.notes,
                        rec.unmet,
                    )
                )
        self.assertEqual(got[0], got[1])
        self.assertTrue(all(got[0][n] for n in (0, 4, 5, 6)) and got[0][2]["spacing"])

    def test_a_width_s_records_join_the_sweep_s_833(self):
        _, at = layout.parse(
            [os.path.join(FIXTURES, "tier01-fault.html"), "--out", "-", *RECORDS]
        )
        rec = layout.Records(at)
        part = rec.fresh()
        part.add(390, [{"kind": "k"}], ["seen"])
        part.notes.append((390, {"cards": []}))
        part.unmet["mode"] = "why"
        rec.take(part)
        self.assertEqual(
            (dict(rec.found), rec.seen, rec.notes, rec.unmet),
            ({390: [{"kind": "k"}]}, {"seen"}, [(390, {"cards": []})], {"mode": "why"}),
        )


class Arguments(unittest.TestCase):
    def run_it(self, *args):
        return run_it(*args)

    def test_a_span_outside_the_sweep_is_refused(self):
        with tempfile.TemporaryDirectory() as out:
            r = self.run_it(
                os.path.join(FIXTURES, "clean.html"),
                "--out",
                out,
                "--widths",
                "200-900",
            )
        self.assertEqual(r.returncode, 2)
        self.assertIn("--widths", r.stderr)

    def test_a_selector_the_browser_refuses_exits_2_and_leaves_no_earlier_report(self):
        with tempfile.TemporaryDirectory() as out:
            for stale in ("layout.json", "layout-320-20200101T000000Z.png"):
                pathlib.Path(out, stale).write_text("{}")
            r = self.run_it(
                os.path.join(FIXTURES, "clean.html"),
                "--out",
                out,
                "--widths",
                "320-320",
                "--cta",
                "[[",
            )
            left = os.listdir(out)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("--cta '[['", r.stderr)
        self.assertEqual(left, [])

    def test_a_brief_fact_or_parts_declaration_it_cannot_read_exits_2(self):
        with tempfile.TemporaryDirectory() as out:
            bad = pathlib.Path(out, "bad.json")
            bad.write_text("not json")
            for args, said in (
                (["--brief", "kind=shop"], "--brief wants kind=app|site"),
                (["--brief", "page=wide"], "got 'page=wide'"),
                (["--parts", pathlib.Path(out, "absent.json")], "cannot read --parts"),
                (["--parts", bad], f"--parts {bad}"),
            ):
                r = self.run_it(
                    os.path.join(FIXTURES, "tier01-clean.html"),
                    "--out",
                    out,
                    "--records",
                    *args,
                )
                self.assertEqual(r.returncode, 2, (args, r.stderr))
                self.assertIn(said, r.stderr, args)

    def test_a_partial_run_says_it_does_not_gate(self):
        _, stdout, _, found, _ = DONE["clean"]
        self.assertIn("NOT A GATING SWEEP", stdout)
        self.assertFalse(found["gating"])

    def test_a_sweep_over_the_whole_device_range_gates(self):
        _, stdout, _, found, out = DONE["devices"]
        self.assertEqual(
            sorted(int(n.split("-")[1]) for n in os.listdir(out) if n.endswith(".png")),
            [1300, 1340],
        )
        self.assertNotIn("NOT A GATING SWEEP", stdout)
        self.assertIn("swept 9 widths, 1300–1340 px every 5 px", stdout)
        self.assertTrue(found["gating"])
        self.assertEqual(
            (found["devices"], found["span"]), ([1300, 1340], [1300, 1340])
        )

    def test_a_sweep_short_of_the_device_range_does_not_gate(self):
        _, stdout, _, found, _ = DONE["devices-part"]
        self.assertIn(
            "NOT A GATING SWEEP: the craft gate needs 1300–1340 px every 5 px or finer\n",
            stdout,
        )
        self.assertFalse(found["gating"])
        self.assertEqual(found["span"], [1300, 1320])

    def test_widths_outside_the_device_range_are_refused(self):
        page = os.path.join(FIXTURES, "clean.html")
        for args, said in (
            (
                ["--devices", "1300-1340", "--widths", "1200-1320"],
                "--widths wants LOW-HIGH within 1300-1340",
            ),
            (["--devices", "200-1340"], "--devices wants LOW-HIGH within 320-2560"),
        ):
            with tempfile.TemporaryDirectory() as out:
                r = self.run_it(page, "--out", out, *args)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(said, r.stderr)


class Detectors(unittest.TestCase):
    def fault(self, name, kind):
        code, stdout, stderr, found, _ = DONE[name]
        self.assertEqual(code, 1, stdout + stderr)
        [held] = [r for r in found["ranges"] if r["kind"] == kind]
        self.assertIn(
            f"{conditions.span(held)}: {held['subject']} {held['detail']}", stdout
        )
        return held["from"], held["to"], held["subject"], held["detail"]

    def test_a_fixed_width_strip_scrolls_the_page_below_its_width(self):
        low, high, subject, detail = self.fault("overflow", "scroll")
        self.assertEqual((low, high, subject), (320, 595, "div.strip:nth-of-type(1)"))
        self.assertIn("280 px past", detail)

    def test_a_strip_widened_for_a_coarse_pointer_scrolls_up_to_the_phone_bands_edge(
        self,
    ):
        low, high, subject, detail = self.fault("touch", "scroll")
        self.assertEqual((low, high, subject), (760, 767, "div.strip"))
        self.assertIn("140 px past", detail)

    def test_a_page_with_no_viewport_meta_is_laid_out_980_px_wide_up_to_the_phone_bands_edge(
        self,
    ):
        low, high, subject, detail = self.fault("nometa", "viewport")
        self.assertEqual((low, high, subject), (763, 767, "the viewport meta"))
        self.assertEqual(
            detail,
            "is missing, so a phone 763 px wide lays the page out 980 px wide and shows it at 78%",
        )
        self.assertEqual({r["kind"] for r in DONE["nometa"][3]["ranges"]}, {"viewport"})

    def test_the_last_viewport_meta_fixing_the_width_is_caught_either_side_of_it(self):
        meta = '"width=600, maximum-scale=1.5"'
        self.assertEqual(
            spans("fixed", "viewport"),
            [
                (
                    595,
                    595,
                    "the viewport meta",
                    f"{meta} makes a phone 595 px wide lay the page out 600 px wide and show it at 99%",
                ),
                (
                    605,
                    605,
                    "the viewport meta",
                    f"{meta} makes a phone 605 px wide lay the page out 600 px wide and show it at 101%",
                ),
            ],
        )

    def test_a_viewport_meta_blocking_zoom_is_caught_through_the_phone_band(self):
        low, high, subject, detail = self.fault("fixed", "zoom")
        self.assertEqual((low, high, subject), (595, 605, "the viewport meta"))
        self.assertEqual(
            detail,
            "user-scalable=no and maximum-scale=1.5 keep a phone from zooming to 200%, as WCAG 1.4.4 asks",
        )

    def test_the_cause_inside_a_stretched_flex_item_is_named(self):
        low, high, subject, detail = self.fault("nested", "scroll")
        self.assertEqual((low, high, subject), (320, 595, "div.row > div.card"))
        self.assertIn("with div.row > div.card > div.wide inside it", detail)

    def test_a_fixed_boxs_text_past_the_edge_is_cut_off_though_a_box_around_it_clips(
        self,
    ):
        low, high, subject, _ = self.fault("overflow", "cut")
        self.assertEqual((low, high), (320, 415))
        self.assertIn("p.badge", subject)

    def test_text_past_a_hidden_edge_is_cut_off_inside_a_clipping_box_escaping_one_and_off_the_left(
        self,
    ):
        code, stdout, _, _, _ = DONE["cut"]
        self.assertEqual(code, 1)
        self.assertEqual(spans("cut", "scroll"), [])
        self.assertEqual(
            [(low, high, subject) for low, high, subject, _ in spans("cut", "cut")],
            [
                (320, 475, "div.box:nth-of-type(2) > p.tag"),
                (320, 445, "div.wrap:nth-of-type(1) > p.note"),
                (320, 495, "p.address:nth-of-type(1)"),
                (320, 520, "p.lead:nth-of-type(2)"),
            ],
        )
        self.assertIn(
            "320–520 px: p.lead:nth-of-type(2) runs 40 px past the screen's edge",
            stdout,
        )

    def test_a_cards_wrapped_title_its_box_cuts_off_fails_but_a_marked_or_reachable_cut_does_not(
        self,
    ):  # #683
        code, stdout, stderr, found, _ = DONE["clip"]
        self.assertEqual(code, 1, stdout + stderr)
        cut = sorted(
            (low, high, subject) for low, high, subject, _ in spans("clip", "clip")
        )
        self.assertEqual(len(cut), 3, cut)
        self.assertTrue(all((low, high) == (320, 320) for low, high, _ in cut), cut)
        for card in ("div.card.plain", "div.card.loose", "div.card.slid"):
            self.assertTrue(any(card in s for _, _, s in cut), (card, cut))
        self.assertEqual(found["answers"]["vault.reflow"], "fail")

    def test_a_section_under_content_visibility_auto_is_measured_at_its_drawn_height_where_a_label_over_it_still_overlaps(
        self,
    ):  # #683
        crossed = [subject for _, _, subject, _ in spans("deferred", "overlap")]
        self.assertEqual(len(crossed), 1, crossed)
        self.assertIn("p.pinned", crossed[0])
        self.assertNotIn("p.note", crossed[0])

    def test_text_sliding_over_a_photos_edge_overlaps_at_that_range(self):
        low, high, subject, detail = self.fault("slide", "overlap")
        self.assertEqual((low, high), (1100, 1340))
        self.assertIn("img.photo", subject)
        self.assertIn("crosses the image's edge", detail)

    def test_text_drawn_under_a_photo_overlaps_at_that_range(self):
        low, high, _, detail = self.fault("under", "overlap")
        self.assertEqual((low, high), (800, 900))
        self.assertIn("hidden under", detail)

    def test_hidden_text_is_found_below_the_first_screen_after_it_and_through_pointer_events_none(
        self,
    ):
        code, stdout, _, _, _ = DONE["probe"]
        self.assertEqual(code, 1)
        found = spans("probe", "overlap")
        self.assertEqual(
            [(low, high) for low, high, _, _ in found], [(420, 430), (420, 430)]
        )
        self.assertEqual(
            sorted(s.split(" > ")[1].split(" ")[0] for _, _, s, _ in found),
            ["p.caption", "p.heading"],
        )
        self.assertTrue(all("hidden under" in d for _, _, _, d in found))
        self.assertIn("p.caption text and", stdout)

    def test_a_page_that_refuses_added_styles_gets_the_same_answers_939(self):
        code, stdout, stderr, found, _ = DONE["refused"]
        self.assertEqual(code, 1, stdout + stderr)
        self.assertEqual(found["ranges"], DONE["probe"][3]["ranges"])

    def test_captions_hidden_for_a_screen_reader_over_a_photo_do_not_overlap_it(
        self,
    ):  # #220
        code, stdout, stderr, found, _ = DONE["sronly"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(found["ranges"], [])

    def test_links_in_a_closed_details_are_not_drawn_so_text_over_them_overlaps_nothing(
        self,
    ):  # #418
        code, stdout, stderr, found, _ = DONE["details-closed"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(found["ranges"], [])
        low, high, subject, _ = self.fault("details-open", "overlap")
        self.assertEqual((low, high), (600, 610))
        self.assertIn("div.group > ul", subject)
        self.assertIn("p.note", subject)

    def test_927_vault_line_length_reads_the_lines_a_closed_details_holds(self):
        code, stdout, stderr, found, _ = DONE["details-lines"]
        self.assertEqual(code, 1, stdout + stderr)
        self.assertEqual(found["records"]["answers"]["vault.line-length"], "fail")
        [held] = [r for r in found["records"]["ranges"] if r["kind"] == "line-length"]
        self.assertEqual(held["subject"], "main > details > p")

    def test_927_a_face_only_a_closed_details_uses_that_never_loads_is_refused(self):
        code, stdout, stderr, _, _ = DONE["details-face"]
        self.assertEqual(code, 6, stdout + stderr)
        self.assertIn("the web face Gone never loaded", stdout)

    def test_927_a_details_the_page_shuts_again_leaves_line_length_unjudged(self):
        code, stdout, stderr, found, _ = DONE["details-refuses"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertNotEqual(
            found["records"]["answers"]["vault.line-length"],
            "pass",
            stdout + stderr,
        )
        self.assertIn("was shut or hidden", stdout)

    def test_two_text_blocks_crossing_overlap_at_that_range(self):
        low, high, subject, _ = self.fault("crowd", "overlap")
        self.assertEqual((low, high), (1500, 1600))
        self.assertIn("p.lead", subject)
        self.assertIn("p.note", subject)

    def test_a_call_to_action_below_the_phone_screen_is_reported(self):
        low, high, subject, detail = self.fault("fold", "cta")
        self.assertEqual((low, high, subject), (320, 765, ".book"))
        self.assertIn("664 px tall", detail)

    def test_a_page_wider_than_1920_px_is_swept_at_2560(self):
        low, high, subject, _ = self.fault("wide", "scroll")
        self.assertEqual((low, high, subject), (2560, 2560, "div.rail"))

    def test_a_call_to_action_that_matches_nothing_or_is_never_shown_is_reported(self):
        self.assertEqual(self.fault("missing", "cta")[3], "matches nothing")
        self.assertEqual(self.fault("hidden", "cta")[3], "is not shown")

    def assert_units_counted(self, stderr, units):
        got = runs(stderr, "layout")
        self.assertEqual([unit for unit, _ in got], units, stderr)
        for unit, counts in got:
            self.assertEqual(counts, counted(len(counts)), unit)

    def test_the_record_reloads_print_their_own_lines_834(self):
        self.assert_units_counted(
            DONE["records-overlay"][2],
            ["width", "view", "tab", "popover", "screenshot"],
        )

    def test_a_clean_page_exits_0(self):
        code, stdout, stderr, found, _ = DONE["clean"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(found["ranges"], [])
        self.assertIn("call to action off the first screen: none", stdout)
        self.assert_units_counted(stderr, ["width", "screenshot"])
        self.assertEqual(ticks(stdout, "layout"), [])

    def test_each_gate_question_gets_its_own_answer_from_its_own_faults(self):
        cases = (
            ("overflow", {"vault.reflow": "fail", "vault.layout": None}),
            ("nometa", {"vault.reflow": "fail", "vault.layout": None}),
            ("fold", {"vault.reflow": "pass", "vault.layout": "fail"}),
            ("clean", {"vault.reflow": "pass", "vault.layout": "pass"}),
        )
        for name, want in cases:
            _, stdout, _, found, _ = DONE[name]
            for question, answer in want.items():
                self.assertEqual(found["answers"][question], answer, name)
                printed = "not checked, no --cta given" if answer is None else answer
                self.assertIn(f"\n{question}: {printed}\n", stdout, name)


class Focal(unittest.TestCase):
    def crops(self, name):
        code, stdout, stderr, found, _ = DONE[name]
        self.assertEqual(code, 1, stdout + stderr)
        self.assertEqual(found["answers"]["vault.focal-crop"], "fail")
        self.assertIn("\nvault.focal-crop: fail\n", stdout)
        got = {}
        for r in found["ranges"]:
            if r["kind"] == "crop":
                self.assertIn(
                    f"{conditions.span(r)}: {r['subject']} {r['detail']}", stdout
                )
                got[r["subject"]] = (r["from"], r["to"], r["detail"])
        return got

    def test_a_cover_image_loses_the_focal_box_off_a_phone_up_to_442_px_and_to_its_own_box(
        self,
    ):
        self.assertEqual(
            self.crops("focal-cover"),
            {
                ".hero": (
                    430,
                    442,
                    "cuts the focal box 16 px on its right, in the art's pixels, showing 91% of it",
                ),
                ".dense": (
                    430,
                    442,
                    "cuts the focal box 16 px on its right, in the art's pixels, showing 91% of it",
                ),
                ".inset": (
                    430,
                    450,
                    "cuts the focal box 162 px on its right, in the art's pixels, showing 18% of it",
                ),
            },
        )

    def test_a_background_pinned_left_loses_it_up_to_576_px_and_a_clipping_frame_at_every_width(
        self,
    ):
        self.assertEqual(
            self.crops("focal-position"),
            {
                ".hero": (
                    560,
                    576,
                    "cuts the focal box 40 px on its right, in the art's pixels, showing 80% of it",
                ),
                ".wide": (560, 590, "shows none of the focal box"),
                ".sized": (
                    560,
                    576,
                    "cuts the focal box 40 px on its right, in the art's pixels, showing 80% of it",
                ),
                ".near": (
                    560,
                    561,
                    "cuts the focal box 5 px on its left, in the art's pixels, showing 97% of it",
                ),
                ".over": (
                    560,
                    576,
                    "cuts the focal box 40 px on its right, in the art's pixels, showing 80% of it",
                ),
            },
        )

    def test_art_that_keeps_its_focal_box_passes_at_every_width(self):
        code, stdout, stderr, found, _ = DONE["focal-kept"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(found["ranges"], [])
        self.assertEqual(found["answers"]["vault.focal-crop"], "pass")
        self.assertEqual(
            [f["selector"] for f in found["focal"]], [".hero", ".band", ".edge"]
        )

    def test_art_it_cannot_model_exits_6_naming_each(self):
        code, stdout, stderr, found, _ = DONE["focal-unmeasured"]
        self.assertEqual(code, 6, stdout + stderr)
        self.assertEqual(found["answers"]["vault.focal-crop"], "cannot measure")
        self.assertIn("\nvault.focal-crop: cannot measure\n", stdout)
        got = {
            subject: detail
            for _, _, subject, detail in spans("focal-unmeasured", "unmeasured")
        }
        self.assertEqual(sorted(got), [".gone", ".round", ".swap", ".turned", ".two"])
        self.assertIn("is transformed", got[".turned"])
        self.assertEqual(
            got[".two"], "has 2 background images, so which is the art is not known"
        )
        self.assertEqual(got[".gone"], "is shown at no swept width")
        self.assertEqual(
            got[".round"],
            "repeats its background as round, which rescales or moves the tile",
        )
        self.assertEqual(
            got[".swap"],
            "loads art files of different sizes (800x450 px at 400 px, 1600x900 px at 420 px), so the focal box's pixels name no one file",
        )
        self.assertIn(
            "\n  judge each art not measured by eye, in the screenshots below\n", stdout
        )
        self.assertEqual(spans("focal-unmeasured", "unshown"), [])

    def test_a_selector_matching_nothing_fails(self):
        self.assertEqual(
            self.crops("missing"), {".nowhere": (320, 320, "matches nothing")}
        )

    def test_with_no_focal_the_question_is_not_checked(self):
        _, stdout, _, found, _ = DONE["clean"]
        self.assertIsNone(found["answers"]["vault.focal-crop"])
        self.assertIn("\nvault.focal-crop: not checked, no --focal given\n", stdout)

    def test_a_focal_box_with_no_area_or_a_selector_the_browser_refuses_exits_2(self):
        with tempfile.TemporaryDirectory() as out:
            page = os.path.join(FIXTURES, "clean.html")
            flat = run_it(page, "--out", out, "--focal", ".hero=1,1,0,2")
            bad = run_it(
                page, "--out", out, "--widths", "320-320", "--focal", "[[=1,1,2,2"
            )
        self.assertEqual(flat.returncode, 2, flat.stderr)
        self.assertIn("--focal wants SELECTOR=X,Y,W,H", flat.stderr)
        self.assertEqual(bad.returncode, 2, bad.stderr)
        self.assertIn("--focal '[[' is not a selector", bad.stderr)


def text_spans(name, mode):
    return [(r["kind"], r["subject"]) for r in DONE[name][3]["text"][mode]["ranges"]]


class TextFaults(unittest.TestCase):
    def fault(self, kind, subject, place=None, share=None):
        f = {"kind": kind, "subject": subject, "detail": "d"}
        return f if place is None else {**f, "place": place, "share": share}

    def test_only_what_the_100_percent_page_lacks_is_reported(self):
        base = {
            "faults": [
                self.fault("clip", "a", 1, 0.5),
                self.fault("clip", "b", 2, 0.1),
                self.fault("overlap", "b"),
            ],
            "sizes": [],
        }
        got = {
            "faults": [
                self.fault("clip", "a", 1, 0.53),
                self.fault("clip", "b", 2, 0.4),
                self.fault("clip", "a", 3, 0.2),
                self.fault("reveal", "e", 4, 0.3),
                self.fault("overlap", "b"),
                self.fault("overlap", "c"),
                self.fault("scroll", "d"),
            ],
            "sizes": [],
        }
        found = layout.text_faults(base, got)
        self.assertEqual(
            [(f["kind"], f["subject"]) for f in found],
            [("clip", "b"), ("clip", "a"), ("reveal", "e"), ("overlap", "c")],
        )
        self.assertTrue(all(set(f) == {"kind", "subject", "detail"} for f in found))

    def test_text_short_of_the_factor_by_more_than_rounding_is_listed(self):
        base = {"faults": [], "sizes": [[1, "p.a", 16], [2, "p.b", 16], [3, "p.c", 10]]}
        got = {
            "faults": [],
            "sizes": [[1, "p.a", 31.8], [2, "p.b", 31.6], [4, "p.d", 1]],
        }
        found = layout.text_faults(base, got, grow=2)
        self.assertEqual([f["subject"] for f in found], ["p.b"])
        self.assertIn(
            "grows to 198% (16 to 31.6 px), short of 200%", found[0]["detail"]
        )
        self.assertEqual(layout.text_faults(base, got), [])

    def test_zoom_lays_a_screen_out_narrower_down_to_reflows_floor(self):
        self.assertEqual(layout.zoomed(1280, 633, 2), (640, 316))
        self.assertEqual(layout.zoomed(640, 664, 2), (320, 332))
        self.assertIsNone(layout.zoomed(638, 664, 2))

    def test_readings_fail_nothing(self):
        runs = [{"kind": k} for k in ("grow", "reveal", "clip", "overlap", "cut")]
        self.assertEqual(
            [r["kind"] for r in layout.failing(runs, layout.TEXT_KINDS)],
            ["clip", "overlap", "cut"],
        )


class Table(unittest.TestCase):
    def test_each_mode_reads_its_values(self):
        modes = layout.parse_table(pathlib.Path(layout.TABLE).read_text())
        self.assertEqual(modes["spacing"].id, "vault.text-spacing")
        self.assertEqual(
            modes["spacing"].value,
            {
                "line-height": 1.5,
                "after-paragraph": 2,
                "letter-spacing": 0.12,
                "word-spacing": 0.16,
            },
        )
        self.assertEqual((modes["zoom"].value, modes["size"].value), (2, 2))
        self.assertEqual({modes["zoom"].id, modes["size"].id}, {"vault.fluid-type"})

    def test_the_values_are_the_records(self):
        record = pathlib.Path(
            HERE, "..", "plugin", "skills", "design-critique", "rules", "typography.md"
        ).read_text()
        modes = layout.parse_table(pathlib.Path(layout.TABLE).read_text())
        inputs = re.search(
            r"### vault\.fluid-type\n(?:- .*\n)*?- inputs: (.*)", record
        )[1]
        self.assertIn(
            f"at {modes['zoom'].value * 100:g}% zoom (a viewport of W ÷ {modes['zoom'].value:g} CSS px",
            inputs,
        )
        self.assertEqual(modes["size"].value, 2)
        self.assertIn("the root size doubled", inputs)
        question = re.search(
            r"### vault\.text-spacing\n- applies-when: .*\n- question: (.*)", record
        )[1]
        v = layout.parse_table(pathlib.Path(layout.TABLE).read_text())["spacing"].value
        self.assertIn(
            f"line height set to {v['line-height']:g}, spacing after paragraphs to {v['after-paragraph']:g}, "
            f"letter spacing to {v['letter-spacing']:g} and word spacing to {v['word-spacing']:g} times the font size",
            question,
        )

    def test_a_line_the_probe_cannot_run_is_refused(self):
        for bad in (
            "vault.x | spacing | line-height 1.5",
            "vault.x | stretch | 2",
            "vault.x | zoom",
            "vault.x | zoom | twice",
            "vault.x | zoom | 1..2",
            "vault.x | size | 0",
            "vault.x | zoom | 2\nvault.y | zoom | 3",
        ):
            with self.assertRaises(layout.TableError, msg=bad):
                layout.parse_table(bad)

    def test_a_bad_or_short_table_exits_2_before_any_browser(self):
        with tempfile.TemporaryDirectory() as out:
            short = pathlib.Path(out, "short.table")
            short.write_text("vault.fluid-type | zoom | 2\n")
            for table, said in (
                (short, "no spacing line"),
                (pathlib.Path(out, "none"), "cannot read"),
            ):
                r = run_it(
                    os.path.join(FIXTURES, "clean.html"),
                    "--out",
                    out,
                    "--text",
                    "spacing",
                    "--table",
                    table,
                )
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn(said, r.stderr)


class TextModes(unittest.TestCase):
    def test_the_fault_page_names_every_plant_and_fails_text_spacing_305(self):
        code, stdout, stderr, found, _ = DONE["spacing-fault"]
        self.assertEqual(code, 1, stdout + stderr)
        page = pathlib.Path(FIXTURES, "text-spacing-fault.html").read_text()
        self.assertEqual(found["answers"]["vault.text-spacing"], "fail")
        self.assertIn("\nvault.text-spacing: fail\n", stdout)
        record = {"reveal": "vault.text-spacing-reveal"}
        self.assertEqual(
            sorted(
                (record.get(k, "vault.text-spacing"), s)
                for k, s in text_spans("spacing-fault", "spacing")
            ),
            [
                ("vault.text-spacing", "div.card:nth-of-type(1) > p:nth-of-type(2)"),
                ("vault.text-spacing", "div.line:nth-of-type(2)"),
                ("vault.text-spacing", "div.words:nth-of-type(3)"),
                (
                    "vault.text-spacing",
                    "div:nth-of-type(4) > h2.head and div:nth-of-type(4) > p.after",
                ),
                ("vault.text-spacing", "section:nth-of-type(1) > span.tag"),
                ("vault.text-spacing-reveal", "div:nth-of-type(5) > a.more"),
            ],
        )
        self.assertEqual(
            sorted(re.findall(r'data-record="([^"]+)"', page)),
            ["vault.text-spacing"] * 5 + ["vault.text-spacing-reveal"],
        )
        self.assertIn("vault.text-spacing-reveal's look critics judge", stdout)
        self.assertEqual(found["answers"]["vault.reflow"], "pass")
        for mode in ("zoom", "size"):
            planted = sorted(
                f"section:nth-of-type({n}) > p.{cls}"
                for n, (cls, modes) in enumerate(
                    re.findall(r'<section><p class="(\w+)" data-probe="([^"]+)"', page),
                    2,
                )
                if mode in modes.split()
            )
            self.assertEqual(
                sorted(s for k, s in text_spans("spacing-fault", mode) if k == "grow"),
                planted,
                mode,
            )
            self.assertEqual(
                [k for k, _ in text_spans("spacing-fault", mode)],
                ["grow"] * len(planted),
            )

    def test_the_spacing_clip_is_measured_past_the_texts_own_box(self):
        details = [
            r["detail"] for r in DONE["spacing-fault"][3]["text"]["spacing"]["ranges"]
        ]
        self.assertTrue(
            any(
                re.search(
                    r"past the edge of div\.card:nth-of-type\(1\), which hides its overflow$",
                    d,
                )
                for d in details
            )
        )
        self.assertTrue(
            any(
                re.search(r"^has 1\d px of its text hidden past its own edge", d)
                for d in details
            )
        )

    def test_zoom_skips_screens_under_its_floor(self):
        widths = [
            w["width"] for w in DONE["spacing-fault"][3]["text"]["zoom"]["widths"]
        ]
        self.assertEqual(widths, [660, 700])
        self.assertEqual(
            [
                (r["from"], r["to"])
                for r in DONE["spacing-fault"][3]["text"]["zoom"]["ranges"]
            ],
            [(660, 700)],
        )

    def test_the_clean_page_reports_nothing(self):
        code, stdout, stderr, found, _ = DONE["spacing-clean"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(found["answers"]["vault.text-spacing"], "pass")
        self.assertEqual(found["answers"]["vault.reflow"], "pass")
        self.assertEqual(
            {m: v["ranges"] for m, v in found["text"].items()},
            {"spacing": [], "zoom": [], "size": []},
        )

    def test_text_that_only_grows_less_fails_nothing(self):
        code, stdout, stderr, found, _ = DONE["size-only"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual({k for k, _ in text_spans("size-only", "size")}, {"grow"})
        self.assertIsNone(found["answers"]["vault.text-spacing"])

    def test_the_values_come_from_the_table(self):
        code, stdout, stderr, found, _ = DONE["spacing-table"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(
            {m: v["ranges"] for m, v in found["text"].items()},
            {"spacing": [], "zoom": [], "size": []},
        )
        self.assertIn("at 100% browser zoom", stdout)
        self.assertEqual(found["text"]["size"]["default_sizes"], [16, 13])
        self.assertEqual(
            DONE["spacing-fault"][3]["text"]["size"]["default_sizes"], [32, 26]
        )

    def test_a_run_without_text_leaves_text_spacing_unchecked(self):
        _, stdout, _, found, _ = DONE["clean"]
        self.assertIsNone(found["answers"]["vault.text-spacing"])
        self.assertEqual(found["text"], {})
        self.assertIn(
            "\nvault.text-spacing: not checked, no --text spacing given\n", stdout
        )


records = layout.records


def record_modes():
    out = {}
    for m in layout.parse_table(pathlib.Path(TIER01).read_text()).values():
        if m.name in records.CHECKS:
            out.setdefault(m.id, []).append(m.name)
    return out


class RecordUnits(unittest.TestCase):
    def test_each_value_is_read_by_its_checks_shape(self):
        self.assertEqual(
            records.parse_value(
                "line-length",
                "body 45-75, columns 40-50, large 75, short 80 to 3 lines",
            ),
            {
                "body_lo": 45,
                "body_hi": 75,
                "columns_lo": 40,
                "columns_hi": 50,
                "large": 75,
                "short": 80,
                "short_lines": 3,
            },
        )
        self.assertEqual(
            records.parse_value("panes", "1 under 840 or under 480 tall, else 2"),
            {"few": 1, "wide": 840, "tall": 480, "most": 2},
        )
        self.assertEqual(records.parse_value("seams", "scales 1.25, 1.5"), [1.25, 1.5])
        self.assertIsNone(records.parse_value("fold", "none"))
        for mode, bad in (
            ("fold", "1"),
            ("nav-place", "under"),
            ("card-media", "25px"),
        ):
            with self.assertRaises(ValueError, msg=bad):
                records.parse_value(mode, bad)

    def test_every_record_the_live_table_checks_is_answered_by_this_script(self):
        rules = "".join(
            f.read_text()
            for f in pathlib.Path(
                HERE, "..", "plugin", "skills", "design-critique", "rules"
            ).glob("*.md")
        )
        for m in layout.parse_table(pathlib.Path(layout.TABLE).read_text()).values():
            if m.name not in records.CHECKS:
                continue
            with self.subTest(m.id):
                record = re.search(rf"### {re.escape(m.id)}\n((?:- .*\n)*)", rules)[1]
                self.assertIn("- answered-by: script\n", record)
                self.assertRegex(record, r"- script: check-layout\.py .*--records")

    def test_each_record_lines_numbers_are_its_records(self):
        rules = "".join(
            f.read_text()
            for f in pathlib.Path(
                HERE, "..", "plugin", "skills", "design-critique", "rules"
            ).glob("*.md")
        )
        words = {1: "one", 2: "two", 3: "three", 4: "four"}
        for line in pathlib.Path(layout.TABLE).read_text().splitlines():
            fields = [f.strip() for f in line.split("|")]
            if len(fields) != 3 or fields[1] not in records.CHECKS:
                continue

            def text(rid):
                return re.search(rf"### {re.escape(rid)}\n((?:- .*\n)*)", rules)[1]

            record = text(fields[0])
            applies = re.search(r"- applies-when: (.*)", record)[1]
            record += "".join(text(r) for r in re.findall(r"vault\.[a-z-]+", applies))
            for n in map(float, re.findall(r"\d+(?:\.\d+)?", fields[2])):
                said = any(
                    re.search(rf"(?<![\d.]){re.escape(f'{x:g}')}(?![\d])", record)
                    for x in (n, n * 100)
                ) or any(
                    w in record
                    for w in (words.get(n), "twice" if n == 2 else None)
                    if w
                )
                self.assertTrue(said, f"{fields[0]}: {n:g}")

    def test_a_record_line_the_check_cannot_read_or_a_second_one_is_refused(self):
        for bad in (
            "vault.x | nav-place | under wide",
            "vault.x | fold | none\nvault.y | fold | none",
        ):
            with self.assertRaises(layout.TableError, msg=bad):
                layout.parse_table(bad)

    def test_a_check_lacking_a_part_or_a_brief_fact_says_which(self):
        self.assertEqual(
            records.missing("card-media", {}, {}),
            "no card part declared, by selector or null (--parts)",
        )
        self.assertEqual(records.missing("nav-place", {}, {}), "no --brief kind= given")
        self.assertIsNone(records.missing("card-media", {"card": ".card"}, {}))

    def test_each_record_takes_fail_then_not_judged_then_pass_then_no_match_311(self):
        mode = layout.Mode
        lines = {
            "fold": mode("vault.a", "fold", None),
            "seams": mode("vault.a", "seams", None),
            "card-media": mode("vault.b", "card-media", None),
            "row-wrap": mode("vault.c", "row-wrap", None),
            "rtl-order": mode("vault.d", "rtl-order", None),
        }
        self.assertEqual(
            records.answers(
                lines,
                {"seams": [{}]},
                {"card-media", "row-wrap", "fold"},
                {"card-media": "no card part"},
            ),
            {
                "vault.a": "fail",
                "vault.b": "not judged",
                "vault.c": "pass",
                "vault.d": "no match",
            },
        )

    def test_each_line_is_judged_by_its_blocks_role(self):
        modes = layout.parse_table(pathlib.Path(layout.TABLE).read_text())
        v = modes["line-length"].value

        def block(n, size, length, *, full=True, at=0):
            return {
                "block": f"p{n}",
                "size": size,
                "at": at,
                "lines": [{"text": "x" * length, "full": full}] * n,
            }

        blocks = [
            block(6, 16, 60),
            block(6, 16, 44),
            block(6, 16, 44),
            block(6, 16, 44),
            block(4, 32, 76),
            block(3, 16, 81),
            block(6, 16, 30, full=False),
            block(5, 16, 45),
        ]
        facts = [
            {"columns": c, "fills": f}
            for c, f in ((0, 0), (0, 0), (1, 0), (0, 1), (0, 0), (0, 0), (0, 0), (0, 0))
        ]
        self.assertEqual(
            [
                (f["subject"], f["detail"])
                for f in records.line_faults(blocks, facts, v)
            ],
            [
                ("p6", "sets lines of 44 characters as body text, which wants 45–75"),
                (
                    "p4",
                    "sets lines of 76 characters as large text, which wants 75 or fewer",
                ),
                (
                    "p3",
                    "sets lines of 81 characters as a short passage, which wants 80 or fewer",
                ),
            ],
        )

    def test_a_card_set_beside_anywhere_must_stack_under_its_threshold_and_sit_beside_from_it(
        self,
    ):
        def card(at, em, beside):
            return {"at": at, "em": em, "beside": beside, "label": f"card {at}"}

        found = [
            (390, [card(1, 20, True), card(2, 20, False)]),
            (700, [card(1, 30, False), card(2, 30, False)]),
            (1010, [card(1, 30, True), card(2, 30, False)]),
        ]
        self.assertEqual(
            [
                (w, [f["subject"] for f in fs])
                for w, fs in records.card_media_faults(found, 25)
            ],
            [(390, ["card 1"]), (700, ["card 1"]), (1010, [])],
        )

    def test_the_mark_alone_is_a_fault_only_wider_than_the_full_logo_shows(self):
        full = {"variant": "a", "aspect": 4, "label": "a.logo"}
        mark = {"variant": "b", "aspect": 1, "label": "a.logo"}
        self.assertEqual(
            [
                (w, bool(fs))
                for w, fs in records.logo_faults(
                    [(390, mark), (700, full), (1010, mark), (1320, None)]
                )
            ],
            [(390, False), (700, False), (1010, True), (1320, False)],
        )
        self.assertEqual(records.logo_faults([(390, None)]), [(390, [])])

    def test_fluid_text_must_reach_the_factor_at_zoom_and_move_with_the_text_size(self):
        v = {"zoom": 5, "grow": 2}
        base = {1: ["h1", 20], 2: ["p", 20], 3: ["h2", 20]}
        zoomed = {1: ["h1", 40], 2: ["p", 39], 3: ["h2", 40]}
        sized = {1: ["h1", 30], 2: ["p", 30], 3: ["h2", 20]}
        self.assertEqual(
            [
                (f["subject"], f["detail"])
                for f in records.fluid_faults(
                    base, zoomed, sized, v, slack=layout.GROW_SLACK
                )
            ],
            [
                ("p", "reaches 195% of its 20 px at 500% zoom, short of 200%"),
                (
                    "h2",
                    "stays 20 px with the default text size at 200%: its bounds are not in rem or em",
                ),
            ],
        )

    def test_a_tab_panel_must_show_with_a_link_to_it(self):
        self.assertEqual(
            [
                f["detail"]
                for f in records.tab_faults(
                    [
                        {"id": "a", "shown": False, "linked": True},
                        {"id": "b", "shown": True, "linked": False},
                        {"id": "c", "shown": True, "linked": True},
                    ],
                    False,
                )
            ],
            [
                "is hidden at phone width, with script off, not shown as a section",
                "has no contents link to it, with script off",
            ],
        )


def plants(fixture):
    planted = {}

    class Plants(html.parser.HTMLParser):
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            for record in a.get("data-record", "").split():
                planted.setdefault(record, []).append(a["id"])

    Plants().feed(pathlib.Path(FIXTURES, fixture).read_text())
    return planted


class OneRun(unittest.TestCase):
    def test_one_run_with_every_option_carries_what_three_runs_carry_846(self):
        apart = [
            DONE[name][3] for name in ("apart-plain", "records-fault", "apart-spacing")
        ]
        one = DONE["one-run"][3]
        for question, answer in one["answers"].items():
            given = {a["answers"][question] for a in apart} - {None}
            self.assertEqual(given or {None}, {answer}, question)

        def as_set(found):
            return {json.dumps(r, sort_keys=True) for r in found["ranges"]}

        self.assertEqual(as_set(one), set().union(*map(as_set, apart)))
        self.assertEqual(one["records"], apart[1]["records"])
        self.assertEqual(one["text"], apart[2]["text"])
        self.assertEqual(
            (one["cta"], one["focal"], one["widths"]),
            (apart[0]["cta"], apart[0]["focal"], apart[0]["widths"]),
        )
        self.assertTrue(one["records"] and one["text"]["spacing"] and one["cta"])


class Records(unittest.TestCase):
    def assert_each_plant_fails(self, run, planted):
        code, stdout, stderr, found, _ = DONE[run]
        self.assertEqual(code, 1, stdout + stderr)
        modes = record_modes()
        got = found["records"]
        for record, ids in planted.items():
            self.assertEqual(got["answers"][record], "fail", record)
            for plant in ids:
                self.assertTrue(
                    any(
                        r["kind"] in modes[record] and f"#{plant}" in r["subject"]
                        for r in got["ranges"]
                    ),
                    f"{record} names no fault on #{plant}",
                )
            self.assertIn(f"\n{record}: fail\n", stdout)
        return got

    def test_the_fault_page_fails_every_record_on_its_plant(self):
        planted = plants("tier01-fault.html")
        self.assertEqual(sorted(planted), sorted(record_modes()))
        got = self.assert_each_plant_fails("records-fault", planted)
        self.assertEqual(got["answers"], {r: "fail" for r in record_modes()})
        self.assertEqual(
            [(r["from"], r["to"]) for r in got["ranges"] if r["kind"] == "visible-nav"],
            [(390, 390)],
        )

    def test_a_table_wrapping_beside_a_block_fails_the_width_record(self):
        got = self.assert_each_plant_fails(
            "table-wrap-fault", {"vault.table-width": ["plant-squeezed"]}
        )
        faults = [r for r in got["ranges"] if r["kind"] == "table-width"]
        self.assertEqual(len(faults), 1, faults)
        self.assertRegex(
            faults[0]["detail"],
            r"^wraps \d+ cells, its rows \d+–\d+ px tall, beside .+, though they need"
            r" \d+ px on one line and the page has \d+ px$",
        )

    def test_a_wrap_with_no_room_to_win_passes_the_width_record(self):
        code, stdout, stderr, found, _ = DONE["table-wrap-passes"]
        self.assertEqual(code, 0, stdout + stderr)
        self.assertEqual(found["records"]["answers"]["vault.table-width"], "pass")

    def test_the_gaps_page_fails_each_widened_check_on_its_plant(self):
        got = self.assert_each_plant_fails("records-gaps", plants("tier01-gaps.html"))
        self.assertEqual(got["answers"]["vault.false-floor"], "pass")
        self.assertEqual(
            [
                (r["from"], r["to"], r["detail"])
                for r in got["ranges"]
                if r["kind"] == "card-columns"
            ],
            [
                (390, 390, "sets its cards 2 across under 600 px, not in one column"),
                (
                    1010,
                    1400,
                    "sets its cards 2 across where 3 fit at their 15em minimum of 240 px",
                ),
            ],
        )
        self.assertIn(
            (390, "the 304 px an empty state's text takes in a container under 464 px"),
            [
                (r["from"], r["detail"].split("past ")[-1])
                for r in got["ranges"]
                if r["kind"] == "empty-width"
            ],
        )

    def assert_answers(self, run, answers):
        code, stdout, stderr, found, _ = DONE[run]
        self.assertEqual(code, 0, stdout + stderr)
        for record, answer in answers.items():
            self.assertEqual(found["records"]["answers"][record], answer, record)
            self.assertIn(f"\n{record}: {answer}\n", stdout)

    def test_a_label_hidden_for_a_screen_reader_is_in_no_pair_or_row_896(self):
        self.assert_answers(
            "hidden-labels",
            {"vault.label-value-stack": "no match", "vault.row-wrap": "no match"},
        )

    def test_a_label_a_reader_sees_cut_off_fails_out_of_a_hidden_box_too_896(self):
        planted = plants("cut-labels.html")
        self.assertEqual({len(rows) for rows in planted.values()}, {4})
        self.assert_each_plant_fails("cut-labels", planted)

    def test_an_item_hidden_for_a_screen_reader_is_not_behind_a_menu_896(self):
        self.assert_answers(
            "hidden-items",
            {
                "vault.breadcrumb-narrow": "pass",
                "vault.nav-by-width": "pass",
                "vault.nav-wide": "pass",
                "vault.side-pane": "no match",
                "vault.visible-nav": "pass",
            },
        )

    def test_a_footer_band_is_as_wide_with_a_heading_hidden_for_a_screen_reader_896(
        self,
    ):
        self.assert_answers("hidden-headings", {"vault.content-width": "pass"})

    def test_an_item_shut_away_from_every_reader_is_behind_a_menu_896(self):
        for run in ("shut-items", "shut-by-clip"):
            self.assert_each_plant_fails(run, plants(f"{run}.html"))

    def test_a_main_element_laid_as_the_grid_has_its_children_held_to_its_lines(self):
        got = self.assert_each_plant_fails("main-grid", plants("tier01-main-grid.html"))
        self.assertIn(
            (
                "section#f-grid-lines",
                "runs 362 px–488 px across, off the column lines of main's grid",
            ),
            [
                (r["subject"], r["detail"])
                for r in got["ranges"]
                if r["kind"] == "grid-lines"
            ],
        )
        self.assertEqual(
            [r for r in got["ranges"] if r["kind"] == "text-edge"], [], got["ranges"]
        )

    def test_a_reading_page_passes_wider_than_its_cap_only_with_its_text_in_two_thirds(
        self,
    ):
        def width(name):
            return [
                r["subject"]
                for r in DONE[name][3]["records"]["ranges"]
                if r["kind"] == "content-width"
            ]

        self.assertEqual(width("reading-column"), [])
        self.assertEqual(width("reading-wide"), ["main > img"])

    def width_faults(self, run, answer):
        code, stdout, stderr, found, _ = DONE[run]
        self.assertEqual(code, 1 if answer == "fail" else 0, stdout + stderr)
        self.assertEqual(found["records"]["answers"]["vault.content-width"], answer)
        return [
            (r["subject"], r["detail"].split(",")[0])
            for r in found["records"]["ranges"]
            if r["kind"] == "content-width"
        ]

    def test_a_long_page_of_like_items_in_a_narrow_column_fails_whatever_its_role_774(
        self,
    ):
        items = " with its list or repeated blocks"
        for run, faults in {
            "fill-routine-reading": [("ol#moves", f"fills 704 px{items}")],
            "fill-routine-default": [("div.wrap", "caps the main content at 704 px")],
            "fill-narrow-list-reading": [("ul#steps", f"fills 504 px{items}")],
            "fill-narrow-list-default": [("ul#steps", f"fills 504 px{items}")],
            "fill-posts-reading": [("main#posts", f"fills 704 px{items}")],
            "fill-shell-reading": [("ul#steps", f"fills 480 px{items}")],
        }.items():
            with self.subTest(run):
                self.assertEqual(self.width_faults(run, "fail"), faults)

    def test_like_items_that_fill_the_width_pass_with_their_line_length_774(self):
        for run in (
            "fill-columns-reading",
            "fill-columns-default",
            "fill-index-reading",
            "fill-index-default",
            "fill-pane-reading",
            "fill-pane-default",
            "fill-gutters-reading",
            "fill-gutters-default",
        ):
            with self.subTest(run):
                self.assertEqual(self.width_faults(run, "pass"), [])
                self.assertEqual(
                    DONE[run][3]["records"]["answers"]["vault.line-length"], "pass"
                )

    def test_controls_and_boxed_items_count_toward_the_filled_width_774(self):
        for run in ("fill-settings-default", "fill-questions-default"):
            with self.subTest(run):
                self.assertEqual(self.width_faults(run, "pass"), [])

    def test_prose_a_table_one_screen_a_canvas_and_a_narrow_window_owe_no_filled_width_774(
        self,
    ):
        for run, answer in {
            "fill-article-reading": "pass",
            "fill-blocks-reading": "pass",
            "fill-essay-reading": "pass",
            "fill-table-reading": "pass",
            "fill-one-screen-reading": "pass",
            "fill-routine-canvas": "no match",
            "fill-narrow-window": "no match",
        }.items():
            with self.subTest(run):
                self.assertEqual(self.width_faults(run, answer), [])

    def test_the_narrow_checks_read_a_partial_sweeps_narrowest_width_or_say_they_cannot(
        self,
    ):
        got = DONE["records-narrow"][3]["records"]
        for kind in ("tabs-narrow", "popover-sheet"):
            self.assertEqual(
                {(r["from"], r["to"]) for r in got["ranges"] if r["kind"] == kind},
                {(400, 400)},
                kind,
            )
        got = DONE["records-wide"][3]["records"]
        for record in ("vault.tabs-narrow", "vault.popover-sheet"):
            self.assertEqual(got["answers"][record], "not judged", record)
        self.assertEqual(
            got["not_judged"]["vault.tabs-narrow"],
            "the sweep holds no width under 600 px",
        )

    def test_a_style_sheet_from_another_origin_leaves_its_readers_not_judged(self):
        with tempfile.TemporaryDirectory() as out:
            pathlib.Path(out, "x.css").write_text("p { color: #333; }\n")
            with localhost.served(directory=out) as origin:
                page = pathlib.Path(out, "page.html")
                page.write_text(
                    pathlib.Path(FIXTURES, "tier01-clean.html")
                    .read_text()
                    .replace(
                        "</head>",
                        f'<link rel="stylesheet" href="{origin}/x.css">\n</head>',
                    )
                )
                r = run_it(page, "--out", out, "--widths", "390-390", "--records")
            found = child.output_json(r, pathlib.Path(out, "layout.json"))
        for record in ("vault.fluid-zoom", "vault.bottom-safe-area"):
            self.assertEqual(
                found["records"]["answers"][record], "not judged", r.stdout
            )
            self.assertEqual(found["records"]["not_judged"][record], layout.UNREAD)

    def test_a_menu_another_one_takes_away_leaves_the_sheet_record_not_judged_868(self):
        menus = pathlib.Path(HERE, "fixtures", "drivers", "overlay-redrawn.html")
        with tempfile.TemporaryDirectory() as out:
            r = run_it(
                f"{menus.resolve().as_uri()}?once=other",
                *("--out", out, "--widths", "390-390", "--records"),
            )
            found = child.output_json(r, pathlib.Path(out, "layout.json"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(
            found["records"]["not_judged"]["vault.popover-sheet"],
            'button#edit-trigger "Edit" is no longer on the page',
        )

    def test_the_clean_page_passes_every_record_with_no_fault(self):
        code, stdout, stderr, found, _ = DONE["records-clean"]
        self.assertEqual(code, 0, stdout + stderr)
        got = found["records"]
        self.assertEqual(got["ranges"], [], stdout + stderr)
        self.assertEqual(got["answers"], {r: "pass" for r in record_modes()})

    def test_pages_built_as_sites_and_apps_are_faulted_only_where_they_break_a_record(
        self,
    ):
        for name, kinds in (
            ("records-site", {"line-length", "footer-narrow"}),
            ("records-app", {"safe-bottom", "short-viewport", "safe-area"}),
            ("records-overlay", set()),
        ):
            got = DONE[name][3]["records"]
            self.assertEqual(
                {r["kind"] for r in got["ranges"]}, kinds, (name, got["ranges"])
            )
        self.assertEqual(
            DONE["records-overlay"][3]["records"]["answers"]["vault.footer-narrow"],
            "pass",
        )

    def faults_of(self, run, kind):
        code, stdout, stderr, found, _ = DONE[run]
        faults = [
            (r["from"], r["to"], r["subject"], r["detail"])
            for r in found["records"]["ranges"]
            if r["kind"] == kind
        ]
        self.assertEqual(code, 1 if found["records"]["ranges"] else 0, stdout + stderr)
        return faults

    def test_an_apps_navigation_passes_in_the_box_that_is_its_rail_or_bar_867(self):
        for run in (
            "header-rail-app",
            "nav-fixed",
            "nav-long-rail",
            "nav-collapsed-rail",
            "nav-over-map",
        ):
            for kind in ("nav-place", "panes"):
                self.assertEqual(self.faults_of(run, kind), [], run)
        self.assertEqual(self.faults_of("nav-no-main-rail", "nav-place"), [])

    def test_a_header_that_is_no_apps_rail_or_bar_must_span_the_top_867(self):
        fault = "does not span the top above the panes"
        for run, header in (
            ("header-rail-site", "div.shell > header"),
            ("header-rail-bare", "div.shell > header"),
            ("header-overlap", "header"),
            ("nav-beside-header", "div.shell > header"),
        ):
            self.assertEqual(
                self.faults_of(run, "panes"), [(320, 2560, header, fault)], run
            )

    def test_a_box_that_is_no_rail_or_bar_does_not_place_its_navigation_867(self):
        for run, subject, at, first, last in (
            ("nav-inset", "div.first > nav", "200 px, 0 px", 320, 2560),
            ("nav-no-main", "div.page > nav", "20 px, 20 px", 320, 2560),
            ("nav-no-main-short", "div.page > nav", "20 px, 20 px", 560, 560),
            (
                "nav-content-column",
                "div.app > div.column:nth-of-type(1) > nav",
                "0 px, 56 px",
                320,
                2560,
            ),
            ("nav-closed-sidebar", "aside > div.inner > nav", "8 px, 8 px", 320, 2560),
            ("nav-main-column", "main > div.column > nav", "0 px, 60 px", 320, 2560),
            ("nav-bottom-sheet", "div.sheet > nav", "8 px, 372 px", 320, 2560),
            ("nav-list-pane", "div.shell > div.list > nav", "8 px, 8 px", 320, 2560),
            ("nav-shell-below", "div.shell > nav", "0 px, 464 px", 320, 2560),
            ("nav-escaped", "div.shell > header > nav", "220 px, 0 px", 320, 2560),
            ("nav-escaped-left", "div.shell > header > nav", "40 px, 0 px", 320, 2560),
        ):
            self.assertEqual(
                self.faults_of(run, "nav-place"),
                [(first, last, subject, NOT_IN_BAR.format(at))],
                run,
            )

    def test_a_menu_button_in_a_rail_or_bar_is_not_the_navigation_867(self):
        self.assertEqual(
            self.faults_of("nav-menu-in-rail", "nav-place"),
            [
                (
                    320,
                    2560,
                    "div.shell > header > button",
                    NOT_IN_BAR.format("8 px, 624 px"),
                )
            ],
        )

    def test_a_footers_bottom_bar_is_judged_where_it_becomes_a_row_890(self):
        got = [f[:3] for f in self.faults_of("nav-bar-then-row", "nav-place")]
        self.assertEqual(got, [(640, 2560, "footer > nav")])

    def test_a_list_of_links_with_running_text_is_no_nav_strip_867(self):
        for run in ("nav-footer-list", "nav-card-strip"):
            self.assertEqual(self.faults_of(run, "nav-strip"), [], run)
            answers = DONE[run][3]["records"]["answers"]
            self.assertEqual(answers["vault.nav-strip"], "no match", run)

    def test_a_wrapping_link_row_fails_nav_strip_with_or_without_counts_867(self):
        self.assertEqual(
            [f[2:] for f in self.faults_of("nav-rows", "nav-strip")],
            [
                ("nav#card", "spills its 5 links onto 2 rows"),
                ("nav#count", "spills its 12 links onto 3 rows"),
                ("nav#plain", "spills its 5 links onto 2 rows"),
            ],
        )

    def test_side_by_side_columns_each_keep_their_own_text_edge(self):  # #508
        for name in ("columns-clean", "columns-beside"):
            clean = DONE[name][3]["records"]
            self.assertEqual(clean["answers"]["vault.alignment-lines"], "pass", name)
            self.assertEqual(
                [r for r in clean["ranges"] if r["kind"] == "text-edge"],
                [],
                (name, clean["ranges"]),
            )
        fault = DONE["columns-fault"][3]["records"]
        self.assertEqual(fault["answers"]["vault.alignment-lines"], "fail")
        self.assertEqual(
            {r["subject"] for r in fault["ranges"] if r["kind"] == "text-edge"},
            {"section#f-column-edge", "section#f-column-box"},
            fault["ranges"],
        )

    def test_text_in_a_visible_box_keeps_the_line_by_either_edge_905(self):
        for name in ("cards-clean", "panels-clean"):
            self.assertEqual(self.faults_of(name, "text-edge"), [], name)
            answers = DONE[name][3]["records"]["answers"]
            self.assertEqual(answers["vault.alignment-lines"], "pass", name)

    def test_text_and_box_both_off_the_line_or_no_visible_box_fails_905(self):
        for name, want in (
            (
                "cards-fault",
                [
                    ("section#f-band", OFF_LINE.format(64, 32)),
                    (
                        "section#f-card-off",
                        OFF_LINE.format("96 px and the box around it at 64", 32),
                    ),
                    ("section#f-clear-border", OFF_LINE.format(65, 32)),
                    ("section#f-clear-oklch", OFF_LINE.format(65, 32)),
                    ("section#f-clear-shadow", OFF_LINE.format(64, 32)),
                    ("section#f-rule-above", OFF_LINE.format(64, 32)),
                    ("section#f-same-fill", OFF_LINE.format(64, 32)),
                    ("section#f-same-shadow", OFF_LINE.format(64, 32)),
                    ("section#f-shadow-above", OFF_LINE.format(64, 32)),
                    ("section#f-shadow-none", OFF_LINE.format(64, 32)),
                    ("section#f-shadow-right", OFF_LINE.format(64, 32)),
                ],
            ),
            (
                "panels-fault",
                [
                    (
                        "section#f-panel",
                        OFF_LINE.format("96 px and the box around it at 32", 64),
                    ),
                    ("section#f-same-as-page", OFF_LINE.format(96, 64)),
                ],
            ),
            ("bleed-fault", [("section#f-bleed", OFF_LINE.format(64, 32))]),
        ):
            got = sorted({f[2:] for f in self.faults_of(name, "text-edge")})
            self.assertEqual(got, want, name)

    def test_a_boxs_left_edge_is_read_from_the_rendered_page_937(self):
        for name, want in (
            ("grounds-clean", []),
            ("shell-clean", []),
            ("screen-clean", []),
            (
                "grounds-fault",
                [
                    (f"section#f-{at}", OFF_LINE.format(64, 32))
                    for at in (
                        "faint",
                        "full-bleed",
                        "glow",
                        "ruled",
                        "spread",
                        "striped",
                        "tick-glow",
                        "ticked",
                    )
                ],
            ),
            (
                "paper-fault",
                [
                    (
                        "section#f-drawer",
                        OFF_LINE.format("3016 px and the box around it at 3000", 48),
                    ),
                    ("section#f-sheet", OFF_LINE.format(80, 48)),
                ],
            ),
        ):
            got = sorted({f[2:] for f in self.faults_of(name, "text-edge")})
            self.assertEqual(got, want, name)
            answer = DONE[name][3]["records"]["answers"]["vault.alignment-lines"]
            self.assertEqual(answer, "fail" if want else "pass", name)

    def test_the_shared_line_is_the_one_most_sections_start_on_937(self):
        got = sorted({f[2:] for f in self.faults_of("lines-fault", "text-edge")})
        self.assertEqual(
            got,
            [
                ("section#f-off", OFF_LINE.format(48, 32)),
                (
                    "section#f-off-card",
                    OFF_LINE.format("88 px and the box around it at 56", 32),
                ),
                ("section#f-off-filled", OFF_LINE.format(48, 32)),
            ],
        )

    def test_text_within_a_pixel_keeps_the_line_whatever_boxes_share_937(self):
        def column(*texts):
            sections = [
                {"subject": f"s{n}", "text": text, "boxes": [[n, 16]] if n else []}
                for n, text in enumerate(texts)
            ]
            return [{"whose": "the page's other sections", "sections": sections}]

        records = layout.records
        near, apart = column(33, 32, 32, 32), column(34, 32, 32, 32)
        self.assertEqual(records.text_edge_faults(near, {1, 2, 3}), [])
        for visible, line in (({1, 2, 3}, 16), (set(), 32)):
            self.assertEqual(
                [f["detail"] for f in records.text_edge_faults(apart, visible)],
                [OFF_LINE.format(34, line)],
            )

    def test_reading_the_edges_leaves_the_page_as_it_was_937(self):
        url = pathlib.Path(FIXTURES, "tier01-shell-clean.html").as_uri() + "#/inbox"
        with tempfile.TemporaryDirectory() as out:
            r = run_it(
                *(url, "--out", out, "--widths", "700-1320", "--step", "310"),
                *("--cta", ".book", "--records"),
            )
            with open(os.path.join(out, "layout.json"), encoding="utf8") as fh:
                found = json.load(fh)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual([x for x in found["ranges"] if x["kind"] == "cta"], [])
        faults = [x for x in found["records"]["ranges"] if x["kind"] == "text-edge"]
        self.assertEqual(faults, [])

    def test_a_card_passes_over_a_band_image_that_comes_late_and_fails_where_none_comes_937(
        self,
    ):
        class LatePicture(localhost.QuietFiles):
            def do_GET(self):  # noqa: N802 - the name http.server calls
                if self.path.endswith(".svg"):
                    time.sleep(LATE_S)
                super().do_GET()

        def subjects(served, out):
            with localhost.served(LatePicture, directory=served) as origin:
                r = run_it(
                    *(f"{origin}/tier01-late-clean.html", "--out", out),
                    *("--widths", "700-700", "--records"),
                )
            self.assertEqual(r.returncode, 1, r.stderr)
            with open(os.path.join(out, "layout.json"), encoding="utf8") as fh:
                ranges = json.load(fh)["records"]["ranges"]
            return [x["subject"] for x in ranges if x["kind"] == "text-edge"]

        band = "main > section.band:nth-of-type({})"
        with (
            tempfile.TemporaryDirectory() as served,
            tempfile.TemporaryDirectory() as out,
        ):
            shutil.copy(os.path.join(FIXTURES, "tier01-late-clean.html"), served)
            self.assertEqual(
                sorted(subjects(served, out)), [band.format(3), band.format(5)]
            )
            pathlib.Path(served, "band.svg").write_text(
                "<svg xmlns='http://www.w3.org/2000/svg' width='8' height='8'><path fill='#446' d='M0 0h8v8H0z'/></svg>"
            )
            self.assertEqual(subjects(served, out), [])

    def test_a_record_table_missing_a_line_its_checks_read_exits_2(self):
        width = "vault.content-width | content-width | reading 864 or text in 2/3, default 1020-1300\n"
        phone = "vault.content-columns | phone-width | under 600\n"
        for lines, lacks in (
            ("vault.false-floor | fold | none\n", "no phone-width line"),
            (width + phone, "no line-length line"),
        ):
            with self.subTest(lacks), tempfile.TemporaryDirectory() as out:
                table = pathlib.Path(out, "t.table")
                table.write_text(lines)
                r = run_it(
                    os.path.join(FIXTURES, "tier01-clean.html"),
                    "--out",
                    out,
                    "--records",
                    "--table",
                    table,
                )
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn(lacks, r.stderr)

    def test_a_part_declared_null_is_no_match_where_a_bare_run_is_not_judged_1001(self):
        parts = ("card", "empty-state", "category-tile", "logo")
        with tempfile.TemporaryDirectory() as out:
            declared = pathlib.Path(out, "parts.json")
            declared.write_text(json.dumps({"declared": dict.fromkeys(parts)}))
            r = run_it(
                os.path.join(FIXTURES, "tier01-clean.html"),
                *("--out", out, *PHONE, "--table", TIER01, "--parts", declared),
            )
            got = json.loads(pathlib.Path(out, "layout.json").read_text())["records"]
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for record in ("card-alignment", "card-media-stack", "logo-version"):
            self.assertEqual(got["answers"][f"vault.{record}"], "no match", record)
        for record in ("content-width", "content-columns"):
            self.assertNotIn(f"vault.{record}", got["not_judged"])

    def test_a_check_lacking_its_part_or_brief_fact_is_not_judged_and_says_why(self):
        code, stdout, stderr, found, _ = DONE["records-bare"]
        self.assertEqual(code, 1, stdout + stderr)
        got = found["records"]
        self.assertEqual(got["answers"]["vault.card-media-stack"], "not judged")
        self.assertEqual(got["answers"]["vault.logo-version"], "not judged")
        self.assertEqual(got["answers"]["vault.nav-by-width"], "not judged")
        self.assertIn(
            "\nvault.card-media-stack: not judged (no card part declared, by selector or null (--parts))\n",
            stdout,
        )
        self.assertEqual(
            found["records"]["not_judged"]["vault.nav-by-width"],
            "no --brief kind= given",
        )

    def test_a_run_without_records_reports_none(self):
        _, stdout, _, found, _ = DONE["clean"]
        self.assertIsNone(found["records"])
        self.assertNotIn("records, by", stdout)


LINKS = "".join(
    f'<li><a href="/{at.lower()}">{at}</a></li>' for at in ("Gym", "Food", "Sleep")
)


def nav(label=None, attrs=""):
    named = "" if label is None else f'aria-label="{label}"'
    return f"<nav {named} {attrs}><ul>{LINKS}</ul></nav>"


ARTICLE = "<main><h1>What to log</h1><p>Weight, sets and reps.</p></main>"
RELATED = '<h2 id="related">Related pages</h2>' + nav(attrs='aria-labelledby="related"')
CONTENTS = nav("On this page")
PINNED = "position:fixed;bottom:0;left:0;right:0"
NAV_RECORDS = ("vault.nav-by-width", "vault.nav-wide", "vault.visible-nav")
NAV_TABLE = """vault.nav-by-width | nav-place | under 600
vault.nav-wide | nav-wide | from 1024
vault.visible-nav | visible-nav | at most 4 links
vault.content-columns | phone-width | under 600
"""


class MainNavigation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stack = contextlib.ExitStack()
        cls.addClassCleanup(stack.close)
        cls.browser = stack.enter_context(layout.runner.chromium())
        cls.folder = pathlib.Path(stack.enter_context(tempfile.TemporaryDirectory()))
        (cls.folder / "nav.table").write_text(NAV_TABLE)

    def judged(self, body, kind, *extra, css=""):
        page = self.folder / "page.html"
        page.write_text(
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<style>body,ul{{margin:0;padding:0;list-style:none}}{css}</style></head>"
            f"<body>{body}</body></html>\n"
        )
        _, at = layout.parse(
            [
                *(str(page), "--out", str(self.folder), "--records"),
                *("--table", str(self.folder / "nav.table")),
                *("--brief", f"kind={kind}", *extra),
            ]
        )
        rec = layout.Records(at)
        viewer = layout.Viewer(self.browser, at, rec)
        for width in (320, 1280):
            rec.take(layout.at_width(viewer, at, width, rec)[4])
        rec.settle_navs()
        for opened in viewer.pages.values():
            opened.context.close()
        faults = [(w, f) for w, found in rec.found.items() for f in found]
        by_mode = {f["kind"]: True for _, f in faults}
        answers = records.answers(at.checks, by_mode, rec.seen, at.unmet)
        return [answers[r] for r in NAV_RECORDS], [
            (w, f["subject"]) for w, f in faults if f["kind"] == "nav-place"
        ]

    def assert_judged(
        self, body, answers, faults, *extra, kinds=("app", "site"), css=""
    ):
        for kind in kinds:
            with self.subTest(body=body, kind=kind):
                got = self.judged(body, kind, *extra, css=css)
                self.assertEqual(got, (answers, faults))

    def test_a_labelled_list_in_a_footer_or_main_is_not_the_main_navigation_890(self):
        for body in (
            f"{ARTICLE}<footer>{RELATED}</footer>",
            f'{ARTICLE}<div role="contentinfo">{RELATED}</div>',
            f"{ARTICLE}<footer>{nav('Site map')}</footer>",
            f"<main><h1>What to log</h1>{CONTENTS}<p>Weight.</p></main>",
            f'<div role="main"><h1>What to log</h1>{CONTENTS}</div>',
            '<main><h1>What to log</h1><aside style="position:sticky;top:0">'
            f"{CONTENTS}</aside><p>Weight.</p></main>",
        ):
            self.assert_judged(body, ["no match"] * 3, [])

    def test_a_footer_list_a_short_page_ends_on_is_no_bottom_bar_890(self):
        for above in (
            ARTICLE,
            '<main style="flex:1;overflow-x:hidden"><h1>What to log</h1></main>',
            '<main style="flex:1;display:flex"><textarea></textarea></main>',
            f'{ARTICLE}<div style="height:80px;overflow:auto"><p>Cards</p></div>',
            '<aside style="position:fixed;top:0;bottom:0;right:0;overflow:auto">Menu'
            f"</aside>{ARTICLE}",
            '<aside style="position:absolute;left:-300px;width:200px;height:100vh;'
            f'overflow:auto">Menu</aside>{ARTICLE}',
        ):
            self.assert_judged(
                f"{above}<footer>{RELATED}</footer>",
                ["no match"] * 3,
                [],
                css="body{display:flex;flex-direction:column;min-height:100vh}"
                "footer{margin-top:auto}nav{height:60px}nav ul{height:100%;overflow:auto}",
            )

    def test_a_footers_main_or_unlabelled_navigation_is_still_judged_890(self):
        for named in (
            nav("Main"),
            nav("Primary"),
            nav("Site"),
            nav("Hostel main navigation"),
            nav(),
            nav(" ", attrs="aria-labelledby=gone"),
        ):
            self.assert_judged(
                f"{ARTICLE}<footer>{named}</footer>",
                ["fail", "pass", "pass"],
                [(320, "footer > nav"), (1280, "footer > nav")],
            )

    def test_the_main_navigation_is_found_after_a_labelled_footer_list_890(self):
        self.assert_judged(
            f'<footer>{RELATED}</footer><div id="late">{nav("Main")}</div>{ARTICLE}',
            ["fail", "pass", "pass"],
            [(320, "div#late > nav"), (1280, "div#late > nav")],
        )

    def test_navigation_in_a_header_inside_main_is_judged_by_any_label_890(self):
        self.assert_judged(
            f"<main><header>{nav('Health')}</header><h1>Today</h1></main>",
            ["fail", "pass", "pass"],
            [(320, "main > header > nav"), (1280, "main > header > nav")],
        )

    def test_a_footer_bar_pinned_to_the_bottom_is_an_apps_navigation_890(self):
        for footer in (
            f"<footer>{nav('Health', attrs=f'style={PINNED}')}</footer>",
            f'<footer style="{PINNED};padding:8px">{nav("Health")}</footer>',
        ):
            self.assert_judged(
                f"{ARTICLE}{footer}",
                ["fail", "pass", "pass"],
                [(1280, "footer > nav")],
                kinds=("app",),
            )

    def test_an_apps_bottom_bar_is_judged_in_the_rail_it_becomes_890(self):
        self.assert_judged(
            f"{ARTICLE}<footer>{nav('Health')}</footer>",
            ["pass", "fail", "pass"],
            [],
            kinds=("app",),
            css=f"nav{{{PINNED}}}@media(min-width:600px){{main{{margin-left:88px}}"
            "nav{top:0;right:auto;width:88px}li:last-child{display:none}}",
        )

    def test_a_bar_that_becomes_a_rail_stays_ahead_of_a_pager_890(self):
        self.assert_judged(
            f"{ARTICLE}<footer>{nav('Health')}</footer><div>{nav()}</div>",
            ["pass", "pass", "pass"],
            [],
            kinds=("app",),
            css=f"footer nav{{{PINNED}}}@media(min-width:600px)"
            "{main,div{margin-left:88px}footer nav{top:0;right:auto;width:88px}}",
        )

    def test_a_bar_that_leaves_for_another_navigation_is_not_judged_there_890(self):
        self.assert_judged(
            f"{ARTICLE}<footer>{nav('Health')}</footer><aside>{nav('Main')}</aside>",
            ["pass", "pass", "pass"],
            [],
            kinds=("app",),
            css=f"footer{{{PINNED}}}aside{{position:fixed;inset:0 auto 0 0;width:88px}}"
            "@media(max-width:599px){aside{display:none}}"
            "@media(min-width:600px){footer{display:none}main{margin-left:88px}}",
        )

    def test_a_bar_under_content_that_scrolls_by_itself_is_an_apps_navigation_890(self):
        column = "display:flex;flex-direction:column;height:100vh"
        scrolls = "flex:1;min-height:0;overflow:auto"
        health = nav("Health")
        for body, at in (
            (
                f'<div style="{column}"><main style="{scrolls}"><h1>Today</h1></main>'
                f'<footer style="padding:8px">{health}</footer></div>',
                "div > footer > nav",
            ),
            (
                f'<div style="{column}"><div style="{scrolls}">{ARTICLE}</div>'
                f"<footer>{health}</footer></div>",
                "div > footer > nav",
            ),
            (
                f'<main style="{column}"><div style="{scrolls}"><h1>Today</h1></div>'
                f"{health}</main>",
                "main > nav",
            ),
            (
                f'<main style="height:100vh;overflow:auto"><h1>Today</h1></main>'
                '<footer style="position:absolute;bottom:0;left:0;right:0;padding:8px">'
                f"{health}</footer>",
                "footer > nav",
            ),
        ):
            self.assert_judged(
                body, ["fail", "pass", "pass"], [(1280, at)], kinds=("app",)
            )

    def test_a_footer_list_declared_as_the_nav_part_is_judged_890(self):
        parts = self.folder / "parts.json"
        parts.write_text(json.dumps({"declared": {"nav": "footer nav"}}))
        self.assert_judged(
            f"<div>{nav('Main')}</div>{ARTICLE}<footer>{RELATED}</footer>",
            ["fail", "pass", "pass"],
            [(320, "footer > nav"), (1280, "footer > nav")],
            *("--parts", str(parts)),
        )

    def test_navigation_in_the_top_header_comes_before_one_ahead_of_it_890(self):
        self.assert_judged(
            f"<div>{nav()}</div><header>{nav('Main')}</header>{ARTICLE}",
            ["pass", "pass", "pass"],
            [],
            kinds=("site",),
        )


class RefusedStyles(unittest.TestCase):  # #939
    def test_reading_a_box_s_edge_leaves_its_own_style_as_the_page_drew_it(self):
        box_edge = siblings.load(SCRIPTS, "box-edge.py")
        drawn = (
            "() => [...document.querySelectorAll('div')].map((el) =>"
            " [getComputedStyle(el).paddingLeft, el.getAttribute('style')])"
        )
        with layout.runner.chromium() as browser:
            page = browser.new_page()
            page.set_content(
                f"<!doctype html>{refused_styles.POLICY}"
                '<style nonce="fixture">div { background: #036; margin: 20px; padding: 10px }</style>'
                '<div style="padding-left: 200px">Refused</div><div id="scripted">Scripted</div>'
            )
            page.evaluate(
                "() => { document.getElementById('scripted').style.paddingLeft = '30px';"
                " window.__textBoxes = [...document.querySelectorAll('div')].map((el) => [[el, 0]]); }"
            )
            before = page.evaluate(drawn)
            self.assertEqual([padding for padding, _ in before], ["10px", "30px"])
            self.assertEqual(box_edge.visible(page, [0, 1]), {0, 1})
            self.assertEqual(page.evaluate(drawn), before)


class ScrollRevealedDetails(unittest.TestCase):  # #1076
    def swept(self, on_seen):
        words = "abcd " * 72
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text(
                '<!doctype html><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width">'
                "<style>body { margin: 8px; font: 16px/1.5 monospace }"
                " .late { visibility: hidden } .late.in { visibility: visible }</style>"
                "<details><summary>More</summary><div style='height: 1500px'></div>"
                f"<p class='late' style='width: 90ch'>{words}</p></details>"
                "<script>const o = new IntersectionObserver((seen) => {"
                f" {on_seen} }}); o.observe(document.querySelector('.late'))</script>",
                encoding="utf8",
            )
            table = pathlib.Path(folder, "line.table")
            rows = pathlib.Path(TIER01).read_text(encoding="utf8").splitlines()
            table.write_text(
                "\n".join(r for r in rows if "phone-width" in r)
                + "\nvault.line-length | line-length |"
                " body 45-75, columns 40-50, large 75, short 80 to 3 lines\n"
            )
            out = os.path.join(folder, "out")
            r = run_it(
                page,
                "--out",
                out,
                "--widths",
                "1280-1280",
                "--records",
                "--table",
                table,
            )
            with open(os.path.join(out, "layout.json"), encoding="utf8") as fh:
                return r.stdout + r.stderr, json.load(fh)

    def test_a_line_revealed_on_scroll_in_a_closed_details_is_judged(self):
        said, found = self.swept(
            "for (const s of seen) if (s.isIntersecting) s.target.classList.add('in');"
        )
        self.assertEqual(found["records"]["answers"]["vault.line-length"], "fail", said)
        self.assertEqual(found["text_not_judged"], [], said)

    def test_a_line_never_revealed_is_listed_and_not_passed(self):
        said, found = self.swept("")
        self.assertEqual(
            [u["subject"] for u in found["text_not_judged"]], ["details > p.late"], said
        )
        self.assertNotEqual(
            found["records"]["answers"]["vault.line-length"], "pass", said
        )


class Screenshots(unittest.TestCase):
    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(
            list(DONE["shots"][3]),
            [
                "url",
                "run_at",
                "gating",
                "step",
                "devices",
                "span",
                "looping_animations",
                "heights",
                "cta",
                "focal",
                "answers",
                "ranges",
                "text_not_judged",
                "screenshots",
                "widths",
                "records",
                "text",
            ],
        )

    def test_each_shot_carries_the_run_time_and_an_earlier_runs_are_gone(self):
        code, stdout, stderr, found, out = DONE["shots"]
        self.assertEqual(code, 0, stdout + stderr)
        run_at = datetime.datetime.fromisoformat(found["run_at"])
        stamp = run_at.strftime("%Y%m%dT%H%M%SZ")
        names = sorted(p.name for p in pathlib.Path(out).glob("*.png"))
        self.assertEqual(
            names,
            sorted(
                f"layout-{w}-{stamp}.png"
                for w in (320, 390, 768, 1024, 1536, 1920, 2560)
            ),
        )
        self.assertTrue(
            all(re.search(r"layout-\d+-" + stamp, s) for s in found["screenshots"])
        )
        self.assertIn(run_at.isoformat(timespec="seconds"), stdout)


if __name__ == "__main__":
    child.main()
