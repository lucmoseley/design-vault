import collections
import concurrent.futures
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402
import style_cases  # noqa: E402
from progress_lines import counted, ticks  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-style.py"
)
TABLE = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-style.table"
)
RULES = os.path.join(HERE, "..", "plugin", "skills", "design-critique", "rules")
FIXTURES = os.path.join(HERE, "fixtures", "probe")
FAULT = os.path.join(FIXTURES, "style-fault.html")
CLEAN = os.path.join(FIXTURES, "style-clean.html")
PARTS = os.path.join(FIXTURES, "style-parts.json")
# guess, #309
SWEEP = ["--widths", "320-1920", "--step", "800"]
# guess, #309
RUN_TIMEOUT_S = 600
WHOLE = {
    "vault.button-size": "role:button",
    "vault.action-colour": "role:button where ",
    "vault.calm-colour-share": "body",
    "vault.text-steps": "ground rgb(250, 250, 250)",
    "vault.fallback-metrics": "@font-face f-fallback-metrics",
}
UNMET = {
    "vault.justify-space",
}
CASES = style_cases.load()
OUTCOMES = {"pass", "fail", "no match"}
# #1037: records short of a passing, a failing or a left-out case; it only shrinks
SHORT = (
    "vault.action-colour",
    "vault.action-on-dark",
    "vault.alignment-count",
    "vault.axis-properties",
    "vault.badge-case",
    "vault.bar-ground",
    "vault.body-ink",
    "vault.body-width-size",
    "vault.border-image",
    "vault.border-shadow",
    "vault.border-style",
    "vault.border-width",
    "vault.breakpoint-unit",
    "vault.button-group-size",
    "vault.button-size",
    "vault.calm-colour-share",
    "vault.caption-colours",
    "vault.card-treatment",
    "vault.caret-shape",
    "vault.code-size",
    "vault.color-scheme",
    "vault.colour-pair",
    "vault.control-font",
    "vault.dark-ground",
    "vault.dark-raise",
    "vault.destructive-fill",
    "vault.disabled-dim",
    "vault.edge-alpha",
    "vault.edge-over-image",
    "vault.edit-wrap",
    "vault.emphasis-cue",
    "vault.emphasis-form",
    "vault.emphasis-weight",
    "vault.face-count",
    "vault.fallback-metrics",
    "vault.figures",
    "vault.fluid-type",
    "vault.font-smoothing",
    "vault.font-stack",
    "vault.font-unit",
    "vault.full-height",
    "vault.gradient-kind",
    "vault.gradient-place",
    "vault.gradient-space",
    "vault.gradient-text",
    "vault.heading-fill",
    "vault.heading-hyphens",
    "vault.heading-narrow",
    "vault.heading-rule",
    "vault.heading-sizes",
    "vault.heading-space",
    "vault.hyphen-char",
    "vault.hyphen-chars",
    "vault.hyphen-lines",
    "vault.image-edge",
    "vault.image-fallback-colour",
    "vault.image-scaling",
    "vault.image-wash",
    "vault.justify-space",
    "vault.kerning",
    "vault.key-action",
    "vault.leading-unitless",
    "vault.link-red-green",
    "vault.link-underline-offset",
    "vault.link-underline-weight",
    "vault.list-header-fill",
    "vault.list-marker",
    "vault.measure-unit",
    "vault.name-case",
    "vault.native-accent",
    "vault.price-ground",
    "vault.prose-width",
    "vault.radius-scale",
    "vault.region-fill",
    "vault.root-size",
    "vault.rtl-images",
    "vault.rtl-sides",
    "vault.ruby-position",
    "vault.selection-colour",
    "vault.shadow-form",
    "vault.side-accent",
    "vault.side-indent",
    "vault.size-ceiling",
    "vault.size-count",
    "vault.size-span",
    "vault.skeleton-colour",
    "vault.skip-ink",
    "vault.spacing-step",
    "vault.spelling-mark",
    "vault.stacked-row-header",
    "vault.status-hue",
    "vault.surface-shadow",
    "vault.switch-on",
    "vault.table-align",
    "vault.table-print-header",
    "vault.table-text-narrow",
    "vault.tag-fill",
    "vault.tag-shape",
    "vault.text-align",
    "vault.text-colour-strength",
    "vault.text-columns",
    "vault.text-on-dark",
    "vault.text-steps",
    "vault.text-stroke",
    "vault.text-wrap",
    "vault.textarea-resize",
    "vault.touch-action",
    "vault.true-faces",
    "vault.type-floor",
    "vault.type-size",
    "vault.type-tracking",
    "vault.type-weight",
    "vault.weight-count",
    "vault.white-space",
    "vault.zebra-tint",
)


SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

style = siblings.load(SCRIPTS, "check-style.py")
runner = siblings.load(SCRIPTS, "runner.py")
conditions = siblings.load(SCRIPTS, "conditions.py")
RAN = {}
KEYS = {}
WORK = []
BROWSER = None


def check(page, out):
    return child.run(
        [
            sys.executable,
            SCRIPT,
            page,
            "--out",
            out,
            "--parts",
            PARTS,
            "--brief",
            "energy=calm",
            *SWEEP,
        ],
        timeout=RUN_TIMEOUT_S,
    )


def setUpModule():
    work = tempfile.mkdtemp(prefix="check-style-")
    WORK.append(work)
    pages = {"fault": FAULT, "clean": CLEAN}
    with concurrent.futures.ThreadPoolExecutor(len(pages)) as pool:
        done = {
            name: pool.submit(check, page, os.path.join(work, name))
            for name, page in pages.items()
        }
    for name, job in done.items():
        proc = job.result()
        found = os.path.join(work, name, "style.json")
        with open(found, encoding="utf8") as fh:
            got = json.load(fh)
        RAN[name] = (proc, got["findings"])
        KEYS[name] = list(got)
    global BROWSER
    BROWSER = unittest.enterModuleContext(runner.chromium())


def tearDownModule():
    for work in WORK:
        shutil.rmtree(work, ignore_errors=True)


def plant_at(plant):
    return re.compile(re.escape("#" + plant) + r"(?![\w-])")


def read_records():
    records = {}
    for name in os.listdir(RULES):
        with open(os.path.join(RULES, name), encoding="utf8") as fh:
            for chunk in re.split(r"^### ", fh.read(), flags=re.M)[1:]:
                rid, _, body = chunk.partition("\n")
                records[rid.strip()] = dict(
                    re.findall(r"^- ([\w-]+): (.*)$", body, flags=re.M)
                )
    return records


def table_ids(*, sized=True):
    with open(TABLE, encoding="utf8") as fh:
        blocks = style.parse(fh.read())
    return list(
        dict.fromkeys(
            r.id for b in blocks if sized or b.kind != "sizes" for r in b.rules
        )
    )


class Pages(unittest.TestCase):
    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(
            KEYS["fault"],
            [
                "url",
                "run_at",
                "gating",
                "step",
                "devices",
                "span",
                "parts",
                "brief",
                "across_pages",
                "looping_animations",
                "answers",
                "findings",
            ],
        )

    def test_309_the_fault_page_fails_every_record_on_its_plant(self):
        proc, found = RAN["fault"]
        self.assertEqual(proc.returncode, 1, proc.stderr)
        by_id = {f["id"]: f for f in found}
        self.assertEqual(sorted(by_id), sorted(table_ids()))
        for rid in table_ids(sized=False):
            f = by_id[rid]
            with self.subTest(rid):
                self.assertEqual(f["answer"], "fail")
                subjects = [m["subject"] for m in f["misses"]]
                if rid in WHOLE:
                    hit = [
                        s
                        for s in subjects
                        if s == WHOLE[rid]
                        or s.startswith(WHOLE[rid])
                        and WHOLE[rid].endswith(" ")
                    ]
                else:
                    plant = plant_at("f-" + rid.removeprefix("vault."))
                    hit = [s for s in subjects if plant.search(s)]
                self.assertTrue(hit, f"no miss on its plant: {subjects[:5]}")
                self.assertIn(f"{rid}: fail", proc.stdout)
        self.assertIn("every finding: ", proc.stdout)

    def test_479_514_type_size_fails_each_plant_on_the_one_floor_it_breaks(self):
        _, found = RAN["fault"]
        (f,) = [f for f in found if f["id"] == "vault.type-size"]
        for plant, read in (
            ("f-type-size-tall", "style:font-size"),
            ("f-type-size-short", "style:font-size times xheight"),
            ("f-type-size-nearest", "style:font-size times xheight"),
            ("f-type-size-nearest-dense", "style:font-size times xheight"),
        ):
            with self.subTest(plant):
                at = plant_at(plant)
                reads = {m["read"] for m in f["misses"] if at.search(m["subject"])}
                self.assertEqual(reads, {read})

    def test_every_block_of_the_table_misses_on_the_fault_page(self):
        _, found = RAN["fault"]
        with open(TABLE, encoding="utf8") as fh:
            headers = {b.header for b in style.parse(fh.read())}
        missed = collections.defaultdict(list)
        for f in found:
            for m in f["misses"]:
                missed[m["block"]].append(m)
        self.assertEqual(sorted(missed), sorted(headers))
        for m in missed["at 320-640"]:
            self.assertLessEqual(m["to"], 640, m["subject"])

    def test_the_clean_page_reports_nothing(self):
        proc, found = RAN["clean"]
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        for f in found:
            with self.subTest(f["id"]):
                want = "no match" if f["id"] in UNMET else "pass"
                self.assertEqual(f["answer"], want, f["unjudged"][:3])
        self.assertNotIn(": fail", proc.stdout)

    def test_each_block_prints_one_stderr_line_per_width_834(self):
        proc, _ = RAN["clean"]
        blocks = collections.defaultdict(list)
        for line in ticks(proc.stderr, "style"):
            block, _, rest = line.removeprefix("style: block ").partition(", ")
            blocks[block].append(rest)
        self.assertEqual(list(blocks), counted(len(blocks)), proc.stderr)
        kinds = collections.Counter()
        for block, rest in blocks.items():
            with self.subTest(block=block):
                if rest == [""]:
                    kinds["across"] += 1
                    continue
                kinds["sweep"] += 1
                widths = [unit.removeprefix("width ") for unit in rest]
                self.assertEqual(widths, counted(len(widths)))
        self.assertEqual(set(kinds), {"across", "sweep"}, proc.stderr)
        self.assertEqual(ticks(proc.stdout, "style"), [])

    def test_a_bad_width_span_is_refused_by_name(self):
        proc = child.run(
            [
                sys.executable,
                SCRIPT,
                CLEAN,
                "--out",
                tempfile.gettempdir(),
                "--widths",
                "640-320",
            ],
            timeout=RUN_TIMEOUT_S,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--widths wants LOW-HIGH within", proc.stderr)


DARK = "@media (prefers-color-scheme: dark) { body { background: #111 } %s }"


def paged(body, css=""):
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Page</title>'
        f"<style>{css}</style><body>{body}</body></html>"
    )


def rounded_boxes(*sizes):
    return "".join(
        f'<div style="border-radius: {n}px; height: 60px">Box</div>' for n in sizes
    )


TALE = (
    "Quiet rooms a short walk from the harbour, with breakfast served until noon"
    " and a garden to sit in when the weather is kind, and a library of old books"
    " in the hall."
)
SENTENCE = "After food testing 41 marks the interval session of the week"
AT_THE_CUT_OFF = {
    "twelve": "7 (abcdef-ghijkl)",
    "thirteen": "7 (abcdef-ghijklm)",
    "squared": "85 m² with balcony",
    "japanese": "朝食は7時から10時まで食堂で出します",
}
UNDER_40_A_LINE = "body { font: 16px/1.5 monospace }"
HELD_IN = {
    "figcaption": '<figure><figcaption id="in">%s</figcaption></figure>',
    "caption": '<table style="width: 100%%"><caption id="in">%s</caption><tr><td>Loft</td></tr></table>',
    "dt": '<dl><dt id="in">%s</dt><dd>Loft</dd></dl>',
    "td": '<table><tr><td id="in">%s</td></tr></table>',
    "th": '<table><tr><th id="in">%s</th></tr></table>',
}


class RecordsOnAPage(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))

    def finding(
        self,
        rid,
        body,
        *,
        css="",
        parts=None,
        headers=None,
        widths=(320,),
        brief=None,
    ):
        page = self.folder / "page.html"
        page.write_text(paged(body, css), encoding="utf8")
        with open(TABLE, encoding="utf8") as fh:
            blocks = style.parse(fh.read())
        self.assertIn(rid, [r.id for b in blocks for r in b.rules])
        parts = parts or {}
        blocks = [
            style.without(b._replace(rules=[r for r in b.rules if r.id == rid]), parts)
            for b in blocks
            if headers is None or b.header in headers
        ]
        ran, _ = style.run(
            BROWSER,
            page.as_uri(),
            [b for b in blocks if b.rules],
            widths=list(widths),
            heights=style.conditions.HEIGHTS,
            parts=parts,
            brief=brief or {},
            timeout=style.runner.LOAD_TIMEOUT_MS,
        )
        (found,) = style.for_every([rid], style.merged(ran))
        return found

    def answers(self, rid, cases):
        for (css, body), answer in cases.items():
            with self.subTest(css=css, body=body):
                got = self.finding(rid, body, css=css, widths=(320, 1024))
                self.assertEqual(got["answer"], answer, got)

    def test_a_breakpoint_is_in_em_or_rem_unless_its_layout_is_of_images_795(self):
        text = '<div class="a">Quiet rooms</div>'
        image = '<div class="a"><img alt="" width="9" height="9"></div>'
        rule = "{ .a { margin: 0 } }"
        self.answers(
            "vault.breakpoint-unit",
            {
                (f"@media (min-width: 40em) {rule}", text): "pass",
                (f"@media (width >= 40rem) {rule}", text): "pass",
                (f"@media (min-width: 640px) {rule}", text): "fail",
                (f"@media (width >= 640px) {rule}", text): "fail",
                (f"@media (max-height: 480px) {rule}", text): "fail",
                (f"@container (min-width: 640px) {rule}", text): "fail",
                (f"@media (min-width: 640px) {rule}", image): "no match",
                (f"@media (min-width: 640px) {rule}", "<p>Prose</p>"): "fail",
                (f"@media (min-resolution: 2dppx) {rule}", text): "no match",
            },
        )

    def test_a_sheets_own_media_attribute_is_a_breakpoint_795(self):
        sheet = '<style media="(min-width: {})">p {{ margin: 0 }}</style><p>Prose</p>'
        self.answers(
            "vault.breakpoint-unit",
            {("", sheet.format("640px")): "fail", ("", sheet.format("40em")): "pass"},
        )

    def test_a_red_or_green_link_in_words_is_underlined_whatever_its_shade_960(self):
        words = '<p>Read the <a href="#a">guide</a> first.</p>'
        self.answers(
            "vault.link-red-green",
            {
                ("a { color: #b91c1c; text-decoration: none }", words): "fail",
                ("a { color: #15803d; text-decoration: none }", words): "fail",
                ("a { color: #15803d }", words): "pass",
                (
                    "a { color: #b91c1c; text-decoration: none; border-bottom: 1px solid }",
                    words,
                ): "pass",
                (
                    "a { color: #b91c1c; text-decoration: none; background: linear-gradient(red, red) 0 100% / 100% 1px no-repeat }",
                    words,
                ): "not judged",
                (
                    "a { color: #b91c1c; text-decoration: underline transparent }",
                    words,
                ): "fail",
                (
                    "a { color: #b91c1c; text-decoration: none; box-shadow: 0 1px 0 0 }",
                    words,
                ): "not judged",
                (
                    "a { color: #b91c1c; text-decoration: none; box-shadow: inset 0 -1px 0 }",
                    words,
                ): "not judged",
                ("a { color: #1d4ed8; text-decoration: none }", words): "no match",
                (
                    "a { color: #b91c1c; text-decoration: none; border: 1px solid }",
                    words,
                ): "no match",
                (
                    "a { color: #b91c1c; text-decoration: none }",
                    '<p><a href="#a">Guide</a></p>',
                ): "no match",
                (
                    "a { color: #b91c1c; text-decoration: none }",
                    "<nav>Go to " + words + "</nav>",
                ): "no match",
            },
        )

    def test_a_link_underline_is_one_solid_line_1px_to_a_tenth_em_960(self):
        words = '<p style="font-size: 20px">Read the <a href="#a">guide</a>.</p>'
        self.answers(
            "vault.link-underline-weight",
            {
                ("", words): "pass",
                ("a { text-decoration-thickness: max(1px, 0.07em) }", words): "pass",
                ("a { text-decoration-thickness: 10% }", words): "pass",
                ("a { text-decoration-thickness: from-font }", words): "pass",
                ("a { text-decoration-thickness: 0.12em }", words): "fail",
                ("a { text-decoration-thickness: 0.5px }", words): "fail",
                ("a { text-decoration-style: dotted }", words): "fail",
                ("a { text-decoration: none }", words): "no match",
                (
                    "a { text-decoration: none; border-bottom: 1px dashed }",
                    words,
                ): "fail",
                (
                    "a { text-decoration: none; display: inline-block; background: #3498db; border-bottom: 3px solid }",
                    words,
                ): "no match",
                (
                    "a { text-decoration-thickness: 4px }",
                    '<nav><a href="#a">Rooms</a></nav>',
                ): "no match",
            },
        )

    def test_a_link_underline_sits_a_tenth_to_a_quarter_em_down_960(self):
        words = '<p style="font: 20px sans-serif">Read the <a href="#a">guide</a>.</p>'
        self.answers(
            "vault.link-underline-offset",
            {
                ("", words): "fail",
                ("a { text-underline-offset: 0.15em }", words): "pass",
                ("a { text-underline-offset: 15% }", words): "pass",
                ("a { text-underline-offset: 0.05em }", words): "fail",
                ("a { text-underline-offset: 0.3em }", words): "fail",
                ("a { text-underline-position: from-font }", words): "pass",
                (
                    "a { text-underline-position: from-font; text-underline-offset: 2px }",
                    words,
                ): "not judged",
                ("a { text-underline-position: under }", words): "pass",
                (
                    "a { text-underline-position: under; text-underline-offset: 4px }",
                    words,
                ): "fail",
                (
                    "a { text-decoration: none; border-bottom: 1px solid; padding-bottom: 4px }",
                    words,
                ): "fail",
            },
        )

    def test_a_full_height_section_is_in_svh_or_dvh_795(self):
        box = '<section class="a">Rooms</section>'
        self.answers(
            "vault.full-height",
            {
                (".a { min-height: 100svh }", box): "pass",
                (
                    ".a { display: none } @media (min-width: 64em) { .a { display: block; height: 100vh } }",
                    box,
                ): "no match",
                (".a { height: 100dvh }", box): "pass",
                (".a { min-height: 100vh }", box): "fail",
                (".a { height: 100lvh }", box): "fail",
                (".a { height: calc(100vh - 4rem) }", box): "fail",
                (":root { --full: 100vh } .a { min-height: var(--full) }", box): "fail",
                (".a { min-height: 100vh; min-height: 100svh }", box): "pass",
                (".a { min-height: 50vh }", box): "no match",
            },
        )

    def test_a_fixed_font_size_is_in_rem_em_or_percent_795(self):
        text = '<p class="a">Prose</p>'
        self.answers(
            "vault.font-unit",
            {
                (".a { font-size: 1.125rem }", text): "pass",
                (".a { font-size: 110% }", text): "pass",
                (".a { font-size: 18px }", text): "fail",
                (".a { font-size: 13.5pt }", text): "fail",
                (".a { font: 18px/1.5 serif }", text): "fail",
                (":root { --body: 18px } .a { font-size: var(--body) }", text): "fail",
                (
                    ":root { --body: 16px } .a { font-size: calc(var(--body) * 1.125) }",
                    text,
                ): "fail",
                (".a { font-size: calc(1rem + 2px) }", text): "pass",
                (":root { --body: 1rem } .a { font-size: var(--body) }", text): "pass",
                ("@media print { .a { font-size: 12pt } }", text): "no match",
                (".a { font-size: clamp(16px, 4vw, 20px) }", text): "no match",
                (".a { font-size: 18px }", '<p class="a"></p>'): "no match",
            },
        )

    def test_the_root_size_is_left_alone_or_no_smaller_795(self):
        sizes = {
            "": "pass",
            "100%": "pass",
            "112.5%": "pass",
            "1.125em": "pass",
            "clamp(1rem, 0.9rem + 0.5vw, 1.25rem)": "pass",
            "62.5%": "fail",
            "99%": "fail",
            "0.9em": "fail",
            "16px": "fail",
            "1.2vw": "fail",
            "clamp(1rem, 2vw, 1.25rem)": "fail",
            "clamp(0.8rem, 0.5rem + 1vw, 1.25rem)": "fail",
        }
        self.answers(
            "vault.root-size",
            {
                (size and f"html {{ font-size: {size} }}", "<p>Prose</p>"): answer
                for size, answer in sizes.items()
            },
        )

    def missed(self, rid, body, **given):
        found = self.finding(rid, body, **given)
        self.assertEqual(found["unjudged"], [])
        return found["answer"], [m["subject"] for m in found["misses"]]

    def test_a_list_header_is_judged_on_the_ground_it_and_its_rows_are_drawn_on_866(
        self,
    ):
        css = (
            ".tint { background: #ededed } .card { background: #fff }"
            ".line { display: flex } .chip { background: #ddd } .gap { height: 8px } .dark { background: #222; color: #fff }"
            " .two { display: grid; grid-template-columns: 1fr 2fr } .two h2 { margin: 0 }"
            " .up { margin-top: -21px } .card { background: #fff } body { background: #fff }"
        )
        rows = "<ul><li>Pear</li><li>Plum</li></ul>"
        for name, body, want in (
            ("its own fill", f'<h2 class="tint" id="h">Fruit</h2>{rows}', "pass"),
            (
                "a filled wrapper",
                f'<div class="tint"><h2 id="h">Fruit</h2></div>{rows}',
                "pass",
            ),
            (
                "a filled wrapper with a line of its own",
                f'<div class="tint"><h2 id="h">Fruit</h2><p>Two kinds</p></div>{rows}',
                "pass",
            ),
            (
                "a filled page under white rows",
                '<section class="tint"><h2 id="h">Fruit</h2>'
                '<ul><li><a class="card" style="display: block">Pear</a></li></ul></section>',
                "pass",
            ),
            (
                "a table's filled cells",
                '<table><tr id="h"><th class="tint" colspan="2">Fruit</th></tr>'
                "<tr><td>Pear</td><td>2</td></tr></table>",
                "pass",
            ),
            (
                "plain block rows",
                '<div class="tint"><h2 id="h">Fruit</h2></div>'
                '<div class="row">Pear</div><div class="row">Plum</div>',
                "pass",
            ),
            (
                "one plain block row",
                '<h2 class="tint" id="h">Fruit</h2><div class="row">Pear</div>',
                "pass",
            ),
            (
                "a filled wrapper with its own buttons and lines",
                '<div class="tint"><h2 id="h">Fruit</h2><p>Two kinds</p><p>New today</p>'
                '<ul class="line"><li><button>Sort</button></li><li><button>Pick</button></li></ul>'
                f"</div>{rows}",
                "pass",
            ),
            (
                "a filled strip of buttons between it and its rows",
                '<h2 id="h">Fruit</h2><div class="line"><button class="chip">All</button>'
                f'<button class="chip">New</button></div>{rows}',
                "fail",
            ),
            (
                "a filled list of buttons in a line between it and its rows",
                '<h2 id="h">Fruit</h2><ul class="line"><li class="chip"><button>All</button></li>'
                f'<li class="chip"><button>New</button></li></ul>{rows}',
                "fail",
            ),
            (
                "a filled badge before its one plain block row",
                '<h2 id="h">Fruit</h2><b class="tint">New</b><div>Pear</div>',
                "fail",
            ),
            (
                "filled rows hidden, blank or beside it before the ones below",
                '<div class="line"><h2 id="h">Fruit</h2><ul class="tint"><li>Sort</li></ul></div>'
                '<ul class="tint" hidden><li>Pick</li></ul>'
                '<ul class="tint" style="visibility: hidden"><li>Pick</li></ul>'
                '<div class="tint gap"></div><div class="tint gap"></div>'
                f"<div><b class='tint'>New</b> <b class='tint'>Ripe</b></div>{rows}",
                "fail",
            ),
            (
                "one block row and a dark footer list",
                '<main><h2 id="h">Fruit</h2><div class="row">Pear</div></main>'
                '<footer class="dark"><ul><li>Home</li><li>Help</li></ul></footer>',
                "fail",
            ),
            (
                "one block row and another section's dark rows",
                '<section><h2 id="h">Fruit</h2><div class="row">Pear</div></section>'
                '<section class="dark"><div class="row">Kale</div><div class="row">Leek</div></section>',
                "fail",
            ),
            (
                "one linked block row and a dark nav list",
                '<main><h2 id="h">Fruit</h2><div><a href="#">Pear</a></div></main>'
                '<nav class="dark"><ul><li>Home</li><li>Help</li></ul></nav>',
                "fail",
            ),
            (
                "rows stretched beside it",
                f'<div class="two"><h2 id="h">Fruit</h2>{rows}</div>',
                "fail",
            ),
            (
                "a row a pixel under its edge",
                '<h2 id="h">Fruit</h2><ul class="up"><li>Pear</li></ul>'
                '<div class="dark">Notes</div>',
                "fail",
            ),
            (
                "rows of stacked buttons before a dark note",
                '<h2 id="h">Fruit</h2><ul><li><button>Pear</button></li>'
                '<li><button>Plum</button></li></ul><div class="dark">Notes</div>',
                "fail",
            ),
            (
                "a filled bar of buttons before its one block row",
                '<h2 id="h">Fruit</h2><div class="tint"><button>All</button>'
                '<button>New</button></div><div class="row">Pear</div>',
                "fail",
            ),
            (
                "filled lines after its one block row",
                '<h2 class="tint" id="h">Fruit</h2><div class="row">Pear</div>'
                '<p class="tint">Ripe</p><p class="tint">Fresh</p>',
                "pass",
            ),
            (
                "a filled line of links between it and its rows",
                '<h2 id="h">Fruit</h2><ul class="line"><li class="chip"><a href="#">All</a></li>'
                f'<li class="chip"><a href="#">New</a></li></ul>{rows}',
                "fail",
            ),
            (
                "white cards side by side on a tinted page",
                '<main class="tint"><h2 id="h">Fruit</h2><div class="line">'
                '<div class="card">Pear</div><div class="card">Plum</div></div></main>',
                "pass",
            ),
            (
                "a white band over white cards side by side",
                '<main class="tint"><h2 class="card" id="h">Fruit</h2><div class="line">'
                '<div class="card">Pear</div><div class="card">Plum</div></div></main>',
                "fail",
            ),
            (
                "filled badges side by side in its one block row",
                '<h2 id="h">Fruit</h2><div class="line"><span class="tint">New</span>'
                '<span class="tint">Ripe</span></div>',
                "fail",
            ),
            (
                "a first row filled alike as the one chosen",
                '<h2 class="tint" id="h">Fruit</h2><ul><li class="tint">Pear</li>'
                "<li>Plum</li><li>Fig</li></ul>",
                "pass",
            ),
            (
                "a header row filled on its cells",
                '<table><tr id="h"><th class="tint">Fruit</th><th class="tint">Kilos</th></tr>'
                "<tr><td>Pear</td><td>2</td></tr></table>",
                "pass",
            ),
            (
                "a table row whose own header cell is filled alike",
                '<table><tr class="tint" id="h"><th colspan="2">Fruit</th></tr>'
                '<tr><th class="tint">Pear</th><td>2</td></tr></table>',
                "pass",
            ),
            ("no fill", f'<h2 id="h">Fruit</h2>{rows}', "fail"),
            (
                "one filled card for both",
                f'<div class="tint"><h2 id="h">Fruit</h2>{rows}</div>',
                "fail",
            ),
            (
                "one filled card for both, its rows plain blocks",
                '<div class="tint"><h2 id="h">Fruit</h2><div class="row">Pear</div>'
                '<div class="row">Plum</div></div><footer><ul><li>Home</li></ul></footer>',
                "fail",
            ),
            (
                "a fill the rows share",
                '<h2 class="tint" id="h">Fruit</h2>'
                '<ul class="tint"><li>Pear</li><li>Plum</li></ul>',
                "fail",
            ),
        ):
            with self.subTest(name):
                got = self.finding(
                    "vault.list-header-fill",
                    body,
                    css=css,
                    parts={"list-header": "#h"},
                )
                self.assertEqual(got["answer"], want, got)

    def test_another_list_header_is_no_row_of_the_one_before_it_866(self):
        plain = "body { background: #fff } .dark { background: #222 }"
        css = plain + " .h, .new { background: #ededed }"
        closed = "<details><summary class='h'>Fruit</summary><ul><li>Pear</li></ul></details>"
        for name, body in (
            ("groups all closed", closed * 3),
            (
                "groups all hidden",
                '<div><h3 class="h">Fruit</h3><ul hidden><li><b class="new">New</b></li></ul></div>'
                * 3,
            ),
            (
                "an empty group",
                '<ul><li class="h">A</li><li class="h"><div>B</div><div>2</div></li>'
                "<li>Bean</li></ul>",
            ),
            (
                "one list row before the next group's dark rows",
                '<ul><li class="h">A</li><li>Pear</li><li class="h">B</li>'
                + '<li class="dark">Kale</li>' * 3
                + "</ul>",
            ),
            (
                "one block row before the next group's dark rows",
                '<h2 class="h">Fruit</h2><div>Pear</div><h2 class="h">Veg</h2>'
                '<div class="dark">Kale</div><div class="dark">Leek</div>',
            ),
            (
                "a closed group and a list in another section",
                f'{closed}<section class="new"><ul><li>Post</li><li>Mail</li></ul></section>',
            ),
        ):
            for fill, want in ((css, "pass"), (plain, "fail")):
                with self.subTest(name, want=want):
                    got = self.finding(
                        "vault.list-header-fill",
                        body,
                        css=fill,
                        parts={"list-header": ".h"},
                    )
                    self.assertEqual(got["answer"], want, got)

    def test_a_list_header_with_no_row_after_it_is_not_judged_866(self):
        for name, body in (
            ("nothing", '<h2 class="h">Fruit</h2>'),
            (
                "a hidden header",
                '<ul><li class="h">Fruit</li><li class="h" hidden>Veg</li></ul>',
            ),
        ):
            with self.subTest(name):
                got = self.finding(
                    "vault.list-header-fill", body, parts={"list-header": ".h"}
                )
                self.assertEqual(got["answer"], "not judged")
                self.assertEqual(got["unjudged"][0]["why"], "no row follows it")

    def test_an_owner_block_is_judged_against_the_pages_footer_892(self):
        css = (
            "body { background: #fff } footer { background: #ddd }"
            " .dark { background: #999 } .darker { background: #555 }"
        )
        links = '<ul><li><a href="/a">Rooms</a></li></ul>'
        plain = '<div class="owner">Run by Acme Ltd</div>'
        same = '<div class="owner" style="background: #ddd">Run by Acme Ltd</div>'
        dark = '<div class="owner dark">Run by Acme Ltd</div>'
        for name, body, want in (
            (
                "the footer's child, on its ground",
                f"<footer>{links}{plain}</footer>",
                "fail",
            ),
            (
                "after the footer, on its ground",
                f"<footer>{links}</footer>{same}",
                "fail",
            ),
            (
                "in a footer inside main, on its ground",
                f"<main><footer>{links}{plain}</footer></main>",
                "fail",
            ),
            ("the footer's child, darker", f"<footer>{links}{dark}</footer>", "pass"),
            (
                "a wrapper's darker fill",
                f'<footer>{links}<div class="dark">{plain}</div></footer>',
                "pass",
            ),
            ("after the footer, darker", f"<footer>{links}</footer>{dark}", "pass"),
            (
                "a contentinfo that is no footer element, on its ground",
                f'<div role="contentinfo" style="background: #ddd">{links}{plain}</div>',
                "fail",
            ),
            *(
                (
                    f"a footer in {tag}, darker still",
                    f'<{tag} open><footer class="darker">By Ann</footer></{tag}>'
                    f"<footer>{links}{dark}</footer>",
                    "pass",
                )
                for tag in (
                    "article",
                    "aside",
                    "section",
                    "nav",
                    "blockquote",
                    "figure",
                    "li",
                    "dialog",
                )
            ),
        ):
            with self.subTest(name):
                got = self.finding(
                    "vault.footer-ground",
                    body,
                    css=css,
                    parts={"owner-block": ".owner"},
                )
                self.assertEqual(got["answer"], want, got)

    def test_a_dark_page_leaves_a_tinted_ground_out_of_its_neutral_set_893(self):
        navy, grey = "oklch(19% 0.02 255)", "oklch(19% 0 0)"
        amber = "oklch(30% 0.04 80)"
        for name, page, ground, want in (
            ("an amber wash on navy", navy, amber, "pass"),
            ("a further neutral level on navy", navy, "oklch(32% 0.02 255)", "fail"),
            ("a blue-grey in navy's own hue", navy, "oklch(30% 0.045 255)", "fail"),
            ("an amber wash on grey", grey, amber, "pass"),
            ("a further grey level on grey", grey, "oklch(32% 0 0)", "fail"),
            (
                "a grey card on a stronger navy",
                "oklch(19% 0.04 255)",
                "oklch(32% 0 0)",
                "fail",
            ),
            ("a pale cream panel on navy", navy, "#f5ecd7", "fail"),
            ("a tinted ground on white", "#fff", "oklch(85% 0.04 80)", "fail"),
        ):
            with self.subTest(name):
                answer, missed = self.missed(
                    "vault.ground-step",
                    '<div class="band">Call 112</div>',
                    css=f"body {{ background: {page} }} .band {{ background: {ground} }}",
                )
                self.assertEqual(
                    (answer, len(missed)), (want, 1 if want == "fail" else 0), missed
                )

    def test_a_side_border_of_1px_is_a_divider_and_a_wider_one_an_accent_895(self):
        body, accents = "", set()
        for side in ("left", "right"):
            thin = f"border-{side}: 1px solid #d4d4d4"
            body += f"""
                <div style="display: flex; height: 300px">
                <nav id="rail-{side}" style="{thin}">Guides</nav>
                <nav id="short-rail-{side}" style="height: 90px; {thin}">Guides</nav>
                </div>
                <table><tr><td id="cell-{side}" style="{thin}">£24</td></tr></table>
                <div id="coloured-{side}" style="border-{side}: 4px solid #1d4ed8">A</div>
                <div id="neutral-{side}" style="border-{side}: 2px solid #d4d4d4">A</div>
                <div id="bordered-card-{side}" style="border: 1px solid #d4d4d4;
                border-{side}: 2px solid #1d4ed8">A</div>"""
            accents |= {
                f"div#{name}-{side}"
                for name in ("coloured", "neutral", "bordered-card")
            }
        self.assertEqual(set(self.missed("vault.side-accent", body)[1]), accents)

    def edgeless(self, header, inputs, css=""):
        body = "".join(
            f'<input id="{name}" type="{kind}" aria-label="A" style="{look}">'
            for name, kind, look in inputs
        )
        answer, missed = self.missed(
            "vault.forced-colour-edges", body, css=css, headers=[header]
        )
        self.assertEqual(answer, "fail")
        return {subject.removeprefix("input#") for subject in missed}

    def test_a_control_misses_its_forced_colours_edge_unless_the_browser_draws_it_897(
        self,
    ):
        restyled = "appearance: none; border: 0"
        missed = self.edgeless(
            "under forced_colours",
            (
                ("native-radio", "radio", "border: 0"),
                ("native-checkbox", "checkbox", "border: 0"),
                ("native-range", "range", "border: 0"),
                ("native-file", "file", "border: 0"),
                (
                    "restyled-bordered",
                    "checkbox",
                    "appearance: none; border: 1px solid",
                ),
                ("restyled-radio", "radio", restyled),
                ("restyled-checkbox", "checkbox", restyled),
                ("restyled-range", "range", restyled),
                ("text", "text", "border: 0"),
                ("bare-file", "file", "border: 0"),
                ("zero-width-file", "file", "border: 0 solid"),
                ("framed-file", "file", "border: 1px solid"),
            ),
            css="""#bare-file::file-selector-button { border: 0 }
            #zero-width-file::file-selector-button { border: 0 solid }
            #framed-file::file-selector-button { border: 0 }""",
        )
        self.assertEqual(
            missed,
            {
                "restyled-radio",
                "restyled-checkbox",
                "restyled-range",
                "text",
                "bare-file",
                "zero-width-file",
            },
        )

    def test_a_shadowed_control_needs_a_border_unless_the_browser_draws_it_897(self):
        native = "border: 0; box-shadow: 0 0 0 1px #767676"
        restyled = f"appearance: none; {native}"
        missed = self.edgeless(
            style.DEFAULT,
            (
                ("native-radio", "radio", native),
                ("native-checkbox", "checkbox", native),
                ("native-range", "range", native),
                ("restyled-radio", "radio", restyled),
                ("restyled-checkbox", "checkbox", restyled),
                ("restyled-range", "range", restyled),
                ("text", "text", native),
                ("file", "file", native),
            ),
        )
        self.assertEqual(
            missed,
            {"restyled-radio", "restyled-checkbox", "restyled-range", "text", "file"},
        )

    def test_a_framed_page_is_area_and_not_colour_in_the_calm_share_894(self):
        routine = "<body style='background: #fde68a'>Routine"

        def framed(css, attrs="", page=routine):
            return (
                f'<iframe srcdoc="{page}" {attrs}'
                f' style="display: block; border: 0; width: 100%; {css}"></iframe>'
            )

        def nav(height, colour, css=""):
            return (
                f'<nav style="height: {height}px; background: {colour}; {css}"></nav>'
            )

        def resized(height):
            return (
                "<script>const frame = document.querySelector('iframe');"
                "new MutationObserver((_, seen) => { seen.disconnect();"
                f" frame.style.height = '{height}' }})"
                ".observe(frame, { attributes: true })</script>"
            )

        frame, screen = framed("height: 600px"), framed("height: 100vh")
        fixed = "position: fixed; inset: 0 0 auto"
        hidden = framed("height: 600px; visibility: hidden")
        policy = (
            "<meta http-equiv='Content-Security-Policy'"
            " content=&quot;style-src 'none'&quot;><body bgcolor='#fde68a'>Routine"
        )
        dialog = (
            "<dialog style='background: #2563eb; width: 100%; height: 100%'>Plan"
            "</dialog><script>document.querySelector('dialog').showModal()</script>"
        )
        reloading = f"{routine}<script>setTimeout(() => location.reload(), 70)</script>"
        drawing = (
            "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg'>"
            "<rect width='100%25' height='100%25' fill='%232563eb'/></svg>"
        )
        for name, body, want in (
            ("a neutral nav over the frame", nav(48, "#f5f5f5") + frame, None),
            ("a coloured nav over the frame", nav(200, "#fde68a") + frame, 0.25),
            (
                "a coloured nav fixed over a frame before it",
                framed("height: 800px") + nav(200, "#2563eb", fixed),
                0.25,
            ),
            (
                "a coloured nav fixed over a frame after it",
                nav(200, "#2563eb", fixed) + framed("height: 800px"),
                0.25,
            ),
            (
                "a neutral nav fixed over a full-screen frame",
                screen + nav(48, "#f5f5f5", fixed),
                None,
            ),
            ("a page that is all frame", screen, None),
            ("a hidden frame on white", f"<div>{hidden}</div>", None),
            (
                "a hidden frame on a colour",
                f'<div style="background: #2563eb">{hidden}</div>'
                '<div style="height: 200px"></div>',
                0.75,
            ),
            (
                "a frame in a shadow root",
                '<div><template shadowrootmode="closed">'
                + framed("height: 600px; transition: all 5s")
                + "</template></div>",
                None,
            ),
            (
                "a framed page that keeps reloading",
                framed("height: 600px", page=reloading),
                None,
            ),
            (
                "a frame of an odd size with round corners",
                framed("height: 333.5px; width: 211.3px; border-radius: 40px"),
                None,
            ),
            (
                "a frame on a page that bars outlines",
                "<style>iframe { outline: 0 !important }</style>" + frame,
                None,
            ),
            (
                "a frame that grows while it is read",
                nav(48, "#f5f5f5") + framed("height: 200px") + resized("2000px"),
                None,
            ),
            (
                "a frame that shrinks while it is read",
                nav(200, "#2563eb") + framed("height: 600px") + resized("100px"),
                0.25,
            ),
            (
                "a framed page whose policy bars injected styles",
                framed("height: 600px", page=policy),
                None,
            ),
            (
                "a framed page with a dialog open",
                framed("height: 600px", page=dialog),
                None,
            ),
            ("a sandboxed frame", framed("height: 600px", "sandbox"), None),
            (
                "the page's own drawing in an object",
                f'<object data="{drawing}" style="display: block; width: 100%;'
                ' height: 200px"></object><div style="height: 600px"></div>',
                0.25,
            ),
        ):
            with self.subTest(name):
                got = self.finding(
                    "vault.calm-colour-share",
                    body,
                    css="body { margin: 0 }",
                    brief={"energy": "calm"},
                )
                self.assertEqual(got["unjudged"], [])
                self.assertEqual(got["answer"], "fail" if want else "pass", got)
                self.assertEqual(
                    [m["value"] for m in got["misses"]], [want] if want else []
                )

    def test_a_footer_with_no_owner_block_declared_is_no_match_892(self):
        links = '<ul><li><a href="/a">Rooms</a></li></ul>'
        for name, body in (
            ("one list of links", f"<footer>{links}</footer>"),
            (
                "links and a copyright line",
                f"<footer>{links}<p>© 2026 Acme</p></footer>",
            ),
        ):
            with self.subTest(name):
                got = self.finding("vault.footer-ground", body)
                self.assertEqual(got["answer"], "no match", got)

    def test_a_measure_is_judged_by_the_unit_its_var_was_authored_in_866(self):
        css = (
            ":root { --rem: 40rem; --px: 640px; --deep: var(--rem);"
            " --deep-px: var(--px); --sum: calc(var(--rem) - 2rem) }"
        )
        for value, want in (
            ("40rem", "pass"),
            ("var(--rem)", "pass"),
            ("var(--deep)", "pass"),
            ("var(--sum)", "pass"),
            ("var(--unset, 40rem)", "pass"),
            ("var(--unset, var(--also-unset, var(--deep)))", "pass"),
            ("min(100%, var(--rem))", "pass"),
            ("640px", "fail"),
            ("var(--px)", "fail"),
            ("var(--deep-px)", "fail"),
            ("var(--unset, 640px)", "fail"),
            ("var(--px, 40rem)", "fail"),
        ):
            for prop in ("max-width", "max-inline-size"):
                with self.subTest(value=value, prop=prop):
                    got = self.missed(
                        "vault.measure-unit",
                        f'<p id="p" style="{prop}: {value}">Text</p>',
                        css=css,
                    )
                    self.assertEqual(got, (want, ["p#p"] if want == "fail" else []))

    def test_a_blocks_hyphenation_switches_on_its_own_width_not_the_viewports_873(self):
        text = "Quiet rooms a short walk from the harbour, with breakfast until noon. "
        cards = "".join(
            f'<div class="card"><p id="{n}">{text * 6}</p></div>' for n in "abc"
        )
        with open(TABLE, encoding="utf8") as fh:
            narrow = re.search(r"define \$hyphenate-under = < (\d+)", fh.read())[1]
        css = (
            "body { margin: 0; font: 16px/1.5 monospace } p { margin: 0; hyphens: manual }"
            " .row { display: grid } .card { container-type: inline-size }"
            " @media (min-width: 900px) { .row { grid-template-columns: repeat(3, 1fr) } }"
        )
        for switch, want in (
            (f"@container (max-width: {narrow}ch)", "pass"),
            ("@media (max-width: 899px)", "fail"),
        ):
            with self.subTest(switch=switch):
                got, _ = self.missed(
                    "vault.hyphens-body",
                    f'<div class="row">{cards}</div>',
                    css=f"{css} {switch} {{ p {{ hyphens: auto }} }}",
                    widths=(320, 800, 1000, 1920),
                )
                self.assertEqual(got, want)

    def test_a_var_is_read_as_the_element_itself_inherits_it_866(self):
        got = self.missed(
            "vault.measure-unit",
            '<p id="wide">Text</p><div style="--m: 640px"><p id="fixed">Text</p></div>',
            css=":root { --m: 40rem } p { max-width: var(--m) }",
        )
        self.assertEqual(got, ("fail", ["p#fixed"]))

    def test_a_registered_length_loses_its_unit_so_is_not_judged_866(self):
        got = self.finding(
            "vault.measure-unit",
            '<p style="max-width: var(--m)">Text</p>',
            css='@property --m { syntax: "<length>"; inherits: true; initial-value: 0px }'
            " :root { --m: 40rem }",
        )
        self.assertEqual(got["answer"], "not judged")
        self.assertIn("--m is registered", got["unjudged"][0]["why"])

    def test_a_distinct_miss_lists_every_value_it_found_866(self):
        radii = rounded_boxes(12, 2, 4, 6, 8, 10)
        listed = "2px; 4px; 6px; 8px; 10px; 12px"
        got = self.finding("vault.radius-scale", radii, headers=[style.DEFAULT])
        (miss,) = got["misses"]
        self.assertEqual((miss["value"], miss["why"]), (6, f"not <= 5: {listed}"))

    def test_a_distinct_miss_names_the_values_wider_widths_add_866(self):
        boxes = rounded_boxes(2, 4, 6, 8, 10, 12)
        for css, note in (
            ("", ""),
            (
                "@media (min-width: 1000px) { div:first-child { border-radius: 14px !important } }",
                "; at 1120 px also 14px",
            ),
        ):
            with self.subTest(css):
                got = self.finding(
                    "vault.radius-scale",
                    boxes,
                    css=css,
                    headers=[style.DEFAULT],
                    widths=(320, 1120, 1600),
                )
                (miss,) = got["misses"]
                self.assertEqual((miss["from"], miss["to"]), (320, 1600))
                self.assertEqual(
                    miss["why"], f"not <= 5: 2px; 4px; 6px; 8px; 10px; 12px{note}"
                )

    def test_an_across_pages_distinct_miss_names_a_page_for_each_value_866(self):
        (self.folder / "other.html").write_text(
            paged(rounded_boxes(8, 10, 12)), encoding="utf8"
        )
        got = self.finding(
            "vault.radius-scale",
            rounded_boxes(2, 4, 6, 8) + '<a href="other.html">Other</a>',
            headers=["across pages"],
        )
        home, other = (
            (self.folder / name).as_uri() for name in ("page.html", "other.html")
        )
        (miss,) = got["misses"]
        self.assertEqual(miss["value"], 6)
        self.assertEqual(
            miss["why"],
            f"not <= 5: 2px on {home}; 4px on {home}; 6px on {home}; 8px on {home};"
            f" 10px on {other}; 12px on {other}",
        )

    def test_a_visually_hidden_thead_is_no_stacked_row_866(self):
        css = (
            "table, tbody, tr, th, td { display: block }"
            ".hidden { position: absolute; clip-path: inset(50%) }"
        )
        head = '<thead class="hidden"><tr><td id="head">Room</td></tr></thead>'
        for cell, want in (
            ('<th scope="row">Garden</th>', ("pass", [])),
            ('<td id="cell">Garden</td>', ("fail", ["td#cell", "td#cell"])),
        ):
            with self.subTest(cell):
                got = self.missed(
                    "vault.stacked-row-header",
                    f"<table>{head}<tbody><tr>{cell}<td>2</td></tr></tbody></table>",
                    css=css,
                )
                self.assertEqual(got, want)

    def test_a_wrapper_is_not_hyphenated_by_the_blocks_nested_in_it_874(self):
        short = "<li>Eggs</li><li>Oats</li><li>Plums</li>"
        nested = f'<li id="in">{TALE}</li>'
        block = f'<p id="in">{TALE}</p>'
        justified = 'style="text-align: justify"'
        for name, body, want in (
            (
                "a heading and a nested list",
                f'<ul><li id="w"><h3>Now</h3><ul>{short}{nested}</ul></li></ul>',
                ["li#in"],
            ),
            (
                "a word and a nested list",
                f'<ul><li id="w">Breakfast<ul>{short}{nested}</ul></li></ul>',
                ["li#in"],
            ),
            (
                "an item's text all in a paragraph",
                f'<ul><li id="w">{block}</li></ul>',
                ["p#in"],
            ),
            (
                "a quotation's text all in a paragraph",
                f'<blockquote id="w">{block}</blockquote>',
                ["p#in"],
            ),
            (
                "a justified item around a hyphenated paragraph",
                f'<ul><li id="w" {justified}><p style="hyphens: auto">{TALE}</p></li></ul>',
                [],
            ),
            (
                "a justified item around a paragraph left whole",
                f'<ul><li id="w" {justified}>{block}</li></ul>',
                ["p#in"],
            ),
            (
                "a block of code",
                '<ul><li id="w">Run<pre>one\ntwo\nthree\nfour</pre></li></ul>',
                [],
            ),
            (
                "a long heading of each level",
                '<ul><li id="w">Now'
                + "".join(f"<h{n}>{TALE}</h{n}>" for n in range(1, 7))
                + "</li></ul>",
                [],
            ),
            (
                "a definition list",
                f'<ul><li id="w">Now<dl><dt>{TALE}</dt><dd id="in">{TALE}</dd></dl></li></ul>',
                ["dd#in"],
            ),
            (
                "a captioned figure and table",
                f'<ul><li id="w">Now<figure><figcaption>{TALE}</figcaption></figure>'
                f"<table><caption>{TALE}</caption><tr><th>{TALE}</th></tr>"
                f'<tr><td id="in">{TALE}</td></tr></table></li></ul>',
                ["td#in"],
            ),
            (
                "a quotation nested in an item",
                f'<ul><li id="w">Now<blockquote id="in">{TALE}</blockquote></li></ul>',
                ["blockquote#in"],
            ),
        ):
            with self.subTest(name):
                _, misses = self.missed("vault.hyphens-body", body, css=UNDER_40_A_LINE)
                self.assertEqual(misses, want)

    def test_an_item_with_long_text_of_its_own_is_still_judged_874(self):
        items = (
            f'<ul><li id="list">{TALE}<ul><li>Eggs</li><li>Oats</li></ul></li>'
            f'<li id="div"><div>{TALE}</div></li>'
            f'<li id="inline"><b>Now</b> <span>{TALE}</span></li></ul>'
        )
        for rid, css in (
            ("vault.hyphens-body", UNDER_40_A_LINE),
            (
                "vault.type-leading",
                "li { line-height: 1.2 } li li { line-height: 1.5 }",
            ),
        ):
            with self.subTest(rid):
                got = self.finding(rid, items, css=css)
                self.assertEqual(
                    {m["subject"] for m in got["misses"]},
                    {"li#list", "li#div > div", "li#inline"},
                )

    def test_a_wrappers_one_line_parts_are_no_narrow_column_874(self):
        long = f"<p>{TALE} {TALE}</p>"
        wrappers = (
            f"<ul><li><div>12 December 2026</div><h2>Rooms</h2>{long}"
            '<div>Four minutes</div><a href="#">Read on</a></li>'
            f"<li><b>Jane Smith</b><br>Director<br>Since March 2019{long}</li>"
            '<li><i style="position: absolute; right: 0">Sold out</i>'
            f'<a href="#">Rooms</a><div>12 December 2026</div>{long}</li></ul>'
            f"<blockquote>{long}Jane Smith<br>Director<br>Harbour Rooms</blockquote>"
        )
        for rid in ("vault.hyphens-body", "vault.type-leading"):
            with self.subTest(rid):
                got = self.finding(
                    rid,
                    wrappers,
                    css="li, blockquote { line-height: 1.7 } h2 { line-height: 1.3 }",
                    widths=(1000,),
                )
                self.assertEqual([m["subject"] for m in got["misses"]], [])

    def test_line_height_is_judged_on_the_block_that_holds_the_text_874(self):
        for name, body, want in (
            (
                "a tight item around a paragraph set right",
                '<ul><li style="line-height: 0.9">'
                f'<p style="line-height: 1.5">{TALE}</p></li></ul>',
                set(),
            ),
            (
                "a loose button around a paragraph",
                '<div role="button" id="b" style="line-height: 2"><p>Book</p></div>',
                {"div#b"},
            ),
        ):
            with self.subTest(name):
                got = self.finding("vault.type-leading", body)
                self.assertEqual({m["subject"] for m in got["misses"]}, want)

    def test_an_item_of_two_lines_takes_no_rule_for_three_from_its_paragraph_874(self):
        items = "".join(
            f'<li style="width: {wide}ch; hyphens: {item}">{TALE[: wide * 7 // 5]}'
            f'<p style="line-height: 1.5; hyphens: {paragraph}">{TALE}</p></li>'
            for wide, item, paragraph in (
                (30, "manual", "auto"),
                (55, "auto", "manual"),
                (80, "auto", "manual"),
            )
        )
        for rid in ("vault.type-leading", "vault.hyphens-body"):
            with self.subTest(rid):
                got = self.finding(
                    rid,
                    f"<ul>{items}</ul>",
                    css="li { font: 16px/1.8 monospace }",
                    widths=(1000,),
                )
                self.assertEqual(got["misses"], [])

    def test_centred_text_counts_an_items_own_lines_and_a_whole_quotation_874(self):
        css = "li, blockquote { text-align: center; margin: 0; width: 240px }"
        two = "Quiet rooms a short walk from the harbour."
        three = f"{two} Breakfast is served until noon."
        for name, body, want in (
            (
                "a card of a heading and three lines",
                f"<ul><li><h3>Rooms</h3><p>{three}</p></li></ul>",
                [],
            ),
            (
                "a card with a long paragraph",
                f'<ul><li><h3>Rooms</h3><p id="in">{TALE}</p></li></ul>',
                ["p#in"],
            ),
            (
                "a quotation of two short paragraphs",
                f'<blockquote id="w"><p>{two}</p><p>{two}</p></blockquote>',
                ["blockquote#w"],
            ),
        ):
            with self.subTest(name):
                self.assertEqual(
                    self.missed("vault.centred-text", body, css=css),
                    ("fail" if want else "pass", want),
                )

    def test_centred_text_is_judged_in_a_caption_a_term_and_a_cell_932(self):
        short = "Quiet rooms by the sea"
        for tag, body in HELD_IN.items():
            for text, align, want in (
                (TALE, "center", ("fail", [f"{tag}#in"])),
                (short, "center", ("pass", [])),
                (TALE, "start", ("pass", [])),
            ):
                with self.subTest(tag, text=text, align=align):
                    got = self.missed(
                        "vault.centred-text",
                        f'<p style="text-align: center">{short}</p>{body % text}',
                        css=f"#in {{ text-align: {align} }}",
                    )
                    self.assertEqual(got, want)
        for tag in ("caption", "th"):
            with self.subTest(tag, align="the browser's own"):
                got = self.missed("vault.centred-text", HELD_IN[tag] % TALE)
                self.assertEqual(got, ("fail", [f"{tag}#in"]))

    def test_hyphens_are_judged_in_a_cell_of_text_and_no_caption_or_term_932(self):
        cell = HELD_IN["td"]
        narrow = cell % TALE
        wide = cell % f"{TALE} {TALE}"
        auto = "hyphens: auto"
        justify = "text-align: justify"
        no_lang = "<script>document.documentElement.removeAttribute('lang')</script>"
        for name, body, css, width, want in (
            ("a narrow cell", narrow, "", 320, ["td#in"]),
            ("a narrow hyphenated cell", narrow, auto, 320, []),
            ("a cell in no language", narrow + no_lang, auto, 320, ["td#in"]),
            ("a wide hyphenated cell", wide, auto, 640, ["td#in"]),
            ("a wide cell", wide, "", 640, []),
            (
                "a justified phrase",
                cell % "Quiet rooms by the sea",
                justify,
                320,
                ["td#in"],
            ),
            ("a justified figure", cell % "020 7946 0018", justify, 320, []),
            *(
                (tag, HELD_IN[tag] % TALE, "", 320, [])
                for tag in ("figcaption", "caption", "dt", "th")
            ),
        ):
            with self.subTest(name):
                _, got = self.missed(
                    "vault.hyphens-body",
                    body,
                    css=f"{UNDER_40_A_LINE} #in {{ {css} }}",
                    widths=(width,),
                )
                self.assertEqual(got, want)

    def test_line_height_is_judged_in_a_term_and_a_cell_that_wrap_932(self):
        two = "Quiet rooms a short walk from the harbour"
        for tag in ("dt", "td", "th"):
            for name, text, height, lang, missed in (
                ("three tight lines", TALE, 0.9, "en", True),
                ("three loose lines", TALE, 1.7, "en", True),
                ("three lines in the band", TALE, 1.5, "en", False),
                ("two tight lines", two, 1.2, "en", True),
                ("two lines", two, 1.35, "en", False),
                ("two lines of German", two, 1.35, "de", True),
                ("two open lines of German", two, 1.45, "de", False),
                ("three lines of German", TALE, 1.5, "de", True),
                ("three open lines of German", TALE, 1.6, "de", False),
                ("one tight line", "Quiet rooms", 1, "en", False),
            ):
                with self.subTest(tag, text=name):
                    _, got = self.missed(
                        "vault.type-leading",
                        f'<div lang="{lang}">{HELD_IN[tag] % text}</div>',
                        css=f"{UNDER_40_A_LINE} dd {{ line-height: 1.6 }} #in {{ line-height: {height} }}",
                    )
                    self.assertEqual(set(got), {f"{tag}#in"} if missed else set())

    def test_a_wide_cells_line_height_takes_the_band_of_its_measure_932(self):
        for tag in ("dt", "td", "th"):
            for width, height, want in (
                (500, 1.35, {f"{tag}#in"}),
                (500, 1.5, set()),
                (500, 1.65, {f"{tag}#in"}),
                (800, 1.35, {f"{tag}#in"}),
                (800, 1.65, set()),
                (800, 1.75, {f"{tag}#in"}),
            ):
                with self.subTest(tag, width=width, height=height):
                    got = self.finding(
                        "vault.type-leading",
                        HELD_IN[tag] % f"{TALE} {TALE}",
                        css=f"{UNDER_40_A_LINE} #in {{ line-height: {height} }}",
                        widths=(width,),
                    )
                    self.assertEqual({m["subject"] for m in got["misses"]}, want)

    def test_the_block_that_sets_a_cells_text_is_the_one_judged_932(self):
        for rid, outer, inner in (
            ("vault.centred-text", "text-align: center", "text-align: left"),
            ("vault.hyphens-body", "hyphens: manual", "hyphens: auto"),
            ("vault.type-leading", "line-height: 1.1", "line-height: 1.5"),
        ):
            for name, on_cell, on_block, want in (
                ("a block set right in a cell set wrong", outer, inner, set()),
                ("a block set wrong in a cell set right", inner, outer, {"div#set"}),
            ):
                with self.subTest(rid, case=name):
                    block = f'<div id="set" style="{on_block}"><b>{TALE}</b></div>'
                    got = self.finding(
                        rid,
                        HELD_IN["td"] % block,
                        css=f"{UNDER_40_A_LINE} #in {{ {on_cell} }}",
                    )
                    self.assertEqual({m["subject"] for m in got["misses"]}, want)

    def test_short_lines_stacked_in_a_cell_are_no_passage_932(self):
        stacks = {
            "blocks": "<div>12</div><div>£90</div><div>2 nights</div><div>3 left</div>",
            "breaks": "Mon<br>Tue<br>Wed<br>Thu<br>Fri",
        }
        css = f"{UNDER_40_A_LINE} #in {{ text-align: center; line-height: 1.1 }}"
        for tag in ("dt", "td", "th"):
            for name, text in stacks.items():
                for rid in ("vault.centred-text", "vault.type-leading"):
                    with self.subTest(tag, text=name, rid=rid):
                        got = self.finding(rid, HELD_IN[tag] % text, css=css)
                        self.assertEqual(got["misses"], [])

    def test_a_wrapper_in_a_cell_is_judged_wherever_the_table_or_figure_sits_932(self):
        wrapper = f'<span id="set">{TALE} {TALE}</span>'
        css = f"{UNDER_40_A_LINE} #set {{ display: block; text-align: center; line-height: 1.1 }}"
        for around in ("<ul><li>%s</li></ul>", "<blockquote>%s</blockquote>"):
            for tag, held in HELD_IN.items():
                for rid, judged in (
                    ("vault.centred-text", HELD_IN),
                    ("vault.type-leading", ("dt", "td", "th")),
                    ("vault.hyphens-body", ("td",)),
                ):
                    with self.subTest(tag, around=around, rid=rid):
                        _, got = self.missed(rid, around % held % wrapper, css=css)
                        self.assertEqual("span#set" in got, tag in judged, got)

    def test_a_cells_own_text_and_its_block_are_each_judged_932(self):
        for own, inner, want in ((1.1, 1.5, {"td#in"}), (1.5, 1.1, {"div#set"})):
            with self.subTest(own=own, inner=inner):
                block = f'{TALE}<div id="set" style="line-height: {inner}">{TALE} {TALE}</div>'
                got = self.finding(
                    "vault.type-leading",
                    HELD_IN["td"] % block,
                    css=f"{UNDER_40_A_LINE} #in {{ line-height: {own} }}",
                )
                self.assertEqual({m["subject"] for m in got["misses"]}, want)

    def test_two_short_passages_in_a_cell_are_not_one_long_one_932(self):
        two = "We rose at dawn and walked the long road down"
        css = f"{UNDER_40_A_LINE} #in {{ line-height: 1.7; hyphens: manual }}"
        for tag in ("dt", "td", "th"):
            for rid in ("vault.type-leading", "vault.hyphens-body"):
                with self.subTest(tag, rid=rid):
                    got = self.finding(rid, HELD_IN[tag] % f"{two}<br>{two}", css=css)
                    self.assertEqual(got["misses"], [])

    def test_text_a_cell_holds_under_another_name_is_not_the_cells_932(self):
        prose = {"p", "li", "dd", "blockquote"}
        headings = {"h1", "h2", "h3", "h4", "h5", "h6"}
        captions, cells = {"figcaption", "caption"}, {"dt", "th"}
        inside = {"li": "<ul>%s</ul>", "dd": "<dl>%s</dl>", "dt": "<dl>%s</dl>"}
        inside |= {"th": "<table><tr>%s</tr></table>", "caption": "<table>%s</table>"}
        inside |= {"figcaption": "<figure>%s</figure>"}
        held = "".join(
            inside.get(name, "%s")
            % f'<{name} id="own-{name}">{TALE} {TALE}<span id="set-{name}">{TALE} {TALE}</span></{name}>'
            for name in sorted(
                prose | headings | captions | cells | {"pre", "code", "button"}
            )
        )
        held += f'<div role="button" id="own-role">{TALE}<span id="set-role">{TALE}</span></div>'
        css = f"{UNDER_40_A_LINE} #in * {{ line-height: 1.1; text-align: center; white-space: normal }}"
        for rid, own, wrapped in (
            ("vault.centred-text", prose | captions | cells, captions | cells | {"li"}),
            ("vault.type-leading", prose | headings | captions | cells, cells | {"li"}),
            ("vault.hyphens-body", prose, {"li"}),
        ):
            with self.subTest(rid):
                _, got = self.missed(
                    rid, HELD_IN["td"] % held, css=f"{css} span {{ display: block }}"
                )
                names = {n.split("#")[-1] for n in got}
                self.assertEqual(
                    names, {f"own-{n}" for n in own} | {f"set-{n}" for n in wrapped}
                )

    def test_a_cell_with_no_words_to_hyphenate_is_not_asked_to_932(self):
        for name, text in (
            (
                "an email address",
                "bookings@harbour-rooms.example " * 5,
            ),
            ("a word after an address", "bookings@harbour-rooms.example tel " * 5),
            ("account numbers", "GB29 NWBK 6016 1331 9268 19 " * 5),
            ("a command", f"<code>{TALE}</code>"),
            ("a command after a word", f"Type <code>{TALE}</code> here"),
            ("Japanese", "朝食は七時から十時まで食堂で出します。" * 6),
            ("Arabic", "يقدم الإفطار حتى الظهر في القاعة " * 6),
        ):
            with self.subTest(name):
                got = self.finding(
                    "vault.hyphens-body",
                    HELD_IN["td"] % text,
                    css=f"{UNDER_40_A_LINE} #in {{ overflow-wrap: anywhere }}",
                )
                self.assertEqual(got["misses"], [])

    def test_a_caption_of_many_lines_keeps_the_caption_line_height_932(self):
        for tag in ("figcaption", "caption"):
            for height, want in ((1.35, []), (1.5, [f"{tag}#in"])):
                with self.subTest(tag, height=height):
                    _, got = self.missed(
                        "vault.type-leading",
                        HELD_IN[tag] % TALE,
                        css=f"#in {{ line-height: {height} }}",
                    )
                    self.assertEqual(got, want)

    def test_a_wrappers_alignment_is_not_counted_beside_its_paragraphs_874(self):
        for align, want in (("start", "pass"), ("end", "fail")):
            with self.subTest(align):
                got = self.finding(
                    "vault.alignment-count",
                    f'<section><p style="text-align: start">{TALE}</p>'
                    '<ul style="text-align: center"><li>'
                    f'<p style="text-align: {align}">{TALE}</p></li></ul></section>',
                )
                self.assertEqual(got["answer"], want)

    def test_a_long_quotation_in_a_paragraph_needs_no_balance_874(self):
        for text, want in (
            (f"{TALE} {TALE}", ("pass", [])),
            ("Quiet rooms.", ("fail", ["blockquote#w"])),
        ):
            with self.subTest(text):
                got = self.missed(
                    "vault.text-wrap",
                    f'<blockquote id="w"><p>{text}</p></blockquote>',
                    css="p { text-wrap: pretty }",
                )
                self.assertEqual(got, want)

    def test_a_table_column_is_the_grid_column_its_cells_are_drawn_in_904(self):
        head = '<tr><th>Room</th><th>Bed</th><th class="n">Nights</th><th class="n">Price</th></tr>'
        two = '<td class="n">3</td><td class="n">£40</td>'
        row = f"<tr><td>Garden</td><td>Twin</td>{two}</tr>"
        for name, body, want in (
            (
                "a cell across two columns, and an empty number cell",
                f'{head}{row}<tr><td colspan="2">Whole house</td><td class="n">3</td><td class="n"></td></tr>',
                [],
            ),
            (
                "an empty cell in a text column",
                f'{head}{row}<tr><td>Attic</td><td class="n"> &nbsp; </td>{two}</tr>',
                [],
            ),
            (
                "a right-aligned text cell, alone in its column",
                '<tr><td class="n" id="w">None</td></tr>',
                ["td#w"],
            ),
            (
                "a cell down two rows",
                f'{head}<tr><td rowspan="2">Garden</td><td>Twin</td>{two}</tr><tr><td>Double</td>{two}</tr>',
                [],
            ),
            (
                "a cell down the rest of its section, then another section",
                f'<tbody>{head}<tr><td rowspan="0">Garden</td><td>Twin</td>{two}</tr>'
                f"<tr><td>Double</td>{two}</tr></tbody><tbody>{row}</tbody>",
                [],
            ),
            (
                "a cell across two columns, and a column that is not drawn",
                f"<tr><td>Garden</td><td hidden>Sea</td><td>Twin</td>{two}</tr>"
                f'<tr><td colspan="2">Attic</td>{two}</tr>',
                [],
            ),
            (
                "a cell down two rows, the row between them not drawn",
                f'{head}<tr><td rowspan="2">Garden</td><td>Twin</td>{two}</tr>'
                f"<tr hidden><td>Sea</td>{two}</tr><tr><td>Double</td>{two}</tr>",
                [],
            ),
            (
                "a mixed column after a cell across two",
                f'{head}{row}<tr><td colspan="2">Attic</td><td>None</td><td class="n">£40</td></tr>',
                ["table#t column 3"],
            ),
            (
                "a mixed column beside a cell down two rows",
                f'{head}<tr><td rowspan="2">Garden</td><td>Twin</td>{two}</tr>'
                '<tr><td>Double</td><td>None</td><td class="n">£40</td></tr>',
                ["table#t column 3"],
            ),
            (
                "a total across a text and a number column",
                f'{head}{row}<tr><td>Total</td><td class="n" colspan="2">£120</td><td class="n">£40</td></tr>',
                [],
            ),
            (
                "a total across a number and a text column",
                '<tr><td>Garden</td><td class="n">£40</td><td>Paid</td></tr>'
                '<tr><td>Total</td><td class="n" colspan="2">£120</td></tr>',
                [],
            ),
            (
                "a full-width note over a number column",
                f'<tr><td class="n">1</td><td>Garden</td>{two}</tr><tr><td colspan="4">Upstairs</td></tr>',
                [],
            ),
            (
                "a number across more columns than text ones are drawn",
                '<tr><td>Garden</td><td>Twin</td></tr><tr><td class="n" colspan="100">£120</td></tr>',
                ["table#t column 1"],
            ),
            (
                "a text heading across two number columns",
                f'<tr><th>Room</th><th>Bed</th><th colspan="2">Stay</th></tr>{row}',
                ["table#t column 3"],
            ),
        ):
            with self.subTest(name):
                _, misses = self.missed(
                    "vault.table-align",
                    f'<table id="t">{body}</table>',
                    css="th, td { text-align: start } .n { text-align: end }",
                )
                self.assertEqual(misses, want)

    def test_a_column_is_judged_on_the_text_it_draws_and_the_edge_it_sits_at_936(self):
        sr = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%)"
        css = (
            ":where(th, td:not([align])) { text-align: start } .n { text-align: end }"
            f" .r {{ text-align: right }} .l {{ text-align: left }} .sr {{ {sr} }}"
        )
        head = "<tr><th>Room</th><th class=n>Price</th></tr>"
        price = "<tr><td>Garden</td><td class=n>£40</td></tr>"

        def cell(text, side="n"):
            return f'{head}{price}<tr><td>Attic</td><td class="{side}" id="c">{text}</td></tr>'

        column = ["table#t column 2"]

        def column_of(*cells):
            return head + "".join(
                f'<tr><td>Attic</td><td class="n">{text}</td></tr>' for text in cells
            )

        for name, body, want, *direction in (
            ("a zero-width space", cell("&#8203;", ""), []),
            ("a soft hyphen", cell("&shy;", ""), []),
            ("visually-hidden text", cell('<span class="sr">none</span>', ""), []),
            (
                "hidden text",
                cell('<span style="visibility: hidden">none</span>', ""),
                [],
            ),
            (
                "a number beside visually-hidden text",
                cell('£55<span class="sr"> a night</span>', ""),
                ["td#c", *column],
            ),
            ("a dash", cell("&mdash;"), []),
            ("N/A", cell("N/A"), []),
            ("a word", cell("Free"), []),
            ("a dash set against its numbers", cell("&mdash;", ""), column),
            (
                "a label in a number column",
                "<tr><th>Item</th><th>Note</th><th class=n>Rate</th><th class=n>Amount</th></tr>"
                "<tr><td>Bed</td><td>Twin</td><td class=n>£40</td><td class=n>£80</td></tr>"
                "<tr><td colspan=2></td><td class=n>Total</td><td class=n>£80</td></tr>",
                [],
            ),
            (
                "a text cell right-aligned in a text column",
                f'{head}{price}<tr><td class="n" id="c">Attic</td><td class=n>£40</td></tr>',
                ["td#c", "table#t column 1"],
            ),
            (
                "a word across a text and a number column",
                f'{head}{price}<tr><td class="n" colspan="2" id="c">Attic</td></tr>',
                ["td#c"],
            ),
            (
                "a left heading over cells at the start",
                "<tr><th class=l>Room</th></tr><tr><td>Attic</td></tr>",
                [],
            ),
            ("right and end", cell("£55", "r"), []),
            (
                "a zero-width space inside a number",
                cell("£5&#8203;5", ""),
                ["td#c", *column],
            ),
            ("text at no size", cell('<span style="font-size: 0">x</span>', ""), []),
            (
                "text set off the page",
                cell('<div style="text-indent: -9999px">x</div>', ""),
                [],
            ),
            (
                "the body of a closed details",
                cell("<details><summary>£55</summary>a night</details>", ""),
                ["td#c", *column],
            ),
            (
                "a number in a box of no display",
                cell('<span style="display: contents">£55</span>', ""),
                ["td#c", *column],
            ),
            ("numbers in two blocks", cell("<div>4</div><div>0</div>", ""), column),
            (
                "a text column with one number",
                '<tr><td class=n id="a">Gas</td></tr><tr><td class=n>3</td></tr><tr><td class=n id="b">Yes</td></tr>',
                ["td#a", "td#b"],
            ),
            (
                "two numbers beside Free and N/A",
                column_of("£40", "£50", "Free", "N/A"),
                [],
            ),
            ("two dashes under one price", column_of("£40", "&mdash;", "&mdash;"), []),
            (
                "a word across a number column",
                column_of("£40", "&mdash;") + "<tr><td colspan=2>Upstairs</td></tr>",
                [],
            ),
            (
                "two heading rows over a number column",
                "<tr><th>Stay</th><th class=n>Per night</th></tr>"
                + column_of("£40", "&mdash;"),
                [],
            ),
            ("a dash under a bare thousand", column_of("1200", "&mdash;"), []),
            ("a dash under a unit", column_of("12 kg", "&mdash;"), []),
            ("a dash under another currency", column_of("40 €", "&mdash;"), []),
            *(
                (f"a dash under {amount}", column_of(amount, "&mdash;"), [])
                for amount in (
                    "1&nbsp;200",
                    "45 mins",
                    "2 nights",
                    "US$40",
                    "CHF 40",
                    "40&deg;C",
                    "10:30",
                    "£40/night",
                    "£40.00*",
                    "(£40)",
                    "-40%",
                )
            ),
            (
                "a word under dates",
                '<tr><td class=n>3 Jan</td></tr><tr><td class=n>4 Feb</td></tr><tr><td class=n id="c">TBC</td></tr>',
                ["td#c"],
            ),
            (
                "text of its own direction set left",
                "<tr><td class=l>Anna Reid</td></tr><tr><td class=l dir=auto>&#1513;&#1500;&#1493;&#1501;</td></tr>",
                [],
            ),
            (
                "a heading opposite a number of its own direction",
                "<tr><th class=l>Price</th></tr><tr><td class=n dir=ltr>40</td></tr>",
                ["table#t column 1"],
                "rtl",
            ),
            (
                "numbers at the start, right to left",
                "<tr><th>Price</th></tr><tr><td>£40</td></tr>",
                [],
                "rtl",
            ),
            (
                "text past the left of a right-to-left box",
                '<tr><td class=l id="c"><div style="position: absolute; left: -3000px; width: 3500px; text-align: left">Attic</div></td></tr>',
                ["td#c"],
                "rtl",
            ),
            (
                "text of its own direction",
                "<tr><td>Anna Reid</td></tr><tr><td dir=auto>&#1513;&#1500;&#1493;&#1501;</td></tr>",
                [],
            ),
            (
                "an align of center",
                '<tr><td align="center">4 2</td></tr><tr><td style="text-align: center">4 2</td></tr>',
                [],
            ),
            (
                "align attributes",
                '<tr><td align="left">Garden</td><td align="right">£40</td></tr>'
                "<tr><td>Attic</td><td class=n>£55</td></tr>",
                [],
            ),
            (
                "left against start, right to left",
                "<tr><th class=l>Room</th></tr><tr><td>Attic</td></tr>",
                ["table#t column 1"],
                "rtl",
            ),
            (
                "words all set left, right to left",
                '<tr><td class=l id="c">Attic</td></tr>',
                ["td#c"],
                "rtl",
            ),
            (
                "numbers at the end, right to left",
                "<tr><th class=l>Price</th></tr><tr><td class=l>£40</td></tr><tr><td class=n>£55</td></tr>",
                [],
                "rtl",
            ),
        ):
            with self.subTest(name):
                _, misses = self.missed(
                    "vault.table-align",
                    f'<table id="t" dir="{(direction or ["ltr"])[0]}">{body}</table>',
                    css=css,
                )
                self.assertEqual(misses, want)

    def test_an_align_attribute_centres_text_as_its_keyword_does_936(self):
        self.answers(
            "vault.text-align",
            {("", '<p align="center">Quiet rooms</p>'): "pass"},
        )

    def answer_and_reads(self, rid, body, css="", *, parts=None):
        got = self.finding(rid, body, css=css, parts=parts, widths=(1024,))
        return got["answer"], {m["read"] for m in got["misses"] + got["unjudged"]}

    def reads(self, rid, cases, *, parts=None, css=""):
        for name, (body, more, answer, reads) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    self.answer_and_reads(rid, body, css + more, parts=parts),
                    (answer, reads),
                )

    def test_small_coloured_text_takes_a_strong_dark_step_948(self):
        chroma, light = "style:color as oklch-c", "style:color as oklch-l"

        def line(colour, size="16px", weight=400):
            return f'<div style="color: {colour}; font-size: {size}; font-weight: {weight}">Late</div>'

        weak, strong, pale = "#4f7f7a", "#b91c1c", "#e08070"
        self.reads(
            "vault.text-colour-strength",
            {
                "weak": (line(weak), "", "fail", {chroma}),
                "strong": (line(strong), "", "pass", set()),
                "light": (line("#ef4444"), "", "fail", {light}),
                "just too light": (line("#8b5cf6"), "", "fail", {light}),
                "weak, just under 24px": (line(weak, "23px"), "", "fail", {chroma}),
                "light, just under 24px": (
                    line("#ef4444", "23px"),
                    "",
                    "fail",
                    {light},
                ),
                "weak, bold and large": (line(weak, "19px", 700), "", "pass", set()),
                "weak and large": (line(weak, "24px"), "", "pass", set()),
                "pale and large": (line(pale, "24px"), "", "fail", {"contrast"}),
                "pale, bold and large": (
                    line(pale, "19px", 700),
                    "",
                    "fail",
                    {"contrast"},
                ),
                "at 7:1": (line("#1a5a54"), "", "no match", set()),
                "grey": (line("#767676"), "", "no match", set()),
                "on dark": (
                    f'<div style="background: #111">{line(weak)}</div>',
                    "",
                    "no match",
                    set(),
                ),
                "a link in running text": (
                    f'<p>See <a href="#" style="color: {weak}">the rooms</a>.</p>',
                    "",
                    "no match",
                    set(),
                ),
                "a link laid out beside other words": (
                    f'<div style="display: flex"><b>Manta</b><a href="#" style="color: {weak}">Rooms</a></div>',
                    "",
                    "fail",
                    {chroma},
                ),
                "a link beside the name in a menu": (
                    f'<nav><b>Manta</b> <a href="#" style="color: {weak}">Rooms</a></nav>',
                    "",
                    "fail",
                    {chroma},
                ),
                "a link after a paragraph": (
                    f'<div><p>Two beds.</p><a href="#" style="color: {weak}">Read more</a></div>',
                    "",
                    "fail",
                    {chroma},
                ),
                "a link after a field": (
                    f'<div>Password <input> <a href="#" style="color: {weak}">Forgot it?</a></div>',
                    "",
                    "fail",
                    {chroma},
                ),
                "a link in bold in running text": (
                    f'<p>See <b><a href="#" style="color: {weak}">the rooms</a></b>.</p>',
                    "",
                    "no match",
                    set(),
                ),
                "a link in a menu": (
                    f'<nav><a href="#" style="color: {weak}">Rooms</a> <a href="#" style="color: #000">Book</a></nav>',
                    "",
                    "fail",
                    {chroma},
                ),
            },
        )

    def test_each_status_keeps_its_hue_in_each_scheme_948(self):
        kinds = ("error", "warning", "success", "information", "emergency")
        parts = {f"status-{k}": f".{k}" for k in kinds}
        fill, edge, icon = (f"paint:{k} as oklch-h" for k in ("fill", "edge", "icon"))

        def mark(kind, css="", inside=""):
            return f'<div class="{kind}" style="{css}">{inside}</div>'

        def svg(colour):
            return f'<svg width="20" height="20"><circle cx="9" cy="9" r="9" fill="{colour}"/></svg>'

        red, amber, orange = "#dc2626", "#ffc107", "#d97706"
        green, blue = "#16a34a", "#2563eb"
        error = mark("error", f"background: {red}")
        picture = "<img alt='' width=20 height=20 src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22/>'>"
        self.reads(
            "vault.status-hue",
            {
                "each in its hue": (
                    error
                    + mark("warning", f"background: {amber}")
                    + mark("success", "", svg(green))
                    + mark("information", f"border: 1px solid {blue}"),
                    "",
                    "pass",
                    set(),
                ),
                "a green fill": (
                    mark("error", f"background: {green}"),
                    "",
                    "fail",
                    {fill},
                ),
                "a green edge on a pale tint": (
                    mark(
                        "error", f"background: #fee2e2; border-left: 4px solid {green}"
                    ),
                    "",
                    "fail",
                    {edge},
                ),
                "a green dot": (
                    mark(
                        "error",
                        "",
                        f'<i class="dot" style="background: {green}"></i> Late',
                    ),
                    ".dot { display: inline-block; width: 8px; height: 8px }",
                    "fail",
                    {icon},
                ),
                "a green bar beside it": (
                    mark("error", "", "Late"),
                    f".error::before {{ content: ''; background: {green} }}",
                    "fail",
                    {icon},
                ),
                "a green glyph": (
                    mark("error", "", f'<i style="color: {green}">&#xe001;</i> Late'),
                    "",
                    "fail",
                    {icon},
                ),
                "a green tick beside it": (
                    mark("error", "", "Late"),
                    f".error::before {{ content: '\\2713'; color: {green} }}",
                    "fail",
                    {icon},
                ),
                "words in a font stack that names a symbol font": (
                    mark(
                        "warning",
                        "color: #854d0e; font-family: system-ui, 'Segoe UI Symbol'",
                        "Late",
                    ),
                    "",
                    "no match",
                    set(),
                ),
                "a glyph of an icon font": (
                    mark(
                        "error",
                        "",
                        f"<i style=\"color: {green}; font-family: 'Material Icons'\">error</i> Late",
                    ),
                    "",
                    "fail",
                    {icon},
                ),
                "an arrow in its words": (
                    mark("error", f"color: {blue}", "<b>\u2192</b>"),
                    "",
                    "no match",
                    set(),
                ),
                "an emoji": (
                    mark("error", "", "<i>&#x26a0;&#xfe0f;</i> Late"),
                    "",
                    "no match",
                    set(),
                ),
                "a tall green bar": (
                    mark(
                        "error",
                        "",
                        f'<i style="display: block; width: 4px; height: 90px; background: {green}"></i>',
                    ),
                    "",
                    "fail",
                    {icon},
                ),
                "a divider between its words": (
                    mark(
                        "error",
                        "",
                        '<i style="display: block; height: 1px; background: #999"></i>',
                    ),
                    "",
                    "no match",
                    set(),
                ),
                "an icon in an image file and a grey border": (
                    mark("error", "border: 1px solid #9ca3af", picture),
                    "",
                    "not judged",
                    {"paint:icon"},
                ),
                "a green ring": (
                    mark("error", f"box-shadow: 0 0 0 2px {green}", "Late"),
                    "",
                    "fail",
                    {edge},
                ),
                "a soft green shadow": (
                    mark("error", f"box-shadow: 0 0 9px 2px {green}", "Late"),
                    "",
                    "no match",
                    set(),
                ),
                "a green outline": (
                    mark("error", f"outline: 2px solid {green}", "Late"),
                    "",
                    "fail",
                    {edge},
                ),
                "an icon in an image file": (
                    mark("error", "background: #fee2e2", picture),
                    "",
                    "not judged",
                    {"paint:icon"},
                ),
                "a picture in a red banner": (
                    mark("error", f"background: {red}", picture),
                    "",
                    "pass",
                    set(),
                ),
                "words alone": (
                    mark("error", "color: #b91c1c", "Late"),
                    "",
                    "no match",
                    set(),
                ),
                "grey in the dark scheme alone": (
                    '<div class="error">Late</div>',
                    f".error {{ background: {red} }}"
                    + DARK % ".error { background: #777 }",
                    "fail",
                    {"paint:strongest as oklch-c"},
                ),
                "a dark card with red words": (
                    '<div class="error">Late</div>',
                    ".error { color: #b91c1c }"
                    + DARK % ".error { background: #1f2937; color: #f87171 }",
                    "no match",
                    set(),
                ),
                "a red icon": (mark("success", "", svg(red)), "", "fail", {icon}),
                "a button's own icon": (
                    mark(
                        "error",
                        f"background: {red}",
                        f"<button>{svg(blue)}</button>",
                    ),
                    "",
                    "pass",
                    set(),
                ),
                "a grey error": (
                    mark("error", "background: #777"),
                    "",
                    "fail",
                    {"paint:strongest as oklch-c"},
                ),
                "grey information": (
                    mark("information", "background: #777"),
                    "",
                    "no match",
                    set(),
                ),
                "a pale tint alone": (
                    mark("error", "background: #dcfce7"),
                    "",
                    "no match",
                    set(),
                ),
                "a yellow icon on white": (
                    mark("warning", "", svg(amber)),
                    "",
                    "fail",
                    {icon},
                ),
                "an orange icon on white": (
                    mark("warning", "", svg(orange)),
                    "",
                    "pass",
                    set(),
                ),
                "a yellow icon on a dark ground": (
                    f'<div style="background: #111">{mark("warning", "", svg(amber))}</div>',
                    "",
                    "pass",
                    set(),
                ),
                "purple in the dark scheme alone": (
                    '<div class="information"></div>',
                    f".information {{ background: {blue}; height: 9px }}"
                    + DARK % ".information { background: #7c3aed }",
                    "fail",
                    {fill},
                ),
                "an emergency": (
                    error + mark("emergency", "background: #7f1d1d; color: white"),
                    "",
                    "pass",
                    set(),
                ),
                "an emergency lighter than the error": (
                    error + mark("emergency", "background: #ef4444; color: white"),
                    "",
                    "fail",
                    {"paint:fill as oklch-l"},
                ),
                "an emergency with black text": (
                    error + mark("emergency", "background: #7f1d1d; color: black"),
                    "",
                    "fail",
                    {"style:color as hex"},
                ),
                "an emergency in blue": (
                    error + mark("emergency", "background: #1e3a8a; color: white"),
                    "",
                    "fail",
                    {fill},
                ),
                "an emergency with no fill": (
                    error + mark("emergency", "color: white"),
                    "",
                    "fail",
                    {"style:background-color as alpha"},
                ),
            },
            parts=parts,
        )

    def test_a_switch_is_read_in_both_its_states_948(self):
        action = '<button class="go">Book</button>'

        def hidden(on="", attrs=""):
            return f'<label class="s"><input type="checkbox" {on} {attrs}><span class="t"></span></label>'

        def tracks(off="#767676", on="#1d4ed8"):
            return (
                ".s input { position: absolute; opacity: 0 } .go { background: #1d4ed8 }"
                ".t { display: inline-block; width: 44px; height: 24px; border-radius: 12px;"
                f" background: {off}; transition: background 9s }}"
                f" input:checked + .t {{ background: {on} }}"
            )

        def scripted(checked, look=""):
            return f'<button role="switch" aria-checked="{checked}" class="b {look}"></button>'

        by_script = (
            ".b { width: 44px; height: 24px; border: 0; background: #767676 }"
            " .b.on, .b[data-state=checked] { background: #1d4ed8 }"
        )
        contrast, off, on = (
            "switch-contrast",
            "switch:off as oklch-c",
            "switch:on as hex",
        )
        self.reads(
            "vault.switch-on",
            {
                "the action colour": (hidden() + action, tracks(), "pass", set()),
                "success green": (
                    hidden() + action,
                    tracks(on="#15803d"),
                    "pass",
                    set(),
                ),
                "another colour": (
                    hidden() + action,
                    tracks(on="#7c3aed"),
                    "fail",
                    {on},
                ),
                "a red": (hidden() + action, tracks(on="#dc2626"), "fail", {on}),
                "a grey": (hidden() + action, tracks(on="#555"), "fail", {on}),
                "faint on": (
                    hidden("checked"),
                    tracks(on="#86efac"),
                    "fail",
                    {contrast},
                ),
                "tinted off": (
                    hidden("checked"),
                    tracks(off="#93c5fd"),
                    "fail",
                    {off},
                ),
                "set by an attribute": (
                    '<button role="switch" aria-checked="false" data-state="unchecked" class="b"></button>',
                    by_script,
                    "pass",
                    set(),
                ),
                "set by a script": (
                    scripted("false"),
                    by_script,
                    "not judged",
                    {contrast},
                ),
                "set by a script, and shown by another": (
                    scripted("false") + scripted("true", "on"),
                    by_script,
                    "pass",
                    set(),
                ),
                "with no fill": (
                    '<button role="switch" aria-checked="true" style="background: none">On</button>',
                    "",
                    "not judged",
                    {contrast, off},
                ),
                "disabled": (
                    hidden(attrs="disabled"),
                    tracks(on="#86efac"),
                    "no match",
                    set(),
                ),
                "one of two action colours": (
                    hidden()
                    + action
                    + '<button class="go" style="background: #fff">Book</button>',
                    tracks(),
                    "pass",
                    set(),
                ),
                "faint by its opacity": (
                    hidden(),
                    tracks(on="#15803d") + ".s input:checked + .t { opacity: 0.4 }",
                    "fail",
                    {contrast},
                ),
                "drawn before its label": (
                    '<input type="checkbox" id="late" class="gone"><label for="late" class="l">Late</label>',
                    ".gone { display: none } .l::before { content: ''; display: inline-block; width: 44px;"
                    " height: 24px; border-radius: 12px; background: #767676 }"
                    " .gone:checked + .l::before { background: #86efac }",
                    "fail",
                    {contrast},
                ),
                "after the page fades in": (
                    f'<main style="animation: f 0.1s both">{hidden()}</main>{action}',
                    tracks() + "@keyframes f { from { opacity: 0 } to { opacity: 1 } }",
                    "pass",
                    set(),
                ),
                "filled by a gradient": (
                    hidden(),
                    tracks(on="linear-gradient(#15803d, #166534)"),
                    "not judged",
                    {contrast, off},
                ),
                "a wide faint one": (
                    hidden(attrs="role='switch'"),
                    tracks(on="#86efac") + ".t { width: 120px !important }",
                    "fail",
                    {contrast},
                ),
                "one drawn too wide to find": (
                    hidden(attrs="role='switch'"),
                    tracks() + ".t { width: 300px !important }",
                    "not judged",
                    {contrast, off},
                ),
                "a checkbox beside a count": (
                    '<label><input type="checkbox" class="box"> Pool <b class="count">24</b></label>',
                    ".box { appearance: none; width: 16px; height: 16px; border: 1px solid }"
                    " .count { display: inline-block; width: 32px; height: 20px; border-radius: 10px; background: #e5e7eb }",
                    "no match",
                    set(),
                ),
                "a day picked by its chip": (
                    '<label class="s"><input type="checkbox"><span class="t">Mon</span></label>',
                    tracks(on="#86efac"),
                    "no match",
                    set(),
                ),
                "a square checkbox": (
                    hidden(),
                    tracks(on="#86efac") + ".t { width: 24px !important }",
                    "no match",
                    set(),
                ),
                "a wide square-cornered checkbox": (
                    '<label class="s"><input type="checkbox"><span class="t"></span></label>',
                    tracks(on="#86efac") + ".t { border-radius: 0 !important }",
                    "no match",
                    set(),
                ),
                "a pill with no switch role": (
                    '<label class="s"><input type="checkbox"><span class="t"></span></label>',
                    tracks(on="#86efac"),
                    "fail",
                    {contrast},
                ),
                "the browser's own": (
                    '<input type="checkbox" role="switch">',
                    "",
                    "no match",
                    set(),
                ),
            },
            parts={"primary-action": ".go"},
        )

    def test_a_switchs_track_is_no_page_ground_948(self):
        track = '<span style="display: inline-block; width: 44px; height: 24px; background: #767676"></span>'
        pill = track.replace("height: 24px", "height: 24px; border-radius: 12px")
        self.reads(
            "vault.ground-step",
            {
                "a track": (
                    f'<label><input type="checkbox" role="switch" class="gone">{track}</label>'
                    f'<button role="switch" style="background: #fff">{track}</button>',
                    ".gone { position: absolute; opacity: 0 }",
                    "no match",
                    set(),
                ),
                "a pill with no switch role": (
                    f'<label><input type="checkbox" class="gone">{pill}</label>',
                    ".gone { position: absolute; opacity: 0 }",
                    "no match",
                    set(),
                ),
                "the switch itself": (
                    '<label><input type="checkbox" role="switch" class="own"></label>',
                    ".own { appearance: none; width: 44px; height: 24px; background: #767676 }",
                    "no match",
                    set(),
                ),
                "a band after a switch": (
                    f'<label><input type="checkbox" role="switch" class="gone">{track}</label>'
                    '<section style="background: #999; height: 200px">Rooms</section>',
                    ".gone { position: absolute; opacity: 0 }",
                    "fail",
                    {"page-contrast"},
                ),
                "a pill beside the browser's own switch": (
                    f'<label><input type="checkbox" role="switch">{pill}</label>',
                    "",
                    "fail",
                    {"page-contrast"},
                ),
                "a band": (track, "", "fail", {"page-contrast"}),
            },
        )

    def test_switches_are_on_in_one_colour_across_the_site_948(self):
        switch = '<label><input type="checkbox" role="switch"></label>'

        def look(on):
            return (
                "input { appearance: none; width: 44px; height: 24px; background: #767676 }"
                f" input:checked {{ background: {on} }}"
            )

        for other, answer in (("#15803d", "pass"), ("#166534", "fail")):
            with self.subTest(other):
                (self.folder / "other.html").write_text(
                    paged(switch, look(other)), encoding="utf8"
                )
                got = self.finding(
                    "vault.switch-on",
                    switch + '<a href="other.html">Other</a>',
                    css=look("#15803d"),
                    headers=["across pages"],
                )
                self.assertEqual(got["answer"], answer, got)

    def test_reading_a_switch_leaves_it_as_it_was_948(self):
        body = (
            '<label><input type="checkbox" role="switch" checked></label>'
            '<button role="switch" aria-checked="true" data-state="checked"><i data-checked></i></button>'
        )
        css = "input { appearance: none; width: 44px; height: 24px; background: #555 }"
        rules = style.probe.parse("A | all css:[role=switch] | switch:on | present")
        page = BROWSER.new_page()
        self.addCleanup(page.close)
        page.set_content(paged(body, css))
        state = "[document.body.innerHTML, document.querySelector('input').checked, document.adoptedStyleSheets.length]"
        before = page.evaluate(state)
        style.probe.read(page, rules)
        self.assertEqual(page.evaluate(state), before)

    def test_a_browsers_own_control_takes_the_action_colour_948(self):
        same, clear = "style:accent-color as hex", "accent-contrast"
        box, bar = '<input type="checkbox">', '<progress value="0.5"></progress>'
        action = '<button class="go">Book</button>'
        go = ".go { background: #1d4ed8 }"
        self.reads(
            "vault.native-accent",
            {
                "unset": (box, "", "fail", {"style:accent-color"}),
                "unset on a bar": (bar, "", "fail", {"style:accent-color"}),
                "the action colour, written another way": (
                    box + bar + action,
                    go + "html { accent-color: rgb(11.3725% 30.5882% 84.7059%) }",
                    "pass",
                    set(),
                ),
                "another colour": (
                    box + action,
                    go + "html { accent-color: #15803d }",
                    "fail",
                    {same},
                ),
                "another colour on a bar": (
                    bar + action,
                    go + "html { accent-color: #15803d }",
                    "fail",
                    {same},
                ),
                "one of two action colours": (
                    box
                    + action
                    + '<button class="go" style="background: #fff">Book</button>',
                    go + "html { accent-color: #1d4ed8 }",
                    "pass",
                    set(),
                ),
                "faint": (box, "html { accent-color: #fbbf24 }", "fail", {clear}),
                "faint on a bar": (
                    bar,
                    "html { accent-color: #fbbf24 }",
                    "fail",
                    {clear},
                ),
                "faint in the dark scheme alone": (
                    box,
                    "html { accent-color: #1e3a8a }" + DARK % "",
                    "fail",
                    {clear},
                ),
                "lighter in the dark scheme": (
                    box + action,
                    go
                    + "html { accent-color: #1d4ed8 }"
                    + DARK % "html { accent-color: #60a5fa }",
                    "pass",
                    set(),
                ),
                "drawn by the page": (
                    '<input type="checkbox" style="appearance: none">'
                    '<progress style="background: #eee"></progress>'
                    '<input type="checkbox" disabled>',
                    "",
                    "no match",
                    set(),
                ),
            },
            parts={"primary-action": ".go"},
        )

    def test_a_skeleton_is_a_faint_grey_in_every_colour_it_shows_948(self):
        least, most = "shade:least", "shade:most"
        tint, chroma = "shade:saturation", "shade:chroma"

        def block(css):
            return f'<div class="k" style="{css}"></div>'

        self.reads(
            "vault.skeleton-colour",
            {
                "a grey": (block("background: #e5e5e5"), "", "pass", set()),
                "a strong grey": (block("background: #aaa"), "", "fail", {most}),
                "a grey too faint": (block("background: #fcfcfc"), "", "fail", {least}),
                "a status tint": (
                    block("background: #fecaca"),
                    "",
                    "fail",
                    {tint, chroma},
                ),
                "a pale violet": (block("background: #d8d0e8"), "", "fail", {chroma}),
                "a cream": (block("background: #f7f1e6"), "", "pass", set()),
                "after the page fades in": (
                    f'<main style="animation: f 0.1s both">{block("background: #e5e5e5")}</main>',
                    "@keyframes f { from { opacity: 0 } to { opacity: 1 } }",
                    "pass",
                    set(),
                ),
                "in a group hidden after loading": (
                    f'<div style="opacity: 0">{block("background: #e5e5e5")}</div>',
                    "",
                    "pass",
                    set(),
                ),
                "a pale status tint": (
                    block("background: #fef2f2"),
                    "",
                    "fail",
                    {tint},
                ),
                "a blue grey": (block("background: #cbd5e1"), "", "pass", set()),
                "too faint by its opacity": (
                    block("background: #ccc; opacity: 0.05"),
                    "",
                    "fail",
                    {least},
                ),
                "a strong grey under a light opacity": (
                    block("background: #aaa; opacity: 0.4"),
                    "",
                    "pass",
                    set(),
                ),
                "a pulse on the group": (
                    f'<div style="animation: p 1s infinite">{block("background: #e5e5e5")}</div>',
                    "@keyframes p { 50% { opacity: 0.1 } }",
                    "fail",
                    {least},
                ),
                "a shimmer's own keyframes": (
                    '<div class="k over"></div>',
                    ".k { background: #e5e5e5 } .over::after { content: ''; animation: p 1s infinite }"
                    " @keyframes p { 50% { background-color: #888 } }",
                    "fail",
                    {most},
                ),
                "a shimmer at a low opacity": (
                    '<div class="k over"></div>',
                    ".k { background: #e5e5e5 } .over::after { content: ''; background: #888; opacity: 0.1 }",
                    "pass",
                    set(),
                ),
                "hidden after loading": (
                    block("background: #aaa; display: none"),
                    "",
                    "fail",
                    {most},
                ),
                "a shimmer": (
                    block("background: linear-gradient(90deg, #e5e5e5, #f4f4f4)"),
                    "",
                    "pass",
                    set(),
                ),
                "a shimmer to the ground": (
                    block("background: linear-gradient(90deg, #e5e5e5, #fff)"),
                    "",
                    "fail",
                    {least},
                ),
                "a shimmer laid over it": (
                    '<div class="k over"></div>',
                    ".k { background: #e5e5e5 } .over::after { content: '';"
                    " background: linear-gradient(90deg, transparent, rgb(0 0 0 / 0.5)) }",
                    "fail",
                    {most},
                ),
                "a pulse that fades out": (
                    block("background: #e5e5e5; animation: p 1s infinite"),
                    "@keyframes p { 50% { opacity: 0.1 } }",
                    "fail",
                    {least},
                ),
                "a pulse to a colour": (
                    block("background: #e5e5e5; animation: p 1s infinite"),
                    "@keyframes p { 50% { background-color: #fecaca } }",
                    "fail",
                    {tint, chroma},
                ),
                "a tinted grey in the dark scheme": (
                    '<div class="k"></div>',
                    ".k { background: #e5e5e5; height: 9px }"
                    + DARK % ".k { background: #1e293b }",
                    "pass",
                    set(),
                ),
                "a colour in the dark scheme alone": (
                    '<div class="k"></div>',
                    ".k { background: #e5e5e5; height: 9px }"
                    + DARK % ".k { background: #2a2350 }",
                    "fail",
                    {chroma},
                ),
                "an outline": (
                    block("border: 1px solid #ccc"),
                    "",
                    "not judged",
                    {least, most, tint, chroma},
                ),
            },
            parts={"skeleton": ".k"},
            css=".k { height: 20px }",
        )

    def test_a_selection_sets_both_colours_clear_of_each_ground_948(self):
        words = "<p>Quiet <b>rooms</b></p>"
        band = '<div style="background: #bfdbfe">Late arrivals</div>'
        self.reads(
            "vault.selection-colour",
            {
                "both": (
                    words,
                    "::selection { background: #bfdbfe; color: #111 }",
                    "pass",
                    set(),
                ),
                "both, by a variable": (
                    words,
                    ":root { --t: #bfdbfe } ::selection { background: var(--t); color: #111 }",
                    "pass",
                    set(),
                ),
                "both, by two rules": (
                    words,
                    "p::selection, p *::selection { background: #bfdbfe }"
                    " p::selection, p *::selection { color: #111 }",
                    "pass",
                    set(),
                ),
                "its own text colour, set again": (
                    words,
                    "p { color: #111 } ::selection { background: #bfdbfe; color: #111 }",
                    "pass",
                    set(),
                ),
                "a text colour on no fill": (
                    words,
                    "::selection { background: transparent; color: #dc2626 }",
                    "fail",
                    {"selection-set"},
                ),
                "none": (words, "p { color: #333 }", "no match", set()),
                "none, on words whose colour is forced": (
                    '<p class="forced">Quiet rooms</p><p>by the sea</p>',
                    ".forced { color: #333 !important }",
                    "no match",
                    set(),
                ),
                "none, beside words forced inline before them": (
                    '<p style="color: #333 !important">Quiet rooms</p><p>by the sea</p>',
                    "",
                    "no match",
                    set(),
                ),
                "none, beside words forced inline after them": (
                    '<p>Quiet rooms</p><p style="color: #333 !important">by the sea</p>',
                    "",
                    "no match",
                    set(),
                ),
                "a fill alone, on words whose colour is forced": (
                    words,
                    "p { color: #111 !important } ::selection { background: #bfdbfe }",
                    "fail",
                    {"selection-set"},
                ),
                "a fill alone": (
                    words,
                    "::selection { background: #bfdbfe }",
                    "fail",
                    {"selection-set"},
                ),
                "a fill alone, by a variable": (
                    words,
                    ":root { --t: #bfdbfe } ::selection { background: var(--t) }",
                    "fail",
                    {"selection-set"},
                ),
                "a text colour alone": (
                    words,
                    "::selection { color: #111 }",
                    "fail",
                    {"selection-set"},
                ),
                "faint text": (
                    words,
                    "::selection { background: #bfdbfe; color: #60a5fa }",
                    "fail",
                    {"selection-contrast"},
                ),
                "lost on one ground": (
                    words + band,
                    "::selection { background: #bfdbfe; color: #111 }",
                    "fail",
                    {"selection-distance"},
                ),
                "lost on the dark ground alone": (
                    words,
                    "::selection { background: #1c1c1c; color: #fff }" + DARK % "",
                    "fail",
                    {"selection-distance"},
                ),
                "a see-through tint": (
                    words,
                    "::selection { background: rgb(0 90 255 / 0.25); color: #111 }",
                    "pass",
                    set(),
                ),
                "no rule": (words, "", "no match", set()),
            },
        )

    def missed_figures(self, numeric, body):
        css = f"body {{ font-variant-numeric: {numeric} }}"
        return set(self.missed("vault.figures", body, css=css)[1])

    def test_a_space_up_to_8px_takes_a_2px_step_and_a_larger_one_4px_791(self):
        sizes = {"two": 2, "five": 5, "six": 6, "eight": 8, "ten": 10, "twelve": 12}
        off_step = {"five", "ten"}
        for prop in (
            "padding-top",
            "padding-left",
            "margin-top",
            "row-gap",
            "column-gap",
        ):
            for sign in ("", "-") if prop == "margin-top" else ("",):
                with self.subTest(prop=prop, sign=sign):
                    body = "".join(
                        f'<p id="{name}" style="{prop}: {sign}{px}px">Text</p>'
                        for name, px in sizes.items()
                    )
                    _, missed = self.missed("vault.spacing-step", body)
                    self.assertEqual(
                        {subject.split(" on ")[0] for subject in missed},
                        {f"p#{name}" for name in off_step},
                    )

    def test_proportional_figures_miss_on_a_value_and_not_in_a_sentence_891(self):
        cells = "".join(f'<td id="{n}">{t}</td>' for n, t in AT_THE_CUT_OFF.items())
        got = self.missed_figures(
            "normal",
            f"""<table><tr><td id="sentence">{SENTENCE}</td>
            <td id="wrapped-sentence"><p>{SENTENCE}</p></td>
            <td id="phrases"><ul><li>5 sets</li><li>8 reps</li><li>90 s rest</li></ul></td>
            <td id="amount">£12.50</td><td id="wrapped-amount"><p>£12.50</p></td>
            <td id="weight">12 kg</td><td id="date">22 Dec 2026</td>{cells}</tr></table>
            <output id="total">42</output><div id="found" aria-live="polite">3 results</div>
            <p id="status" aria-live="polite">3 results</p>
            <p id="news" aria-live="polite">{SENTENCE}</p>""",
        )
        self.assertEqual(
            got,
            {
                "td#amount",
                "td#wrapped-amount",
                "td#weight",
                "td#date",
                "td#twelve",
                "td#squared",
                "output#total",
                "div#found",
                "p#status",
            },
        )

    def test_tabular_figures_miss_in_a_sentence_and_not_on_a_value_891(self):
        lines = "".join(f'<p id="{n}">{t}</p>' for n, t in AT_THE_CUT_OFF.items())
        got = self.missed_figures(
            "tabular-nums",
            f"""<table><tr><td><p id="amount">£12.50</p></td>
            <td><p id="in-a-cell">{SENTENCE}</p></td></tr></table>
            <p id="alone">{SENTENCE}</p>
            <p id="status" aria-live="polite">3 results</p>{lines}""",
        )
        self.assertEqual(got, {"p#in-a-cell", "p#alone", "p#thirteen", "p#japanese"})

    def test_old_style_figures_miss_on_a_cells_value_and_not_its_sentence_891(self):
        got = self.missed_figures(
            "oldstyle-nums tabular-nums",
            f"""<table><tr><td id="amount">£12.50</td>
            <td id="sentence">{SENTENCE}</td></tr></table>""",
        )
        self.assertEqual(got, {"td#amount"})


class Cases(RecordsOnAPage):
    """test/style_cases, one test per record."""


# RecordsOnAPage's own tests run once, under its name
for name in [n for n in dir(RecordsOnAPage) if n.startswith("test_")]:
    setattr(Cases, name, None)


def _run_cases(rid):
    def test(self):
        for case in CASES[rid]:
            run = {k: v for k, v in case.items() if k != "want"}
            run.setdefault("widths", (320, 1024))
            with self.subTest(body=case["body"], css=case["css"]):
                got = self.finding(rid, **run)
                self.assertEqual(got["answer"], case["want"], got)

    return test


for rid in CASES:
    setattr(Cases, "test_" + re.sub(r"\W", "_", rid), _run_cases(rid))


class Guard(unittest.TestCase):
    def test_every_record_passes_fails_and_leaves_out_a_case_1037(self):
        short = [
            rid
            for rid in table_ids()
            if not OUTCOMES <= {c["want"] for c in CASES.get(rid, ())}
        ]
        self.assertEqual(sorted(short), sorted(SHORT))

    def test_every_case_is_of_a_record_the_table_answers_1037(self):
        self.assertLessEqual(set(CASES), set(table_ids()))


class AcrossPages(unittest.TestCase):
    def ran(self, *args):
        with tempfile.TemporaryDirectory() as folder:
            site = pathlib.Path(folder, "site")
            site.mkdir()
            table = pathlib.Path(folder, "pages.table")
            table.write_text(
                "across pages\n"
                "S | css:p where authored:padding-top matches . | style:padding-top"
                " | multiple of 4px\n",
                encoding="utf8",
            )
            (site / "index.html").write_text(
                paged(
                    '<p id="own" style="padding-top: 5px">Own</p>'
                    '<a href="linked.html">Linked</a>'
                ),
                encoding="utf8",
            )
            (site / "linked.html").write_text(
                paged('<p id="linked" style="padding-top: 3px">Linked</p>'),
                encoding="utf8",
            )
            with localhost.served(directory=site) as url:
                proc = child.run(
                    [
                        sys.executable,
                        SCRIPT,
                        f"{url}/index.html",
                        "--out",
                        folder,
                        "--table",
                        str(table),
                        *SWEEP,
                        *args,
                    ],
                    timeout=RUN_TIMEOUT_S,
                )
            self.assertEqual(proc.returncode, 1, proc.stderr)
            got = json.loads(
                pathlib.Path(folder, "style.json").read_text(encoding="utf8")
            )
        (found,) = got["findings"]
        subjects = [m["subject"].split(" on ")[0] for m in found["misses"]]
        return subjects, got["across_pages"], proc.stdout

    def test_a_run_reads_every_linked_page_and_says_so_866(self):
        subjects, read, printed = self.ran()
        self.assertEqual((subjects, read), (["p#own", "p#linked"], "site"))
        self.assertIn("across pages: every page the page's links reach", printed)

    def test_one_page_reads_only_the_page_given_and_says_so_866(self):
        subjects, read, printed = self.ran("--one-page")
        self.assertEqual((subjects, read), (["p#own"], "page"))
        self.assertIn("across pages: only the page given (--one-page)", printed)

    def test_a_linked_page_that_does_not_load_leaves_the_site_unjudged_795(self):
        class HangsUp(localhost.QuietFiles):
            def send_head(self):
                return None if self.path == "/gone.html" else super().send_head()

        blocks = style.parse(
            "across pages\nS | css:p | style:padding-top | multiple of 4px\n"
            "\ntype sizes\nT | site-sizes | <= 9\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "index.html").write_text(
                paged('<p>Own</p><a href="gone.html">Gone</a>'), encoding="utf8"
            )
            with localhost.served(HangsUp, folder) as url:
                found, _ = style.run(
                    BROWSER,
                    f"{url}/index.html",
                    blocks,
                    widths=[],
                    heights=conditions.HEIGHTS,
                    parts={},
                    brief={},
                    timeout=runner.LOAD_TIMEOUT_MS,
                )
        for _, (f,) in found:
            with self.subTest(f["id"]):
                self.assertEqual(f["answer"], "not judged")
                self.assertTrue(
                    all(u["subject"].endswith("/gone.html") for u in f["unjudged"])
                )

    def test_a_drawing_and_an_error_page_set_no_sizes_795(self):
        drawing = '<svg xmlns="http://www.w3.org/2000/svg"><text>Map</text></svg>'
        blocks = style.parse("type sizes\nT | site-sizes | <= 1\n")
        with tempfile.TemporaryDirectory() as folder:
            site = pathlib.Path(folder)
            (site / "map.svg").write_text(drawing, encoding="utf8")
            (site / "index.html").write_text(
                '<!doctype html><title>Home</title><p style="font-size: 18px">Own'
                ' <a href="map.svg">Map</a> <a href="none.html">None</a>',
                encoding="utf8",
            )
            with localhost.served(directory=folder) as url:
                pages, unread = style.cross.crawl(
                    BROWSER,
                    f"{url}/index.html",
                    read=style.cross.body_sizes,
                    timeout=runner.LOAD_TIMEOUT_MS,
                )
                found, _ = style.run(
                    BROWSER,
                    f"{url}/index.html",
                    blocks,
                    widths=[],
                    heights=conditions.HEIGHTS,
                    parts={},
                    brief={},
                    timeout=runner.LOAD_TIMEOUT_MS,
                )
        self.assertEqual((len(pages), unread), (3, []))
        bodies = style.cross.readings(pages, next(iter(pages)))
        self.assertEqual([b["body"] for b in bodies.values()], [18, None])
        ((_, (f,)),) = found
        self.assertEqual(f["answer"], "pass", f)


class ScrollReveals(unittest.TestCase):  # #929
    def answers(self, table, on_seen, css=""):
        blocks = style.parse(table)
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "p.html")
            page.write_text(
                paged(
                    '<p id="top">Some text at the top</p><section><p id="late">Some late text</p></section>'
                    "<script>new IntersectionObserver((seen) => { for (const s of seen)"
                    f" {on_seen}; }}).observe(document.querySelector('section'));</script>",
                    "p { font-size: 16px } #late { font-size: 40px }"
                    " section { margin-top: 3000px; opacity: 0 } .in { opacity: 1 }"
                    + css,
                ),
                encoding="utf8",
            )
            found, _ = style.run(
                BROWSER,
                page.as_uri(),
                blocks,
                widths=[320],
                heights=conditions.HEIGHTS,
                parts={},
                brief={},
                timeout=runner.LOAD_TIMEOUT_MS,
            )
        ((_, (f,)),) = found
        return f

    ONCE = "if (s.isIntersecting) s.target.classList.add('in')"
    WHILE_SEEN = "s.target.classList.toggle('in', s.isIntersecting)"
    THEN_GONE = (
        "if (s.isIntersecting) { s.target.classList.add('in');"
        " setTimeout(() => s.target.remove(), 200) }"
    )
    TABLES = {
        "at every width": "A | css:p | style:font-size | <= 16px",
        "across pages": "across pages\nA | css:p | style:font-size | <= 16px",
        "distinct across pages": "across pages\nA | css:p | distinct style:font-size | <= 1",
        "site sizes": "type sizes\nA | site-sizes | <= 1",
        "largest size": "type sizes\nA | largest | <= 30px",
    }

    def test_every_block_judges_text_an_observer_reveals(self):
        for name, table in self.TABLES.items():
            with self.subTest(name):
                f = self.answers(table, self.ONCE)
                self.assertEqual((f["answer"], f["unjudged"]), ("fail", []))

    def test_every_block_lists_text_drawn_only_while_in_view(self):
        for name, table in self.TABLES.items():
            with self.subTest(name):
                f = self.answers(table, self.WHILE_SEEN)
                self.assertEqual((f["answer"], f["misses"]), ("not judged", []))
                for held in f["unjudged"]:
                    self.assertIn("p#late", held["subject"])
                    self.assertEqual(held["why"], style.reveal.SEEN_ONCE)

    def test_every_block_lists_text_the_page_removes_once_passed(self):
        for name, table in self.TABLES.items():
            with self.subTest(name):
                f = self.answers(table, self.THEN_GONE)
                self.assertEqual((f["answer"], f["misses"]), ("not judged", []))
                self.assertIn("p#late", f["unjudged"][0]["subject"])

    def test_a_linked_page_that_never_ends_is_listed_and_the_rest_answered(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            unittest.mock.patch.object(conditions, "SCREENS_MOST", 5),
        ):
            home = pathlib.Path(folder, "index.html")
            home.write_text(paged('<p>Home <a href="feed.html">Feed</a></p>'), "utf8")
            pathlib.Path(folder, "feed.html").write_text(
                paged(
                    "<p>Feed</p><footer>End</footer><script>"
                    "new IntersectionObserver(([s], self) => { if (!s.isIntersecting) return;"
                    " const more = document.createElement('div'); more.style.height = '9000px';"
                    " s.target.before(more); self.unobserve(s.target); self.observe(s.target); })"
                    ".observe(document.querySelector('footer'))</script>"
                ),
                "utf8",
            )
            for table in (
                "across pages\nA | css:p | style:color | present",
                "type sizes\nA | site-sizes | <= 1",
            ):
                with self.subTest(table):
                    found, _ = style.run(
                        BROWSER,
                        home.as_uri(),
                        style.parse(table),
                        widths=[320],
                        heights=conditions.HEIGHTS,
                        parts={},
                        brief={},
                        timeout=runner.LOAD_TIMEOUT_MS,
                    )
                    ((_, (f,)),) = found
                    self.assertEqual((f["answer"], f["misses"]), ("not judged", []))
                    for held in f["unjudged"]:
                        self.assertTrue(held["subject"].endswith("feed.html"))
                        self.assertIn("not read: runs past 5 screens", held["why"])

    def test_a_linked_page_that_never_ends_still_has_its_links_followed(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            unittest.mock.patch.object(conditions, "SCREENS_MOST", 5),
        ):
            for name, body in {
                "index": '<p>Home <a href="feed.html">Feed</a></p>',
                "feed": '<p><a href="deep.html">Deep</a></p><script>addEventListener('
                "'scroll', () => { const more = document.createElement('div');"
                " more.style.height = '9000px'; document.body.append(more); })</script>"
                '<div style="height: 3000px"></div>',
                "deep": '<p style="font-size: 40px">Deep words</p>',
            }.items():
                pathlib.Path(folder, f"{name}.html").write_text(paged(body), "utf8")
            home = pathlib.Path(folder, "index.html").as_uri()
            ((_, (f,)),), _ = style.run(
                BROWSER,
                home,
                style.parse("across pages\nA | css:p | style:font-size | <= 20px"),
                widths=[320],
                heights=conditions.HEIGHTS,
                parts={},
                brief={},
                timeout=runner.LOAD_TIMEOUT_MS,
            )
        self.assertEqual(f["answer"], "fail")
        self.assertIn("deep.html", f["misses"][0]["subject"])
        self.assertIn("feed.html", f["unjudged"][0]["subject"])

    def test_a_linked_page_with_a_failed_face_is_judged_whether_or_not_it_scrolls(self):
        for script in ("", "<script>addEventListener('scroll', () => {})</script>"):
            with self.subTest(script), tempfile.TemporaryDirectory() as folder:
                home = pathlib.Path(folder, "index.html")
                home.write_text(paged('<p>Home <a href="two.html">Two</a></p>'), "utf8")
                pathlib.Path(folder, "two.html").write_text(
                    paged(
                        '<p id="big">Some big text</p>' + script,
                        "@font-face { font-family: Gone; src: url(gone.woff2) }"
                        " #big { font: 40px Gone }",
                    ),
                    "utf8",
                )
                ((_, (f,)),), _ = style.run(
                    BROWSER,
                    home.as_uri(),
                    style.parse("across pages\nA | css:p | style:font-size | <= 20px"),
                    widths=[320],
                    heights=conditions.HEIGHTS,
                    parts={},
                    brief={},
                    timeout=runner.LOAD_TIMEOUT_MS,
                )
                self.assertEqual(f["answer"], "fail")

    def test_a_compare_lists_text_drawn_only_while_in_view_on_either_side(self):
        table = "compare scheme={} scheme={}\nA | css:p | style:color | same"
        for first, second in (("light", "dark"), ("dark", "light")):
            for name, css in {
                "both": "",
                "one": "@media (prefers-color-scheme: dark) { section { display: none } }",
            }.items():
                with self.subTest(name, first=first):
                    f = self.answers(table.format(first, second), self.WHILE_SEEN, css)
                    self.assertEqual((f["answer"], f["misses"]), ("not judged", []))
                    (held,) = f["unjudged"]
                    self.assertEqual(held["why"], style.reveal.SEEN_ONCE)


class Records(unittest.TestCase):
    def test_every_record_the_table_answers_names_this_script(self):
        records = read_records()
        for rid in table_ids():
            with self.subTest(rid):
                self.assertIn(rid, records)
                self.assertEqual(records[rid].get("answered-by"), "script")
                self.assertRegex(records[rid].get("script", ""), r"^check-style\.py ")

    def test_type_size_output_rounds_each_table_threshold_up(self):
        """#514."""
        output = read_records()["vault.type-size"]["output"]
        with open(TABLE, encoding="utf8") as fh:
            rules = [
                r
                for b in style.parse(fh.read())
                for r in b.rules
                if r.id == "vault.type-size" and r.must.op == ">="
            ]
        thresholds = collections.defaultdict(dict)
        for r in rules:
            _, selection, read, _ = r.line.split(" | ")
            ((px, _),) = r.must.values
            thresholds[selection][read] = px
        self.assertEqual(len(thresholds), 2)
        for selection, by_read in thresholds.items():
            with self.subTest(selection):
                base = by_read["style:font-size"]
                ratio = by_read["style:font-size times xheight"] / base
                self.assertIn(
                    f"max({base:g}, {base:g} × {ratio:g} ÷ xheight) px, rounded up",
                    output,
                )


class Table(unittest.TestCase):
    def test_a_name_may_stand_on_a_longer_one_defined_above_it_960(self):
        (block,) = style.parse(
            "define $long-name = css:p\ndefine $mid = $long-name, b\nA | $mid | tag | = p\n"
        )
        self.assertEqual(block.rules[0].select.text, "css:p, b")

    def test_a_block_under_each_scheme_runs_in_both_948(self):
        line = "%s | css:p | text | present\n"
        blocks = style.parse(line % "A" + "under each scheme\n" + line % "B")
        self.assertEqual(
            [(b.header, b.given, [r.id for r in b.rules]) for b in blocks],
            [
                (style.DEFAULT, {}, ["A"]),
                (style.DEFAULT, {}, ["B"]),
                ("under scheme=dark", {"scheme": "dark"}, ["B"]),
            ],
        )

    def test_a_bad_table_names_its_line(self):
        for text, why in (
            ("A | css:p | $gap | = 0", r"line 1: \$gap is not defined above"),
            ("at 640-320\nA | css:p | text | present", "line 1: at wants LOW-HIGH"),
            (
                "under dusk\nA | css:p | text | present",
                "line 1: 'dusk' is no condition",
            ),
            ("when energy\nA | css:p | text | present", "line 1: when wants KEY=VALUE"),
            (
                "compare scheme=dark\nA | css:p | text | present",
                "line 1: compare wants two",
            ),
            (
                "compare scheme=light scheme=dark\nA | css:p | style:color | = red",
                "line 2: a compare line's MUST is same",
            ),
            (
                "across pages\nA | css:p | style:color | = body style:color",
                "line 2: across pages pools values",
            ),
            ("# only a comment", "the table holds no rule"),
        ):
            with self.subTest(text):
                self.assertRaisesRegex(style.TableError, why, style.parse, text)

    def test_a_define_and_the_blocks_reach_their_lines(self):
        blocks = style.parse(
            "define $p = css:p\n"
            "A | $p | text | present\n"
            "at 320-640\nB | $p | text | present\n"
            "under scheme=dark print\nC | $p | text | present\n"
            "end\nD | $p | text | present"
        )
        got = [(b.header, b.span, b.given, [r.id for r in b.rules]) for b in blocks]
        self.assertEqual(
            got,
            [
                ("page as it loads", None, {}, ["A"]),
                ("at 320-640", (320, 640), {}, ["B"]),
                (
                    "under scheme=dark print",
                    None,
                    {"scheme": "dark", "print_media": True},
                    ["C"],
                ),
                ("page as it loads", None, {}, ["D"]),
            ],
        )
        self.assertEqual(blocks[0].rules[0].select.text, "css:p")

    def test_a_when_block_waits_on_its_brief(self):
        blocks = style.parse("when energy=calm\nA | css:body | text | present")
        kwargs = {"widths": [320], "heights": (), "parts": {}, "timeout": 1}
        ran, _ = style.run(None, "about:blank", blocks, brief={}, **kwargs)
        self.assertEqual(
            [f["answer"] for _, found in ran for f in found], ["not judged"]
        )
        ran, _ = style.run(
            None, "about:blank", blocks, brief={"energy": "loud"}, **kwargs
        )
        self.assertEqual(ran, [])

    def test_only_the_blocks_that_run_are_counted_834(self):
        blocks = style.parse(
            "when energy=calm\nA | css:body | text | present\n"
            "end\nat 320-640\nB | css:body | text | present\n"
            "end\nC | css:body | text | present"
        )

        out, groups, across = style.plan(blocks, widths=[1000], brief={})
        self.assertEqual(
            [[r.block.rules[0].id for r in readers] for readers in groups], [["C"]]
        )
        self.assertEqual(across, [])
        self.assertEqual([f["id"] for found in out.values() for f in found], ["A"])

    def test_blocks_under_one_condition_share_one_sweep_833(self):
        blocks = style.parse(
            "A | css:body | text | present\n"
            "end\nunder scheme=dark\nB | css:body | text | present\n"
            "end\nC | css:p | text | present\n"
            "at 320-640\nD | css:p | text | present\n"
            "compare scheme=light scheme=dark\nE | css:p | text | same\n"
            "across pages\nF | css:p | text | present"
        )
        _, groups, across = style.plan(blocks, widths=[600, 1000], brief={})
        self.assertEqual(
            [
                [(r.block.rules[0].id, r.given, r.side, r.span) for r in readers]
                for readers in groups
            ],
            [
                [
                    ("A", {}, 0, [600, 1000]),
                    ("C", {}, 0, [600, 1000]),
                    ("D", {}, 0, [600]),
                    ("E", {"scheme": "light"}, 0, [600, 1000]),
                ],
                [
                    ("B", {"scheme": "dark"}, 0, [600, 1000]),
                    ("E", {"scheme": "dark"}, 1, [600, 1000]),
                ],
            ],
        )
        self.assertEqual([b.rules[0].id for b in across], ["F"])

    def test_a_line_on_an_undeclared_part_drops_out(self):
        (block,) = style.parse(
            "A | part:hero | text | present\n"
            "B | css:p | style:width | > all of (part:card) style:width\n"
            "C | css:p | text | present"
        )
        kept = style.without(block, {"hero": ".hero"})
        self.assertEqual([r.id for r in kept.rules], ["A", "C"])

    def test_the_worst_answer_wins_across_blocks(self):
        blocks = style.parse(
            "A | css:p | text | present\nat 320-640\nA | css:p | text | present"
        )
        found = style.merged(
            [
                (
                    blocks[0],
                    [{"id": "A", "answer": "pass", "misses": [], "unjudged": []}],
                ),
                (
                    blocks[1],
                    [
                        {
                            "id": "A",
                            "answer": "fail",
                            "misses": [{"x": 1}],
                            "unjudged": [],
                        }
                    ],
                ),
            ]
        )
        self.assertEqual(
            found,
            [
                {
                    "id": "A",
                    "answer": "fail",
                    "misses": [{"x": 1, "block": "at 320-640"}],
                    "unjudged": [],
                }
            ],
        )


if __name__ == "__main__":
    child.main()
