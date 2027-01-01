import collections
import contextlib
import functools
import io
import glob
import hashlib
import itertools
import json
import os
import pathlib
import re
import sys
import tempfile
import threading
import typing
import unittest
from unittest import mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path
from progress_lines import counted, ticks  # noqa: E402
import localhost  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
RULES = os.path.join(HERE, "..", "plugin", "skills", "design-critique", "rules")


sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

dom = siblings.load(SCRIPTS, "check-dom.py")
runner = siblings.load(SCRIPTS, "runner.py")
FIXTURES = pathlib.Path(HERE, "fixtures", "probe").resolve()
FAULT = FIXTURES / "dom-fault.html"
CLEAN = FIXTURES / "dom-clean.html"
FAULT_ONE = FIXTURES / "dom-fault-one.html"
CLEAN_ONE = FIXTURES / "dom-clean-one.html"
MISSING_FAULT = FIXTURES / "dom-missing-fault.html"
MISSING_CLEAN = FIXTURES / "dom-missing-clean.html"
HEAD_FAULT = FIXTURES / "dom-head-fault.html"
HEAD_CLEAN = FIXTURES / "dom-head-clean.html"
HEAD_FAULT_ONE = FIXTURES / "dom-head-fault-one.html"
PARTS_FILE = FIXTURES / "dom-parts.json"
with open(dom.TABLE, encoding="utf8") as fh:
    BLOCKS = dom.parse(fh.read())
with open(PARTS_FILE, encoding="utf8") as fh:
    PARTS = dom.probe.declared_parts(fh.read())[0]
RECORDS = list(dict.fromkeys(r.id for b in BLOCKS for r in b.rules))
HEAD_RECORDS = [
    "vault.served-html",
    "vault.meta-description",
    "vault.share-tags",
    "vault.canonical",
    "vault.json-ld",
]
BODY_RECORDS = [r for r in RECORDS if r not in HEAD_RECORDS]
MARKED = ("data-fault", "data-fault-absent")
SWEPT = {}
# measured: 5.1-5.3 s a fault-page run at load 9.9, #454
PROGRAM_S = 60


def site(page, missing, status):

    class Handler(localhost.QuietFiles):
        @typing.override
        def do_GET(self):
            path = self.path.split("?")[0]
            if path != "/" and (FIXTURES / path.lstrip("/")).is_file():
                return super().do_GET()
            body = (page if path == "/" else missing).read_bytes()
            self.send_response(200 if path == "/" else status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    return localhost.served(Handler, FIXTURES)


SITE_PAGES = {
    "fault": (FAULT, MISSING_FAULT, 200),
    "clean": (CLEAN, MISSING_CLEAN, 404),
    "fault-one": (FAULT_ONE, MISSING_CLEAN, 404),
    "clean-one": (CLEAN_ONE, MISSING_CLEAN, 404),
    "head-fault": (HEAD_FAULT, MISSING_CLEAN, 404),
    "head-clean": (HEAD_CLEAN, MISSING_CLEAN, 404),
    "head-fault-one": (HEAD_FAULT_ONE, MISSING_CLEAN, 404),
}
SITES = {
    name: child.per_process(functools.partial(site, *pages))
    for name, pages in SITE_PAGES.items()
}
browser = child.per_process(runner.chromium)


def served(name):
    return SITES[name]() + "/"


def found(url, blocks=BLOCKS, parts=PARTS):
    return sweep(url, blocks, parts)[0]


def ticked(url, blocks=BLOCKS, parts=PARTS):
    return ticks(sweep(url, blocks, parts)[1], "dom")


def sweep(url, blocks, parts):
    key = (url, id(blocks), tuple(sorted(parts.items())))
    if key not in SWEPT:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            swept, unread = dom.run(
                browser(),
                url,
                blocks,
                parts=parts,
                timeout=runner.LOAD_TIMEOUT_MS,
            )
        assert not unread, unread
        rules = [r.rule for r in swept[0][1]]
        SWEPT[key] = (
            {f["id"]: f for f in dom.probe.findings(rules, swept)},
            err.getvalue(),
        )
    return SWEPT[key]


def faults(*pages):
    return collections.Counter(
        m for p in pages for m in re.findall(r"fault: (vault\.\S+?):", p.read_text())
    )


def own_tokens():
    nth = collections.Counter()
    out = {}
    for b in BLOCKS:
        for r in b.rules:
            nth[r.id] += 1
            out[dom.block_line(b, r).line] = (b, r, f"{r.id}:{nth[r.id]}")
    return out


LINES = own_tokens()
LINK_RECORDS = {
    "vault.new-tab-mark",
    "vault.file-link",
    "vault.phone-link",
}


def only(records):
    return [
        b._replace(rules=[r for r in b.rules if r.id in records])
        for b in BLOCKS
        if any(r.id in records for r in b.rules)
    ]


LINK_BLOCKS = only(LINK_RECORDS)
HEAD_BLOCKS = only(HEAD_RECORDS)


def tokens(*pages):
    return collections.Counter(
        token
        for p in pages
        for attr in MARKED
        for value in re.findall(rf'{attr}="([^"]*)"', p.read_text())
        for token in value.split()
    )


def landings(url):
    (as_mark,) = table("vault.marked | css:html | attr:data-fault | absent")[0].rules
    picks = [
        dom.Block(
            b.load,
            b.when,
            [r._replace(read=as_mark.read, must=as_mark.must) for r in b.rules],
        )
        for b in BLOCKS
    ]
    inventory = {}
    for load in dict.fromkeys(b.load for b in BLOCKS):
        for attr in MARKED:
            block = dom.Block(
                load,
                None,
                table(f"vault.{attr} | all css:[{attr}] | attr:{attr} | absent")[
                    0
                ].rules,
            )
            inventory[dom.block_line(block, block.rules[0]).line] = (block, attr)
    swept, unread = dom.run(
        browser(),
        url,
        picks + [block for block, _ in inventory.values()],
        parts=PARTS,
        timeout=runner.LOAD_TIMEOUT_MS,
    )
    assert not unread, unread
    carried = collections.defaultdict(set)
    marked_picks = collections.defaultdict(set)
    lines_picking = set()
    for _, results in swept:
        for result in results:
            line = result.rule.line
            if line in inventory:
                block, attr = inventory[line]
                for s in result.subjects:
                    carried[block.load, attr, s.subject] |= set(s.value.split())
                continue
            if result.subjects:
                lines_picking.add(line)
            marked_picks[line] |= {
                s.subject for s in result.subjects if s.verdict == "miss"
            }
    out = collections.defaultdict(set)
    for f in found(url).values():
        for m in f["misses"]:
            line = m["line"]
            block, rule, _ = LINES[line]
            if m["subject"] != rule.select.text:
                attr, elements = "data-fault", {m["subject"]}
            elif line in lines_picking:
                attr, elements = "data-fault", marked_picks[line]
            else:
                attr = "data-fault-absent"
                elements = {e for at, a, e in carried if (at, a) == (block.load, attr)}
            for e in elements:
                out[line] |= carried[block.load, attr, e]
    return out


def local(folder, body, head=""):
    html = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>t</title>'
        f"{head}</head><body>{body}</body></html>"
    )
    path = pathlib.Path(folder, hashlib.sha1(html.encode()).hexdigest() + ".html")
    path.write_text(html)
    return path.as_uri()


def table(text):
    return dom.parse(text)


def stamped(body, parts=None, head=""):
    with tempfile.TemporaryDirectory() as d:
        url = local(d, body, head)
        with dom.conditions.open_page(
            browser(), url, init_scripts=(dom.LISTEN_JS,)
        ) as page:
            dom.conditions.load(
                page, url, dom.conditions.PHONE_WIDTH, dom.conditions.HEIGHTS
            )
            dom.stamp(page, parts or {})
            return page.evaluate(
                """() => Object.fromEntries([...document.querySelectorAll('[id]'), document.documentElement].map((el) => [
                  el.id || 'root',
                  Object.fromEntries([...el.attributes].filter((a) => a.name.startsWith('data-vault-')).map((a) => [a.name.slice(11), a.value])),
                ]))"""
            )


def records_naming(script):
    out = {}
    for path in glob.glob(os.path.join(RULES, "*.md")):
        text = pathlib.Path(path).read_text(encoding="utf8")
        for m in re.finditer(r"^### (\S+)\n((?:- .*\n?)*)", text, re.M):
            fields = dict(re.findall(r"^- ([\w-]+): (.*)$", m.group(2), re.M))
            if fields.get("script", "").split(" ")[0] == script:
                out[m.group(1)] = fields["answered-by"]
    return out


def program(*argv):
    return child.run(
        [sys.executable, os.path.join(SCRIPTS, "check-dom.py"), *argv],
        timeout=PROGRAM_S,
    )


class TheFixtures(unittest.TestCase):
    def test_the_fault_pages_plant_and_mark_one_fault_for_each_table_line(self):
        planted = (FAULT, FAULT_ONE, MISSING_FAULT, HEAD_FAULT, HEAD_FAULT_ONE)
        self.assertEqual(
            faults(*planted),
            collections.Counter(r.id for b in BLOCKS for r in b.rules),
        )
        self.assertEqual(
            tokens(*planted),
            collections.Counter(token for _, _, token in LINES.values()),
        )
        clean = (CLEAN, CLEAN_ONE, MISSING_CLEAN, HEAD_CLEAN)
        self.assertEqual(faults(*clean), {})
        self.assertEqual(tokens(*clean), {})

    def test_every_table_line_misses_on_the_element_its_fault_marks(self):
        landed = collections.defaultdict(set)
        for site in ("fault", "fault-one", "head-fault", "head-fault-one"):
            for line, got in landings(served(site)).items():
                landed[line] |= got
        self.assertEqual(
            [
                line
                for line, (_, _, token) in LINES.items()
                if token not in landed[line]
            ],
            [],
        )

    def test_every_record_fails_on_the_fault_page_310(self):
        for records, site_name in (
            (BODY_RECORDS, "fault"),
            (HEAD_RECORDS, "head-fault"),
        ):
            got = found(served(site_name))
            self.assertEqual(
                {r: got[r]["answer"] for r in records}, dict.fromkeys(records, "fail")
            )

    def test_the_clean_page_passes_every_record_and_reports_nothing(self):
        for records, site_name in (
            (BODY_RECORDS, "clean"),
            (HEAD_RECORDS, "head-clean"),
        ):
            got = found(served(site_name))
            self.assertEqual(
                {r: got[r]["answer"] for r in records}, dict.fromkeys(records, "pass")
            )
            for r in records:
                self.assertEqual((got[r]["misses"], got[r]["unjudged"]), ([], []))

    def test_each_load_and_width_prints_one_stderr_line_834(self):
        loads = list(dict.fromkeys(b.load for b in BLOCKS))
        self.assertEqual(
            ticked(served("clean-one")),
            [f"dom: served {n}" for n in counted(1)]
            + [
                f"dom: load {k}, width {n}"
                for k, load in zip(counted(len(loads)), loads, strict=True)
                for n in counted(4 if load == dom.ORIENTED else 2)
            ],
        )

    def test_the_clean_one_question_page_reports_nothing(self):
        got = found(served("clean-one"))
        self.assertEqual({r for r, f in got.items() if f["answer"] == "fail"}, set())
        self.assertEqual(got["vault.question-heading"]["answer"], "pass")
        self.assertEqual(got["vault.favicon"]["answer"], "pass")
        for f in got.values():
            self.assertEqual((f["misses"], f["unjudged"]), ([], []))

    def test_a_miss_names_its_element_and_both_widths(self):
        miss = found(served("fault"))["vault.paste-allowed"]["misses"]
        self.assertEqual(
            [(m["subject"], m["from"], m["to"]) for m in miss],
            [("input#pass", *dom.WIDTHS)],
        )
        self.assertTrue(miss[0]["line"].startswith("[page] vault.paste-allowed |"))
        self.assertIn(
            "390 and 1920 px",
            dom.report("u", [found(served("fault"))["vault.paste-allowed"]], []),
        )

    def test_the_program_exits_1_on_a_miss_and_writes_its_findings_over_the_last(self):
        with tempfile.TemporaryDirectory() as out:
            stale = os.path.join(out, "dom.json")
            with open(stale, "w") as fh:
                fh.write("{}")
            ran = program(str(FAULT), "--out", out, "--parts", str(PARTS_FILE))
            with open(stale, encoding="utf8") as fh:
                written = json.load(fh)
        self.assertEqual(ran.returncode, 1)
        self.assertEqual(written["answers"]["vault.paste-allowed"], "fail")
        self.assertEqual(
            list(written),
            ["url", "run_at", "parts", "answers", "findings", "text_not_judged"],
        )
        self.assertIn("vault.paste-allowed: fail", ran.stdout)

    def test_the_program_exits_2_on_a_table_it_cannot_read(self):
        with tempfile.TemporaryDirectory() as d:
            bad = pathlib.Path(d, "t.table")
            bad.write_text("when nonsense\n")
            ran = program(str(CLEAN), "--out", d, "--table", str(bad))
        self.assertEqual(ran.returncode, 2)
        self.assertIn("when wants a SELECTS", ran.stderr)

    def test_each_record_the_table_answers_names_check_dom_and_is_answered_by_script(
        self,
    ):
        self.assertEqual(
            records_naming("check-dom.py"), dict.fromkeys(RECORDS, "script")
        )


SVG = "<svg xmlns='http://www.w3.org/2000/svg' width='9' height='9'/>"


def answered(url):
    got = found(url, blocks=HEAD_BLOCKS)
    return {r.removeprefix("vault."): f["answer"] for r, f in got.items()}


class TheHeadTags(unittest.TestCase):
    def folder(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return folder.name

    def page(self, head="", body="<main><h1>Rooms</h1></main>"):
        return local(self.folder(), body, head)

    def test_a_page_not_meant_for_search_or_share_is_not_failed_for_them_803(self):
        for head, body in (
            ('<meta name="robots" content="noindex">', "<main><h1>Account</h1></main>"),
            ("", '<main><h1>Sign in</h1><input type="password"></main>'),
            ("", '<main><h1>Pay</h1><input autocomplete="cc-number"></main>'),
            (
                '<meta name="googlebot" content="index, NONE">',
                "<main><h1>A</h1></main>",
            ),
        ):
            with self.subTest(head=head, body=body):
                got = answered(self.page(head, body))
                self.assertEqual(
                    [got[r] for r in ("meta-description", "share-tags", "served-html")],
                    ["no match"] * 3,
                )

    def test_a_page_search_should_reach_is_not_exempted_803(self):
        preview = '<meta name="robots" content="max-image-preview:none">'
        got = answered(self.page(preview))
        self.assertEqual(got["meta-description"], "fail")
        for body in (
            '<main><h1>Join</h1><input autocomplete="new-password"></main>',
            '<header><input type="password"></header><main><h1>Home</h1></main>',
            '<main><h1>Home</h1><input type="password" hidden></main>',
        ):
            with self.subTest(body=body):
                self.assertEqual(
                    answered(self.page(body=body))["meta-description"], "fail"
                )

    def test_a_share_tag_holding_nothing_is_missed_803(self):
        tags = "".join(
            f'<meta property="og:{k}" content="a">' for k in ("title", "image", "url")
        )
        for empty in (
            '<meta property="og:type">',
            '<meta property="og:type" content=" ">',
        ):
            with self.subTest(empty=empty):
                got = found(self.page(tags + empty), blocks=HEAD_BLOCKS)
                self.assertIn(
                    "og:type",
                    " ".join(m["line"] for m in got["vault.share-tags"]["misses"]),
                )

    def test_an_empty_served_h1_that_script_fills_is_missed_803(self):
        body = "<main><h1></h1></main><script>document.querySelector('h1').textContent = 'a'</script>"
        self.assertEqual(answered(self.page(body=body))["served-html"], "fail")

    def test_a_noscript_refresh_leaves_the_served_page_to_be_read_803(self):
        folder = self.folder()
        pathlib.Path(folder, "gone.html").write_text("<!doctype html><p>no script")
        pathlib.Path(folder, "index.html").write_text(
            '<!doctype html><title>t</title><noscript><meta http-equiv="refresh" content="0;url=gone.html"></noscript><h1>a</h1>'
        )
        with localhost.served(directory=folder) as here:
            self.assertEqual(answered(f"{here}/index.html")["served-html"], "pass")

    def test_an_og_image_still_loading_after_the_wait_is_missed_803(self):
        released = threading.Event()

        class Stalls(localhost.QuietFiles):
            @typing.override
            def do_GET(self):
                if self.path == "/slow.svg":
                    released.wait(30)
                    return None
                return super().do_GET()

        folder = self.folder()
        pathlib.Path(folder, "index.html").write_text(
            '<!doctype html><title>t</title><h1>a</h1><script>onload = () => document.head.insertAdjacentHTML("beforeend", \'<meta property="og:image" content="/slow.svg">\')</script>'
        )
        with (
            localhost.served(Stalls, folder) as here,
            mock.patch.object(dom, "IMAGE_WAIT_MS", 500),
        ):
            try:
                got = found(f"{here}/index.html", blocks=HEAD_BLOCKS)
            finally:
                released.set()
        self.assertIn(
            "data-vault-loaded",
            " ".join(m["read"] for m in got["vault.share-tags"]["misses"]),
        )

    def test_a_page_with_no_canonical_or_json_ld_is_no_match_803(self):
        got = answered(self.page())
        self.assertEqual((got["canonical"], got["json-ld"]), ("no match", "no match"))

    def test_each_canonical_fault_misses_on_its_own_803(self):
        one = '<link rel="canonical" href="https://a.example/x">'
        for head in (
            '<link rel="canonical" href="/x">',
            one + one,
            one + "<script>document.querySelector('link').href = '/y'</script>",
            one + "<script>document.querySelector('link').remove()</script>",
        ):
            with self.subTest(head=head):
                self.assertEqual(answered(self.page(head))["canonical"], "fail")

    def test_json_ld_that_does_not_parse_or_types_nothing_misses_803(self):
        for data, answer in (
            ("{", "fail"),
            ("[]", "fail"),
            ('[{"@type": "Thing"}, {"name": "a"}]', "fail"),
            ('{"@graph": [{"@type": "Thing"}, {"@id": "#a"}]}', "fail"),
            ('[{"@type": ["Thing", "Hostel"]}]', "pass"),
        ):
            with self.subTest(data=data):
                head = f'<script type="application/ld+json">{data}</script>'
                self.assertEqual(answered(self.page(head))["json-ld"], answer)

    def test_each_tag_only_script_writes_is_missed_as_served_803(self):
        add = "document.head.insertAdjacentHTML('beforeend', '<meta {} content=a>')"
        for script, what in (
            ("document.title = 'Rooms'", "title"),
            (add.format("name=description"), "meta description"),
            (add.format("property=og:url"), "og:url"),
        ):
            with self.subTest(what=what):
                path = pathlib.Path(self.folder(), "p.html")
                path.write_text(
                    f"<!doctype html><head></head><body><h1>a</h1><script>{script}</script>"
                )
                got = found(path.as_uri(), blocks=HEAD_BLOCKS)
                self.assertEqual(
                    [m["value"] for m in got["vault.served-html"]["misses"]], [what]
                )

    def test_an_og_image_is_missed_on_its_own_host_and_not_judged_on_another_803(self):
        folder = self.folder()
        pathlib.Path(folder, "page.svg").write_text(SVG)
        pathlib.Path(folder, "not-image.html").write_text("<p>no")
        tags = "".join(
            f'<meta property="og:{k}" content="a">' for k in ("title", "type", "url")
        )
        with (
            localhost.served(directory=folder) as here,
            localhost.served(directory=folder) as there,
        ):
            for n, (image, answer) in enumerate(
                (
                    (f"{here}/page.svg", "pass"),
                    (f"{there}/page.svg", "pass"),
                    (f"{here}/not-image.html", "fail"),
                    ("/gone.png", "fail"),
                    (f"{there}/gone.png", "not judged"),
                )
            ):
                with self.subTest(image=image):
                    pathlib.Path(folder, f"{n}.html").write_text(
                        f'<!doctype html><title>t</title>{tags}<meta property="og:image" content="{image}"><h1>a</h1>'
                    )
                    self.assertEqual(answered(f"{here}/{n}.html")["share-tags"], answer)


class TheBlocks(unittest.TestCase):
    def test_a_local_file_leaves_the_missing_page_lines_not_judged(self):
        with tempfile.TemporaryDirectory() as d:
            url = local(d, "<p>Hi</p>")
            blocks = table(
                "on missing page\nvault.x | css:html | attr:data-vault-status | = 404"
            )
            f = found(url, blocks, {})["vault.x"]
        self.assertEqual(f["answer"], "not judged")
        self.assertIn("no site", f["unjudged"][0]["why"])

    def test_a_when_that_finds_nothing_leaves_its_lines_unanswered(self):
        blocks = table(
            "when css:html where attr:data-vault-listens matches devicemotion\n"
            "vault.x | part:motion-control | count | >= 1"
        )
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                found(local(d, "<p>Hi</p>"), blocks, {})["vault.x"]["answer"],
                "no match",
            )
            url = local(
                d, "<script>addEventListener('devicemotion', () => {})</script>"
            )
            self.assertEqual(found(url, blocks, {})["vault.x"]["answer"], "fail")

    def test_a_part_declared_null_is_one_the_page_has_none_of_882(self):
        declared = dict.fromkeys(
            ("carousel", "pull-to-refresh", "resizable-sheet", "motion-control")
        )
        with tempfile.TemporaryDirectory() as d:
            page = pathlib.Path(d, "p.html")
            page.write_text(
                "<!doctype html><title>t</title><p>Hi</p>"
                "<script>addEventListener('devicemotion', () => {})</script>"
            )
            parts = pathlib.Path(d, "parts.json")
            parts.write_text(json.dumps({"declared": declared}))
            ran = program(str(page), "--out", d, "--parts", str(parts))
        self.assertEqual(ran.returncode, 1)
        said = ran.stdout.splitlines()
        self.assertIn("vault.drag-buttons: pass", said)
        self.assertIn("vault.grabber: no match", said)
        self.assertIn("vault.motion-control: fail", said)
        self.assertIn(
            "vault.motion-control | part:motion-control | count | >= 1: part:motion-control 0: not >= 1",
            ran.stdout,
        )

    def test_a_local_file_counts_no_missing_page_load_834(self):
        blocks = table(
            "on missing page\nvault.x | css:html | attr:lang | = en\n"
            "under rtl\nvault.y | css:html | attr:dir | = rtl"
        )
        with tempfile.TemporaryDirectory() as d:
            got = ticked(local(d, "<p>Hi</p>"), blocks, {})
        self.assertEqual(got, [f"dom: load 1/1, width {n}" for n in counted(2)])

    def oriented(self, head, body="<p>Beds by the sea, open all year.</p>"):
        blocks = [b for b in BLOCKS if b.load == dom.ORIENTED]
        with tempfile.TemporaryDirectory() as d:
            got = found(local(d, body, head), blocks, {})["vault.orientation"]
        missed = {
            w
            for w in dom.ORIENTATIONS
            for m in got["misses"]
            if m["from"] <= w <= m["to"]
        }
        return got, missed

    def test_a_page_held_to_one_orientation_fails_at_the_views_that_hold_it_795(self):
        across, down = "(orientation: landscape)", "(orientation: portrait)"
        phone, tablet = {390}, {768}
        for css, at in (
            (f"@media {across} {{ body {{ rotate: -90deg }} }}", {844, 1024}),
            (f"@media {across} {{ html {{ transform: rotate(90deg) }} }}", {844, 1024}),
            (f"@media {down} {{ p {{ display: none }} }}", phone | tablet),
            (f"@media {down} {{ p {{ visibility: hidden }} }}", phone | tablet),
            (
                f"@media {down} {{ body::after {{ content: 'Turn your phone' }} }}",
                phone | tablet,
            ),
            (
                f"@media {down} {{ body::after {{ content: 'Made for landscape' }} }}",
                phone | tablet,
            ),
        ):
            with self.subTest(css):
                got, missed = self.oriented(f"<style>{css}</style>")
                self.assertEqual(missed, at, got)

    def test_a_layout_that_answers_width_or_height_alone_passes_795(self):
        for css, body in (
            (
                "@media (min-width: 800px) { p { display: none } }",
                "<p>Beds by the sea.</p>",
            ),
            (
                "@media (orientation: landscape) { p { color: red } }",
                "<p>Beds by the sea.</p>",
            ),
            (
                "p { writing-mode: vertical-rl; rotate: 180deg }",
                "<p>Beds by the sea.</p>",
            ),
            (
                "@media (orientation: landscape) { i { rotate: 90deg; display: block } }",
                "<p>Beds by the sea.</p><i>go</i>",
            ),
            ("", "<p>Turn your phone to silent in the dorm.</p>"),
            ("", '<p>Beds.</p><a href="#a">View landscape projects</a>'),
            ("", "<p>Use portrait prints in narrow halls.</p>"),
            ("", "<p>A3 posters are printed in portrait only.</p>"),
            ("", "<p>Use Portrait mode on your iPhone for the wall.</p>"),
            (
                "@media (orientation: landscape) { nav { display: none } }",
                '<p>Beds by the sea, open all year.</p><nav><a href="#a">Landscape gardening</a></nav>',
            ),
        ):
            with self.subTest(css=css, body=body):
                got, _ = self.oriented(f"<style>{css}</style>", body)
                self.assertEqual(got["answer"], "pass", got)

    def test_a_lock_and_a_message_shown_both_ways_fail_795(self):
        lock = "<script>screen.orientation.lock('landscape').catch(() => {})</script>"
        for body in (
            lock,
            "<p>Best to view this site in landscape.</p>",
            "<p>This planner works in landscape only.</p>",
            "<p>This game only works in landscape.</p>",
            "<p>Best viewed in landscape.</p>",
            "<p>Please use landscape mode.</p>",
        ):
            with self.subTest(body):
                _, missed = self.oriented(
                    "", "<p>Beds by the sea, open all year.</p>" + body
                )
                self.assertEqual(missed, set(dom.ORIENTATIONS))

    def test_under_rtl_reads_the_page_right_to_left(self):
        blocks = table("under rtl\nvault.x | css:html | attr:dir | = rtl")
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                found(local(d, "<p>Hi</p>"), blocks, {})["vault.x"]["answer"],
                "pass",
            )

    def test_the_table_refuses_an_undefined_name_and_a_when_with_no_selects(self):
        with self.assertRaisesRegex(dom.TableError, r"\$nope is not defined"):
            table("vault.x | $nope | count | = 0")
        with self.assertRaisesRegex(dom.TableError, "when wants a SELECTS"):
            table("when nothing here\nvault.x | css:p | count | = 0")


LANDMARK_ELEMENTS = [
    b._replace(rules=[r for r in b.rules if r.id == "vault.landmark-elements"])
    for b in BLOCKS
    if any(r.id == "vault.landmark-elements" for r in b.rules)
]
HOME_IMAGE = '<img alt="Sea Hostel home" width="40" height="40">'
SITE_FOOTERS = ("site-footer", "page-footer", "global-footer")
SITE_BANNERS = ("site-header", "global-header")
GENERIC_FOOTERS = ("footer", "colophon")
GENERIC_BANNERS = ("header", "page-header", "masthead")


def named_blocks(names):
    return {
        **{f"div#{n}": f'<div id="{n}">Sea Hostel</div>' for n in names},
        **{
            f"section#{n}-class": f'<section id="{n}-class" class="{n}">Sea Hostel</section>'
            for n in names
        },
    }


def in_each(tags, body):
    return "".join(f"<{tag}>{body}</{tag.split()[0]}>" for tag in tags)


class TheLandmarkElements(unittest.TestCase):
    def missed(self, body, parts=None):
        with tempfile.TemporaryDirectory() as d:
            f = found(local(d, body), LANDMARK_ELEMENTS, parts or {})[
                "vault.landmark-elements"
            ]
        self.assertEqual(f["answer"], "fail" if f["misses"] else "pass")
        return sorted({m["subject"] for m in f["misses"]})

    def test_a_page_fails_only_the_banner_and_footer_it_has_878(self):
        banner = "<header><p>Sea Hostel</p></header>"
        for name, body, wanted in (
            ("no footer content", f"{banner}<main><p>Rooms</p></main>", []),
            (
                "an app shell",
                '<a href="#m">Skip to content</a><nav><a href="/log">Log</a></nav><main id="m"><p>Rooms</p></main>',
                [],
            ),
            (
                "a footer in a div after main",
                f'{banner}<main><p>Rooms</p></main><div id="end" class="footer">Sea Hostel</div>',
                ["div#end"],
            ),
            (
                "a footer in a div inside main",
                f'{banner}<main><p>Rooms</p><div id="end" class="site-footer">Sea Hostel</div></main>',
                ["div#end"],
            ),
            (
                "a footer in a div beside an article's footer",
                f'{banner}<main><article><p>Rooms</p><footer>By Ana</footer></article></main><div><p id="end">© 2026 Sea Hostel</p></div>',
                ["p#end"],
            ),
        ):
            with self.subTest(name):
                self.assertEqual(self.missed(body), wanted)

    def test_each_sign_of_a_footer_outside_one_is_named_878(self):
        signs = {
            "p#mark": '<p id="mark">© 2026 Sea Hostel</p>',
            "p#range": '<p id="range">© Sea Hostel Ltd. 2019–<span>2026</span></p>',
            "p#word": '<p id="word">Copyright 2026 Sea Hostel</p>',
            "p#name": '<p id="name">Copyright Sea Hostel Ltd. 2026. All rights reserved.</p>',
            "p#late": '<p id="late">Sea Hostel. Copyright 2026</p>',
            "p#typed": '<p id="typed">(c) 2026 Sea Hostel</p>',
            "p#after": '<p id="after">Sea Hostel, 2026 ©</p>',
            "p#lines": '<p id="lines">Open since 2019<br>© 2026 Sea Hostel</p>',
            "div#beside": '<div id="beside">© 2026 Sea Hostel<ul><li>Beach Road</li></ul></div>',
            "a#privacy": '<p><a id="privacy" href="/p">Privacy &amp; cookies</a> | <a href="/c">Contact</a></p>',
            "a#terms": '<ul><li><a id="terms" href="/t">Terms and conditions</a></li></ul>',
            "a#sale": '<p><a id="sale" href="/s">Booking terms (opens in a new tab)</a></p>',
            "a#row": '<div style="display: flex"><p>1 Beach Road</p><a id="row" href="/r">Privacy</a></div>',
            "a#imprint": '<p>1 Beach Road<br><a id="imprint" href="/i">Imprint</a></p>',
            "a#impressum": '<p><a id="impressum" href="/i">Impressum</a></p>',
            "a#access": '<p><a id="access" href="/a">Accessibility statement</a></p>',
            **named_blocks(SITE_FOOTERS + GENERIC_FOOTERS),
        }
        body = "".join(signs.values())
        self.assertEqual(self.missed(body), sorted(signs))
        self.assertEqual(self.missed(f"<footer>{body}</footer>"), [])

    def test_each_sign_of_a_banner_outside_one_is_named_878(self):
        signs = {
            **{
                f"a#{name}": f'<a id="{name}" href="{to}">{HOME_IMAGE}</a>'
                for name, to in (
                    ("home", "/"),
                    ("folder", "./"),
                    ("index", "index.html"),
                    ("root-index", "/index.html"),
                    ("language", "/en-gb/"),
                )
            },
            "span#logo": '<a href="/start"><span id="logo">Sea Hostel</span></a>',
            **named_blocks(SITE_BANNERS + GENERIC_BANNERS),
        }
        body, parts = "".join(signs.values()), {"logo": "#logo"}
        self.assertEqual(self.missed(body, parts), sorted(signs))
        for landmark in ("header", "nav"):
            with self.subTest(landmark):
                self.assertEqual(self.missed(in_each([landmark], body), parts), [])

    def test_a_logo_in_a_home_link_is_named_once_878(self):
        with tempfile.TemporaryDirectory() as d:
            url = local(d, f'<a href="/"><span id="logo">{HOME_IMAGE}</span></a>')
            f = found(url, LANDMARK_ELEMENTS, {"logo": "#logo"})
        self.assertEqual(
            [m["subject"] for m in f["vault.landmark-elements"]["misses"]],
            ["span#logo"],
        )

    def test_what_only_resembles_a_banner_or_a_footer_passes_878(self):
        dialogs = ("dialog open", "div role=dialog", "div role=alertdialog")
        regions = ("main", "div role=main", "article", "section", "aside", "form")
        generic = "".join(
            f'<div class="{name}">Rooms</div>'
            for name in GENERIC_FOOTERS + GENERIC_BANNERS
        )
        lone = '<a href="/p">Privacy policy</a>'
        body = "".join(
            (
                f'<div hidden><p>© 2026 Sea</p><p>{lone}</p><a href="/">{HOME_IMAGE}</a></div>',
                '<div class="footer" hidden>Sea</div>',
                '<p id="sentence">Read our <a href="/p">privacy policy</a> first.</p>',
                '<p style="display: flex">You agree to our <a href="/p">Privacy policy</a></p>',
                in_each(("form", "label", "nav", "div class=gm-style", *dialogs), lone),
                '<div class="gm-style"><p>Map data ©2026</p></div>',
                '<p><a id="contents" href="#privacy">Privacy</a></p>',
                '<p><a id="twin" href="/t">Terms</a></p><footer><a href="/t">Terms</a></footer>',
                f'<div style="position: fixed; bottom: 0"><p>We use cookies.</p><p>{lone}</p></div>',
                '<p><a id="cookies" href="/c">Cookie policy</a></p>',
                '<h2><a id="tips" href="/b">Privacy tips for dorm guests</a></h2>',
                "<figure>© 2023 Ana Ruiz<figcaption>© 2024 Ana Ruiz</figcaption></figure>",
                "<pre>Copyright (c) 2020 Ana</pre>",
                '<p id="year">Open since 2019</p>',
                '<div class="banner">Beds from £9</div>',
                in_each((*regions, *dialogs), generic),
                '<div class="header"><header>Sea</header></div>',
                '<div class="footer"><footer>Sea</footer></div>',
                '<div id="unsigned">1 Beach Road</div>',
            )
        )
        self.assertEqual(self.missed(body), [])

    def test_an_image_or_a_link_that_is_no_logo_at_the_top_passes_878(self):
        logo = f'<a href="/">{HOME_IMAGE}</a>'
        elsewhere = "".join(
            f'<a href="{to}">{HOME_IMAGE}</a>'
            for to in ("/rooms", "/#rooms", "/?room=1", "https://example.org/")
        )
        for name, body in (
            ("in main or after it", f"<main>{logo}</main>{logo}"),
            (
                "below the first screen of a page with no main",
                f'<div style="height: 100vh">Rooms</div>{logo}',
            ),
            ("not an image link home", f'{elsewhere}<a href="/">Home</a>'),
            (
                "a way back",
                '<a href="/"><svg width="9" height="9"></svg>Back to home</a>',
            ),
            ("a footer's", f"<footer>{logo}</footer>"),
            ("beside the header's own logo", f"<header>{logo}</header>{logo}"),
        ):
            with self.subTest(name):
                self.assertEqual(self.missed(body), [])

    def test_a_restating_role_and_a_bare_banner_list_fail_878(self):
        for role in ("banner", "navigation", "contentinfo"):
            with self.subTest(role):
                self.assertEqual(
                    self.missed(f'<div role="{role}">Sea</div>'),
                    ["css:[role=banner i], [role=navigation i], [role=contentinfo i]"],
                )
        self.assertEqual(
            self.missed('<header><ul><li><a href="/o">Offers</a></li></ul></header>'),
            ["css:header :is(ul, ol):not(nav *):has(> li > a[href])"],
        )


def blocks_of(records):
    return [
        dom.Block(b.load, b.when, rules)
        for b in BLOCKS
        if (rules := [r for r in b.rules if r.id in records])
    ]


def main_of(body, head=""):
    return stamped(
        f"<main>{body}</main>", head=f"<style>body {{ margin: 0 16px }}</style>{head}"
    )


WRAPS = "A long item that runs on past the end of its first line. " * 3

DOT_WAYS = {
    "the item's ::before": ("li::before", r"\2"),
    "an empty element": ("li s", r"<s></s>\2"),
    "its first child's ::before": ("li article::before", r"<article>\2</article>"),
}


def dot_drawn_by(way, css, body):
    selector, inside = DOT_WAYS[way]
    return (
        css.replace("li::before", selector),
        re.sub(r"(<li[^>]*>)(.*?)</li>", rf"\1{inside}</li>", body),
    )


class TheHeadings(unittest.TestCase):
    def test_an_outline_starts_at_the_h1_above_main_and_leaves_out_navs_and_hidden_headings(
        self,
    ):
        got = stamped(
            '<header><h1 id="t">Rooms</h1></header><nav><h5 id="n">Menu</h5></nav><main>'
            '<h3 id="a">A</h3><h6 hidden id="h">Hidden</h6><h6 aria-hidden="true" id="i">Unread</h6>'
            '<dialog open><h6 id="d">Dialog</h6></dialog>'
            '<h4 id="b" style="position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0)">B</h4>'
            '<div id="r" role="heading" aria-level="2">C</div><h3 id="p" role="presentation">D</h3></main>'
        )
        self.assertEqual(
            {k: got[k].get("step-down") for k in "tnahidbrp"},
            {**dict.fromkeys("tnhidp"), "a": "2", "b": "1", "r": "-2"},
        )
        self.assertEqual(got["root"]["heading-levels"], "4")
        self.assertEqual({k for k in "tnahidbrp" if "heading" in got[k]}, set("tnadbr"))

    def test_with_no_main_a_page_landmark_is_left_out_and_an_articles_header_is_not(
        self,
    ):
        got = stamped(
            '<article><header><h1 id="t">Rooms</h1><h2 id="a">A</h2></header></article>'
            '<footer><h5 id="f">Links</h5></footer>'
        )
        self.assertEqual(
            (got["a"].get("step-down"), got["f"].get("step-down")), ("1", None)
        )
        self.assertEqual(got["root"]["heading-levels"], "2")

    def test_the_first_main_heading_follows_what_the_header_put_after_the_h1(self):
        got = stamped(
            '<header><h1>Rooms</h1><h2 id="a">A</h2><aside><h5>X</h5></aside></header><main><h3 id="b">B</h3></main>'
        )
        self.assertEqual(
            (got["a"].get("step-down"), got["b"]["step-down"]), (None, "1")
        )
        self.assertEqual(got["root"]["heading-levels"], "2")

    def test_with_no_main_an_aside_in_an_article_is_left_out(self):
        got = stamped(
            '<article><h1>T</h1><h2>A</h2><aside><h4 id="x">X</h4></aside></article>'
        )
        self.assertIsNone(got["x"].get("step-down"))

    def test_a_contents_list_hidden_at_this_width_still_counts(self):
        got = main_of(
            '<ul style="display: none"><li><a href="#a">A</a></li><li><a href="#b">B</a></li></ul><h1>T</h1><h2 id="a">A</h2><h2 id="b">B</h2>'
        )
        self.assertEqual(got["root"].get("contents"), "1")

    def test_a_contents_list_links_to_most_sections_of_the_same_page(self):
        body = '<ul>{}</ul><h1>T</h1><h2 id="a">A</h2><section id="b"><h2>B</h2></section><h2 id="c">C</h2>'
        for links, held in (
            ("#a #b", "1"),
            ("#a", None),
            ("#a #a", None),
            ("#a #gone", None),
            ("/x#a /x#b", None),
        ):
            with self.subTest(links=links):
                items = "".join(f'<li><a href="{h}">x</a></li>' for h in links.split())
                got = main_of(body.format(items))
                self.assertEqual(got["root"].get("contents"), held)

    def test_indents_are_counted_in_each_column_off_its_texts_edge(self):
        head = "<style>.g { display: grid; grid-template-columns: 1fr 1fr 1fr } .i { margin-left: 24px } .j { margin-left: 48px } .c { width: 50%; margin: 0 auto }</style>"
        got = main_of(
            '<div id="step" style="background: #eee"><h2>A</h2><section class="i"><h3>B</h3><p>b</p><section class="i"><h4>C</h4><p>c</p></section></section></div>'
            '<div id="one" style="background: #eee"><h2>A</h2><p>a</p><h3 class="i">B</h3><h4 class="i">C</h4></div>'
            '<div id="flat" style="background: #eee"><h2 class="c">A</h2><h2>A</h2><p>a</p><h3>B</h3><div style="width: 50%; margin: 0 auto"><h4>C</h4></div></div>'
            '<div id="grid" style="background: #eee"><h2>A</h2><div class="g"><div><h3>B</h3></div><div><h3>C</h3></div><div><h3>D</h3></div></div></div>'
            '<div id="icon" style="background: #eee"><h2>A</h2><p>a</p><div style="display: flex"><i style="width: 24px">x</i><h3>B</h3></div></div>'
            '<div id="bands" style="background: #eee"><section style="padding: 0 24px"><h2>A</h2><p>a</p></section><section style="padding: 0 16px"><h3>B</h3><p>b</p></section><section style="padding: 0 32px"><h4>C</h4><p>c</p></section></div>'
            '<div id="same" style="background: #eee"><h2>A</h2><h2 class="i">B</h2><h2 class="j">C</h2></div>'
            '<div id="rtl" dir="rtl" style="background: #eee"><h2>A</h2><p>a</p><h3 style="margin-right: 24px">B</h3><h4 style="margin-right: 48px">C</h4></div>',
            head,
        )
        self.assertEqual(
            {
                k: got[k].get("heading-indents")
                for k in ("step", "one", "flat", "grid", "icon", "bands", "same", "rtl")
            },
            {
                "step": "2",
                "one": "1",
                "flat": "0",
                "grid": None,
                "icon": "0",
                "bands": None,
                "same": None,
                "rtl": "2",
            },
        )


MARKER_RECORDS = (
    "vault.marker-size",
    "vault.marker-colour",
    "vault.marker-outside",
    "vault.list-indent",
    "vault.list-item-space",
)
MARKER_BLOCKS = blocks_of(MARKER_RECORDS)


class TheLists(unittest.TestCase):
    def test_a_marker_is_read_from_the_list_style_the_marker_or_a_typed_before(self):
        got = main_of(
            '<ul class="t"><li id="typed">A</li></ul><ul class="t w"><li id="under">{0}</li></ul>'
            '<ul class="t w h"><li id="hung">{0}</li></ul><ul class="t b"><li id="badge">A</li></ul>'
            '<ul class="t k"><li id="tick">A</li></ul><ul class="t n"><li id="none">A</li></ul>'
            '<ul class="t w z"><li id="zero-width">{0}</li></ul>'
            '<ul style="list-style-image: url(x.png)"><li id="image">A</li></ul>'
            '<ul style="list-style-type: \'– \'"><li id="dash">A</li></ul>'
            '<ul style="display: flex; gap: 9px"  class="t"><li id="across">A</li><li>B</li></ul>'
            '<ul style="font-size: 20px"><li id="code"><code style="font-size: 10px">animation</code></li></ul>'
            '<ul><li id="para"><p style="font-size: 20px">Longer</p></li></ul>'.format(
                WRAPS
            ),
            "<style>.t { list-style: none; padding: 0 } .t li::before { content: '• '; font-size: 8px } .h li { padding-left: 1em; text-indent: -1em }"
            ".b li::before { background: #ddd } .k li::before { content: '✓' } .n li::before { content: 'New' } .z li::before { content: '\\200B' }</style>",
        )
        self.assertEqual(
            {
                k: (got[k].get("marker-size"), got[k].get("marker-place"))
                for k in got
                if k != "root"
            },
            {
                "typed": ("0.5", "outside"),
                "under": ("0.5", "inside"),
                "hung": ("0.5", "outside"),
                "badge": (None, "outside"),
                "tick": (None, "outside"),
                "none": (None, None),
                "zero-width": (None, None),
                "image": (None, "outside"),
                "dash": ("1", "outside"),
                "across": (None, None),
                "code": ("1", "outside"),
                "para": ("0.8", "outside"),
            },
        )

    def test_a_markers_colour_is_named_by_whose_it_is(self):
        colours = {
            "own": "#222222",
            "second": "#666666",
            "link": "#0044cc",
            "status": "#aa0000",
            "accent": "#00aa88",
            "third": "#999999",
        }
        lists = "".join(
            f'<ul><li id="b-{k}" class="{k}">A</li></ul><ol><li id="n-{k}" class="{k}">A</li></ol>'
            for k in colours
        )
        head = (
            "<style>body { color: #222222 } "
            + " ".join(f".{k}::marker {{ color: {c} }}" for k, c in colours.items())
            + "</style>"
        )
        extra = '<p>Text <a href="/x" style="color: #0044cc">link</a></p><p role="alert" style="color: #aa0000">Full</p>'
        got = main_of(f'{lists}{extra}<p style="color: #666666">Quiet</p>', head)
        kinds = {
            "own": "text",
            "second": "text",
            "link": "link",
            "status": "status",
            "accent": "accent",
            "third": "grey",
        }
        self.assertEqual({k: got[f"b-{k}"]["marker-colour"] for k in colours}, kinds)
        self.assertEqual(
            {k: got[f"n-{k}"]["marker-colour"] for k in colours},
            {**kinds, "accent": "number-accent"},
        )
        alone = main_of(lists + extra, head)
        self.assertEqual(alone["n-third"]["marker-colour"], "text")
        quoted = main_of(
            f'{lists}<blockquote style="color: #000000">Kind</blockquote>', head
        )
        self.assertEqual(quoted["n-third"]["marker-colour"], "text")

    def test_an_accent_or_link_colour_on_some_text_does_not_make_it_a_text_colour(self):
        head = "<style>li::marker, .red { color: #c0392b } .item { color: #c0392b } .item span { color: #222222 }</style>"
        lists = '<ul><li id="b">A</li></ul><ol><li id="n">A</li></ol><ol><li id="s" class="item"><span>A</span></li></ol>'
        lists += '<ol><li id="links" class="item"><a href="/x" style="color: #0044cc">A</a></li></ol>'
        for extra, kinds in (
            ("", ("accent", "number-accent", "number-accent", "text")),
            ('<a class="red" href="/x">l</a>', ("link", "link", "link", "text")),
        ):
            with self.subTest(extra=extra):
                got = main_of(f'<p class="red">Eyebrow</p>{lists}{extra}', head)
                self.assertEqual(
                    tuple(got[k]["marker-colour"] for k in ("b", "n", "s", "links")),
                    kinds,
                )

    def test_an_indent_is_set_against_its_widest_marker(self):
        got = main_of(
            '<ul id="disc"><li>A</li></ul><ol id="ten" start="9"><li>A</li><li>B</li></ol>'
            '<ol id="back" reversed start="9"><li>A</li><li>B</li></ol>'
            '<ol id="value"><li value="1000">A</li></ol><ol id="roman" type="i"><li>A</li></ol>'
            '<ol id="zero" style="list-style-type: decimal-leading-zero"><li>A</li></ol>'
            '<ol id="tiers" class="c"><li>A<ol><li>B<ol id="deep"><li>C</li></ol></li></ol></li></ol>'
            '<ul id="hung" style="padding: 0"><li>A</li></ul>'
            '<div style="background: #eee; padding: 0 8px"><ul id="card" style="padding: 0"><li>A</li></ul></div>'
            '<ul id="margin" style="margin-left: 32px; padding: 0"><li>A</li></ul>'
            '<ul id="narrow" style="margin: 0 32px"><li>A</li></ul>'
            '<ul id="rtl" dir="rtl" style="padding: 0 24px 0 0"><li>A</li></ul>'
            '<ul id="inside" style="list-style-position: inside"><li>A</li></ul>',
            "<style>.c li::marker { content: counters(list-item, '.') ' ' }</style>",
        )
        read = {
            k: tuple(
                got[k].get(n)
                for n in ("indent", "indent-least", "indent-most", "marker-room")
            )
            for k in got
            if k != "root"
        }
        self.assertEqual(
            read,
            {
                "disc": ("2.5", "1", "2.5", None),
                "ten": ("2.5", "1.4", "2.5", None),
                "back": ("2.5", "1", "2.5", None),
                "value": ("2.5", "2.5", "3.25", None),
                "roman": ("2.5", "letters", "letters", None),
                "zero": ("2.5", "1.4", "2.5", None),
                "tiers": ("2.5", "1", "2.5", None),
                "deep": ("2.5", "2.25", "3", None),
                "hung": (None, None, None, "1"),
                "card": (None, None, None, "0.5"),
                "margin": ("2", "1", "2.5", None),
                "narrow": ("2.5", "1", "2.5", None),
                "rtl": ("1.5", "1", "2.5", None),
                "inside": (None, None, None, None),
            },
        )
        self.assertEqual(got["hung"]["marker-width"], "0.63")

    def test_the_lookups_figures_are_the_records(self):
        text = pathlib.Path(RULES, "text.md").read_text(encoding="utf8")
        record = text.split("### vault.list-indent\n")[1].split("\n### ")[0]
        lookup = re.search(
            r"for a bullet ([\d.]+) to ([\d.]+) em, .*? least ([\d.]+) em a digit plus ([\d.]+) em a point .*? never under ([\d.]+) em, at most ([\d.]+) em or that figure plus ([\d.]+) em",
            record,
        )
        held = dom.LIST_INDENT
        self.assertEqual(
            [float(n) for n in lookup.groups()],
            [
                held[k]
                for k in ("least", "most", "digit", "point", "least", "most", "spare")
            ],
        )

    def test_a_bullet_needs_only_its_own_width_in_the_margin_it_hangs_in(self):
        for margin, answer in ((12, "pass"), (8, "fail")):
            with self.subTest(margin=margin), tempfile.TemporaryDirectory() as d:
                body = f'<main style="margin: 0 {margin - 8}px; font-size: 16px"><ul style="padding: 0"><li>A</li></ul></main>'
                self.assertEqual(
                    found(local(d, body))["vault.list-indent"]["answer"], answer
                )

    def test_a_typed_marker_set_beside_its_text_counts_its_width_and_gap_as_indent(
        self,
    ):
        got = main_of(
            '<ul id="u"><li>A</li></ul>',
            "<style>ul { list-style: none; padding: 0 } li { display: flex; gap: 16px } li::before { content: '•'; width: 8px }</style>",
        )
        self.assertEqual(got["u"]["indent"], "1.5")

    def marker_answers(self, body, head):
        with tempfile.TemporaryDirectory() as d:
            url = local(d, f"<main>{body}</main>", f"<style>{head}</style>")
            got = found(url, MARKER_BLOCKS)
        return [got[r]["answer"] for r in MARKER_RECORDS]

    # #958, #966
    def test_a_drawn_dot_is_judged_as_a_bullet(self):
        good = {
            "size": "6px",
            "left": "4px",
            "pad": "24px",
            "gap": "6px",
            "more": "",
        }
        words = "<ul><li>Kettles</li><li>Irons</li></ul>"
        cases = (
            ({}, words, ["pass"] * 5),
            ({"size": "18px"}, words, ["fail", "pass", "pass", "pass", "pass"]),
            ({"size": "2px"}, words, ["fail", "pass", "pass", "pass", "pass"]),
            (
                {"more": "background: #0044cc;"},
                f'{words}<a href="/x">l</a>',
                ["pass", "fail", "pass", "pass", "pass"],
            ),
            (
                {"more": "background: none; border: 1px solid #0044cc;"},
                f'{words}<a href="/x">l</a>',
                ["pass", "fail", "pass", "pass", "pass"],
            ),
            (
                {"more": "position: static; display: inline-block;", "pad": "0"},
                f'<ul style="width: 300px"><li>{WRAPS}</li></ul>',
                ["pass", "pass", "fail", "no match", "no match"],
            ),
            ({"pad": "64px"}, words, ["pass", "pass", "pass", "fail", "pass"]),
            ({"gap": "0"}, words, ["pass", "pass", "pass", "pass", "fail"]),
        )
        for way, (change, body, answers) in itertools.product(DOT_WAYS, cases):
            with self.subTest(way=way, change=change):
                v = {**good, **change}
                head = (
                    "a { color: #0044cc } ul { list-style: none; padding: 0 } "
                    f"li {{ position: relative; padding-left: {v['pad']} }} li + li {{ margin-top: {v['gap']} }} "
                    f"li::before {{ content: ''; position: absolute; box-sizing: border-box; left: {v['left']}; top: 6px; "
                    f"width: {v['size']}; height: {v['size']}; border-radius: 50%; background: #000; {v['more']} }}"
                )
                head, body = dot_drawn_by(way, head, body)
                self.assertEqual(self.marker_answers(body, head), answers)

    # #958
    def test_a_bullet_typed_in_an_element_of_its_own_is_judged_as_a_bullet(self):
        head = (
            "a { color: #0044cc } ul { list-style: none; padding: 0 } li { display: flex; gap: 10px } "
            "li + li { margin-top: 6px } li span { width: 8px; line-height: 1 } "
        )
        words = "<ul><li><span>•</span> <b>Kettles</b></li><li><span>•</span> <b>Irons</b></li></ul>"
        cases = (
            ("", words, ["pass"] * 5),
            ("li span { font-size: 30px }", words, ["fail"] + ["pass"] * 4),
            (
                "li span { color: #0044cc }",
                f'{words}<a href="/x">l</a>',
                ["pass", "fail", "pass", "pass", "pass"],
            ),
            (
                "li { display: block }",
                f'<ul style="width: 300px"><li><span>•</span> {WRAPS}</li></ul>',
                ["pass", "pass", "fail", "no match", "no match"],
            ),
            ("li { gap: 60px }", words, ["pass", "pass", "pass", "fail", "pass"]),
            ("li + li { margin: 0 }", words, ["pass", "pass", "pass", "pass", "fail"]),
        )
        for more, body, answers in cases:
            with self.subTest(more=more):
                self.assertEqual(self.marker_answers(body, head + more), answers)

    def test_a_typed_bullets_own_colour_is_no_text_colour(self):
        got = main_of(
            '<p style="color: #222222">Text</p><ul style="list-style: none; color: #222222"><li id="x"><span style="color: #999999">•</span> A</li></ul><p style="color: #666666">Quiet</p>'
        )
        self.assertEqual(got["x"]["marker-colour"], "grey")

    def test_a_drawn_dots_own_grey_is_named_beside_two_text_colours(self):
        head = "<style>ul { list-style: none; color: #222222 } li::before { content: ''; display: inline-block; width: 6px; height: 6px; background: #999999 }</style>"
        words = '<p style="color: #222222">Text</p><p style="color: #666666">Quiet</p><ul><li id="x">A</li></ul>'
        for way in DOT_WAYS:
            with self.subTest(way=way):
                css, body = dot_drawn_by(way, head, words)
                self.assertEqual(main_of(body, css)["x"]["marker-colour"], "grey")

    def test_a_drawn_mark_that_is_no_bullet_gets_no_stamp(self):
        dot = (
            "ul { list-style: none; margin: 0; padding: 0 } li { position: relative; padding: 0 0 8px 24px } "
            "li::before { content: ''; position: absolute; left: 4px; top: 6px; width: 8px; height: 8px; background: #000 } "
        )
        words = '<ul><li id="x">Kettles</li><li>Irons</li></ul>'
        line = "content: ''; position: absolute; width: 2px; background: #999;"
        cases = {
            "a plain dot": ("", words, True),
            "a line down each item": (
                f"li::after {{ {line} left: 7px; top: 14px; height: 100% }}",
                words,
                False,
            ),
            "a line down the list": (
                f"ul {{ position: relative }} ul::before {{ {line} left: 7px; top: 0; height: 100% }}",
                words,
                False,
            ),
            "a line down the list's wrapper": (
                f"div {{ position: relative }} div::before {{ {line} left: 7px; top: 0; height: 100% }}",
                f"<div>{words}</div>",
                False,
            ),
            "a line away from the dots": (
                f"ul {{ position: relative }} ul::before {{ {line} left: -12px; top: 0; height: 100% }}",
                words,
                True,
            ),
            "a line in the markup": (
                "div { position: relative } i { position: absolute; left: 7px; top: 0; width: 2px; height: 100%; background: #999 }",
                f"<div><i></i>{words}</div>",
                False,
            ),
            "dots on the list's border": (
                "ul { border-left: 2px solid #999 } li::before { left: -5px }",
                words,
                False,
            ),
            "a quote bar beside a bulleted list": (
                "ul { border-left: 2px solid #999; padding-left: 16px }",
                words,
                True,
            ),
            "a line painted as a background": (
                "ul { background: linear-gradient(#999, #999) 7px 0 / 2px 100% no-repeat }",
                words,
                False,
            ),
            "entries that open on a time": (
                "",
                '<ul><li id="x"><time>9:00</time> Tour</li><li><time>10:00</time> Lunch</li></ul>',
                False,
            ),
            "entries under headings": (
                "",
                '<ul><li id="x"><h3>Tour</h3></li><li><h3>Lunch</h3></li></ul>',
                False,
            ),
            "cards": ("li { background: #eee }", words, False),
            "cards inside the items": (
                "li div { box-shadow: 0 1px 2px #000 }",
                '<ul><li id="x"><div>Dorm</div></li><li><div>Twin</div></li></ul>',
                False,
            ),
            "a dot in the far corner": (
                "li::before { left: auto; right: 4px }",
                words,
                False,
            ),
            "a dot below the text": ("li::before { top: 40px }", words, False),
            "a dot moved below the text": (
                "li::before { transform: translateY(40px) }",
                words,
                False,
            ),
            "a colour key": (
                "li + li::before { background: #c0392b }",
                words,
                False,
            ),
            "a dot on one item": ("li + li::before { display: none }", words, False),
            "a bar": ("li::before { height: 20px }", words, False),
            "an empty tick box": (
                "li::before { background: none; border: 1px solid #000 }",
                words,
                False,
            ),
            "a disc for a picture": (
                "li { padding-left: 60px } li::before { width: 40px; height: 40px; top: -8px }",
                words,
                False,
            ),
        }
        list_cases = {
            "a line down a wrapper's wrapper": (
                f"section {{ position: relative }} section::before {{ {line} left: 7px; top: 0; height: 100% }}",
                f"<section><div>{words}</div></section>",
                False,
            ),
            "a line painted by a clear-ended gradient": (
                "ul { background: linear-gradient(90deg, transparent 7px, #999 7px, #999 9px, transparent 9px) }",
                words,
                False,
            ),
            "a line shorter than the text": (
                f"li::after {{ {line} left: 7px; top: 16px; height: 12px }}",
                words,
                False,
            ),
            "an accent bar beside the heading above": (
                "h2 { position: relative } "
                f"h2::before {{ {line} left: 7px; top: 0; height: 24px }}",
                f"<h2>Rooms</h2>{words}",
                True,
            ),
            "an accent bar in the markup above": (
                "i { display: block; margin-left: 7px; width: 2px; height: 24px; background: #999 }",
                f"<div><i></i>{words}</div>",
                True,
            ),
            "an accent bar drawn in the flow above": (
                "div::before { content: ''; display: block; margin-left: 7px; width: 2px; height: 24px; background: #999 }",
                f"<div>{words}</div>",
                True,
            ),
            "cards by a gradient": (
                "li { background: linear-gradient(#eee, #ddd) }",
                words,
                False,
            ),
            "cards by an outline": ("li { outline: 1px solid #999 }", words, False),
            "a tick in a disc": (
                "li::after { content: ''; position: absolute; left: 6px; top: 7px; width: 2px; height: 4px; border: solid #fff; border-width: 0 1px 1px 0 }",
                words,
                False,
            ),
            "a clipped shape": (
                "li::before { clip-path: polygon(0 50%, 50% 100%, 100% 0) }",
                words,
                False,
            ),
            "a tick box with soft corners": (
                "li::before { width: 14px; height: 14px; background: #fff; border: 1px solid #000; border-radius: 3px }",
                words,
                False,
            ),
            "one item with a button": (
                "",
                '<ul><li id="x">Kettles</li><li>Irons <button>Hire</button></li></ul>',
                True,
            ),
            "dots in each item's own text colour": (
                "li::before { background: currentColor } li + li { color: #c0392b }",
                words,
                True,
            ),
            "an empty box holding a zero-width space": (
                "li::before { content: '\\200B' }",
                words,
                True,
            ),
        }
        runs = [
            *itertools.product(DOT_WAYS, cases.items()),
            *(("the item's ::before", case) for case in list_cases.items()),
        ]
        for way, (name, (more, body, read)) in runs:
            with self.subTest(way=way, name=name):
                css, body = dot_drawn_by(way, f"{dot}{more}", body)
                got = main_of(body, f"<style>{css}</style>")
                self.assertEqual("marker-place" in got["x"], read)
                self.assertEqual("dot-size" in got["x"], read)

    # #966
    def test_a_dot_inside_an_item_is_a_bullet_only_with_nothing_on_it_and_no_line(self):
        def items(inside):
            return f'<ul><li id="x">{inside}</li><li>{inside}</li></ul>'

        plain = items("<s></s><b>Kettles</b>")
        line = "content: ''; position: absolute; width: 2px; background: #999;"
        cases = {
            "a plain dot": ("", plain, True),
            "a dot in a wrapper of its own": (
                "s { display: block }",
                items("<div><s></s></div><b>Kettles</b>"),
                True,
            ),
            "a dot on an empty element's ::before": (
                "s { all: unset } s::before { content: ''; display: block; width: 6px; height: 6px; background: #000 }",
                plain,
                True,
            ),
            "a dot centred beside wrapped text": (
                "li { align-items: center }",
                items(f"<s></s><b>{WRAPS}</b>"),
                True,
            ),
            "a ::before centred beside wrapped text": (
                "li { position: relative; padding-left: 20px } li::before { content: ''; position: absolute; left: 0; top: 50%; width: 6px; height: 6px; background: #000 }",
                items(f"<b>{WRAPS * 2}</b>"),
                True,
            ),
            "a dot set below its text": (
                "s { position: relative; top: 60px }",
                plain,
                False,
            ),
            "a dot after the text": ("", items("<b>Kettles</b><s></s>"), False),
            "a dot after its text in the markup, hung before it": (
                "li { position: relative; padding-left: 20px } s { position: absolute; left: 0; top: 6px }",
                items("<b>Kettles</b><s></s>"),
                True,
            ),
            "a dot trailing the text by ::after": (
                "b { margin-left: 20px } li::after { content: ''; width: 6px; height: 6px; background: #000 }",
                items("<b>Kettles</b>"),
                False,
            ),
            "a letter in a disc by ::before": (
                "li::before { content: 'A'; width: 20px; height: 20px; border-radius: 50%; background: #ddd }",
                items("<b>Kettles</b>"),
                False,
            ),
            "a dot in a nested list": (
                "ul ul { order: -1 }",
                '<ul><li id="x"><ul><li><s></s></li></ul><b>Kettles</b></li></ul>',
                False,
            ),
            "a hidden dot": ("s { opacity: 0 }", plain, False),
            "a dot holding a letter": (
                "li { position: relative; padding-left: 30px } s { position: absolute; left: 0; top: 0; width: 20px; height: 20px; color: #fff }",
                items("<b>Kettles</b><s>A</s>"),
                False,
            ),
            "a dot holding a drawing": (
                "s { display: block }",
                items("<s><svg></svg></s><b>Kettles</b>"),
                False,
            ),
            "a tick typed on the dot": ("s::after { content: '✓' }", plain, False),
            "a tick drawn on the dot": (
                "s::before { content: ''; display: block; width: 2px; height: 4px; border: solid #fff; border-width: 0 1px 1px 0 }",
                plain,
                False,
            ),
            "a dot with an empty, sizeless ::after": (
                "s::after { content: '' }",
                plain,
                True,
            ),
            "a dot in a disc": (
                "s { display: block } div { padding: 6px; border-radius: 50%; background: #ddd }",
                items("<div><s></s></div><b>Kettles</b>"),
                False,
            ),
            "a dot on a disc drawn by the item": (
                "li { position: relative; padding-left: 9px } li::before { content: ''; position: absolute; left: 0; top: 0; width: 24px; height: 24px; border-radius: 50%; background: #ddd } s { margin-top: 9px }",
                plain,
                False,
            ),
            "a dot under a second element": (
                "li { position: relative } u { position: absolute; left: 1px; top: 1px; width: 3px; height: 3px; background: #fff }",
                items("<s></s><u></u><b>Kettles</b>"),
                False,
            ),
            "a picture over the dot": (
                "li { position: relative } li::after { content: ''; position: absolute; left: 0; top: 0; width: 6px; height: 6px; background: linear-gradient(#fff, #999) }",
                plain,
                False,
            ),
            "a masked shape over the dot": (
                "li { position: relative } li::after { content: ''; position: absolute; left: 0; top: 0; width: 6px; height: 6px; mask-image: linear-gradient(#fff, #999) }",
                plain,
                False,
            ),
            "a tick typed over the dot": (
                "li { position: relative } li::after { content: '✓'; position: absolute; left: 0; top: 0; width: 6px; height: 6px; }",
                plain,
                False,
            ),
            "a dot in a gradient disc": (
                "s { display: block } div { padding: 6px; border-radius: 50%; background: linear-gradient(#ddd, #ccc) }",
                items("<div><s></s></div><b>Kettles</b>"),
                False,
            ),
            "a status dot on a second, centred line": (
                "li { display: block; text-align: center } p { margin: 0 } p + p::before { content: ''; display: inline-block; width: 6px; height: 6px; background: #000 }",
                items("<p>Dorm bed</p><p>Free now</p>"),
                False,
            ),
            "a status dot element hung on a second line": (
                "li { display: block } p { margin: 0; padding-left: 20px; position: relative } s { position: absolute; left: 0; top: 6px }",
                items("<p>Dorm bed</p><p><s></s>Free now</p>"),
                False,
            ),
            "a dot on a hidden tag": (
                "u { display: none } u::before { content: ''; position: absolute; left: 0; top: 6px; width: 6px; height: 6px; background: #000 } li { position: relative; padding-left: 20px }",
                items("<b>Dorm</b><u>New</u>"),
                False,
            ),
            "a hidden tip's box over the dot": (
                "li { position: relative } u { display: none } u::after { content: ''; position: absolute; left: 0; top: 0; width: 40px; height: 20px; background: #000 }",
                items("<s></s><b>Dorm</b><u>Tip</u>"),
                True,
            ),
            "a radio's ring": (
                "s { border-radius: 50%; background: none; border: 1px solid #000 }",
                plain.replace("<li", "<li role=radio"),
                False,
            ),
            "an element holding a zero-width space": (
                "",
                items("<s>&#8203;</s><b>Kettles</b>"),
                True,
            ),
            "a hover fill scaled to nothing": (
                "li { position: relative } b::after { content: ''; position: absolute; inset: 0; background: #eee; transform: scaleX(0) }",
                plain,
                True,
            ),
            "an icon that draws itself": (
                "x-icon { width: 20px; height: 20px; border-radius: 50%; background: #ddd }",
                items("<x-icon></x-icon><b>Kettles</b>"),
                False,
            ),
            "a line down each item beside its dots": (
                f"li {{ position: relative }} li::after {{ {line} left: 12px; top: 0; height: 100% }}",
                plain,
                False,
            ),
            "a clear sheet over the item": (
                "li { position: relative } b::after { content: ''; position: absolute; inset: 0 }",
                plain,
                True,
            ),
            "a dot in a tag": (
                "em { background: #eee; padding: 4px 8px } s { display: inline-block; margin-right: 6px }",
                items("<em><s></s>Open</em>"),
                False,
            ),
            "a line on each item's border": (
                "li { border-left: 2px solid #999 } s { margin-left: -4px }",
                plain,
                False,
            ),
            "a line on the border of each item's text": (
                "div { position: relative; border-left: 2px solid #999; padding-left: 16px } s { position: absolute; left: -4px; top: 6px }",
                items("<div><s></s>Kettles</div>"),
                False,
            ),
            "a line under each dot in the markup": (
                "div { display: flex; flex-direction: column; align-items: center } u { width: 2px; height: 30px; background: #999 }",
                items("<div><s></s><u></u></div><b>Kettles</b>"),
                False,
            ),
            "a line drawn by the item's ::before": (
                f"li {{ position: relative }} li::before {{ {line} left: 2px; top: 14px; height: 100% }}",
                plain,
                False,
            ),
            "a line drawn by the text's wrapper": (
                f"div {{ position: relative; padding-left: 16px }} div::after {{ {line} left: 2px; top: 14px; height: 100% }} s {{ position: absolute; left: 0; top: 6px }}",
                items("<div><s></s>Kettles</div>"),
                False,
            ),
        }
        style = "ul { list-style: none; margin: 0; padding: 0 } li { display: flex; gap: 10px } s { width: 6px; height: 6px; flex: none; background: #000 } "
        for name, (more, body, read) in cases.items():
            with self.subTest(name=name):
                got = main_of(body, f"<style>{style}{more}</style>")
                self.assertEqual("dot-size" in got["x"], read)

    # #966
    def test_a_dot_inside_an_item_is_outside_where_the_text_hangs_clear_of_it(self):
        dot = "{ content: ''; display: inline-block; width: 6px; height: 6px; background: #000 }"
        for name, item, more, place in (
            ("an element in the line", f"<s></s> {WRAPS}", f"s {dot}", "inside"),
            (
                "an element in a row",
                f"<div><s></s><b>{WRAPS}</b></div>",
                f"s {dot} s {{ flex: none }} div {{ display: flex }}",
                "outside",
            ),
            ("a paragraph's", f"<p>{WRAPS}</p>", f"p::before {dot}", "inside"),
            (
                "a centred paragraph's",
                "<p>Kettles and irons<br>Hire</p>",
                f"p::before {dot} p {{ text-align: center }}",
                "inside",
            ),
            (
                "a hanging paragraph's",
                f"<p>{WRAPS}</p>",
                f"p::before {dot} p {{ padding-left: 20px; text-indent: -20px }}",
                "outside",
            ),
            (
                "a first word's",
                f"<b>Kettles</b> {WRAPS}",
                f"b::before {dot}",
                "inside",
            ),
            (
                "a row with text hidden off the page",
                f"<s></s><b>{WRAPS}</b><u>New</u>",
                f"s {dot} s {{ flex: none }} li {{ display: flex }} u {{ position: absolute; left: -9999px }}",
                "outside",
            ),
        ):
            with self.subTest(name=name):
                got = main_of(
                    f'<ul id="u"><li id="x">{item}</li></ul>',
                    f"<style>ul {{ list-style: none }} {more}</style>",
                )
                self.assertEqual(got["x"].get("marker-place"), place)
                self.assertGreater(float(got["u"].get("indent", 1)), 0)

    def test_a_typed_mark_that_is_no_bullet_gets_no_stamp(self):
        words = '<ul><li id="x"><span>•</span> Kettles</li><li><span>•</span> Irons</li></ul>'
        line = "li { position: relative } li::after { content: ''; position: absolute; left: 2px; top: 14px; width: 2px; height: 100%; background: #999 }"
        for name, more, body, read in (
            ("a plain bullet", "", words, True),
            ("a timeline", line, words, False),
            ("cards", "li { background: #eee }", words, False),
            ("a colour key", "li + li span { color: #c0392b }", words, False),
            ("a footnote's star", "", words.replace("•", "*"), False),
            (
                "a bullet on one item",
                "",
                words.replace("<span>•</span> Irons", "Irons"),
                False,
            ),
        ):
            with self.subTest(name=name):
                got = main_of(body, f"<style>ul {{ list-style: none }} {more}</style>")
                self.assertEqual("marker-size" in got["x"], read)

    def test_a_list_whose_text_or_bullet_has_no_width_gets_no_stamp(self):
        dot = "li::before { content: ''; display: inline-block; width: 6px; height: 6px; background: #000 }"
        for name, more, item in (
            ("a drawn dot", dot, "&#8203;"),
            (
                "a typed bullet",
                "span { display: inline-block; width: 8px; height: 8px; font-size: 0 }",
                "<span>•</span> A",
            ),
        ):
            with self.subTest(name=name):
                got = main_of(
                    f'<ul><li id="x">{item}</li></ul>',
                    f"<style>ul {{ list-style: none }} {more}</style>",
                )
                self.assertNotIn("marker-place", got["x"])

    def test_a_typed_bullet_is_outside_where_its_text_hangs_clear_of_it(self):
        for name, item, more, place in (
            ("inline", f"<span>•</span> {WRAPS}", "", "inside"),
            (
                "flex",
                f"<span>•</span><b>{WRAPS}</b>",
                "li { display: flex }",
                "outside",
            ),
            (
                "a flex row inside",
                f"<div><em><span>•</span></em><b>{WRAPS}</b></div>",
                "div { display: flex }",
                "outside",
            ),
            (
                "table cells",
                f"<span>•</span><b>{WRAPS}</b>",
                "span, b { display: table-cell }",
                "outside",
            ),
            (
                "right to left",
                f"<span>•</span><b>{WRAPS}</b>",
                "ul { direction: rtl } li { display: flex }",
                "outside",
            ),
        ):
            with self.subTest(name=name):
                got = main_of(
                    f'<ul><li id="x">{item}</li></ul>',
                    f"<style>ul {{ list-style: none }} {more}</style>",
                )
                self.assertEqual(got["x"]["marker-place"], place)

    def test_a_centred_lists_indent_is_its_box_and_not_its_lines(self):
        got = main_of(
            '<ul id="u"><li>A</li></ul>',
            "<style>ul { list-style: none; padding: 0 0 0 32px; text-align: center } li::before { content: ''; display: inline-block; width: 6px; height: 6px; background: #000 }</style>",
        )
        self.assertEqual(got["u"]["indent"], "2")

    def test_a_dot_is_placed_through_a_transform_and_right_to_left(self):
        dot = "ul { list-style: none; padding: 0 } li { position: relative } li::before { content: ''; position: absolute; width: 6px; height: 6px; background: #000 } "
        for more, read in (
            (
                "li { padding-left: 24px } li::before { left: 4px; top: 50%; transform: translateY(-50%) }",
                True,
            ),
            ("li::before { left: 0; top: 6px; transform: translateX(-20px) }", True),
            ("li::before { left: 0; top: 6px }", False),
            (
                "ul { direction: rtl } li { padding-right: 24px } li::before { right: 4px; top: 6px }",
                True,
            ),
            ("ul { direction: rtl } li::before { left: 4px; top: 6px }", False),
        ):
            with self.subTest(more=more):
                got = main_of(
                    '<ul><li id="x">Kettles</li></ul>', f"<style>{dot}{more}</style>"
                )
                self.assertEqual("dot-size" in got["x"], read)

    def test_a_marker_with_no_known_width_leaves_the_indent_unjudged(self):
        with tempfile.TemporaryDirectory() as d:
            url = local(d, '<ol type="i"><li>A</li></ol>')
            got = found(url)["vault.list-indent"]
        self.assertEqual(got["answer"], "not judged")

    def test_the_space_between_items_counts_margins_padding_and_paragraphs_inside_them(
        self,
    ):
        got = main_of(
            '<p>One.</p><p>Two.</p><ul id="margin"><li>A</li><li style="margin-top: 8px">B</li><li style="margin-top: 4px">C</li></ul>'
            '<ul id="padding"><li style="padding: 2px 0">A</li><li style="padding: 2px 0">B</li></ul>'
            '<ul id="paras"><li><p style="padding: 4px 0">A</p></li><li><p style="padding: 4px 0">B</p></li></ul>'
            '<ul id="flex"><li style="display: flex"><p style="height: 32px">A</p><p style="align-self: flex-start">a</p></li><li>B</li></ul>'
            '<ul id="nested"><li>A<ul><li>a</li></ul></li><li style="margin-top: 8px">B</li></ul>'
            f'<ul id="wraps"><li>{WRAPS}</li><li>B</li></ul>'
            f'<ul id="tight" style="line-height: 0.9"><li>{WRAPS}</li><li>B</li></ul>'
            '<ul id="links"><li><a href="/a">A</a></li><li><a href="/b">B</a></li></ul>'
            '<ul id="cards"><li><h3>A</h3></li><li><h3>B</h3></li></ul>'
            '<ul id="row" style="display: flex; gap: 40px"><li>A</li><li>B</li></ul>'
            '<ul id="bare" style="list-style: none"><li>A</li><li>B</li></ul>'
            '<aside><ul id="aside"><li>A</li><li>B</li></ul></aside>'
        )
        read = {
            k: tuple(
                got[k].get(n) for n in ("item-gap-least", "item-gap-most", "items-wrap")
            )
            for k in got
            if k != "root"
        }
        none = (None, None, None)
        self.assertEqual(
            read,
            {
                "margin": ("0.25", "0.5", "0"),
                "padding": ("0.25", "0.25", "0"),
                "paras": ("1.5", "1.5", "0"),
                "flex": ("0", "0", "0"),
                "nested": ("0.5", "0.5", "0"),
                "wraps": ("0", "0", "1"),
                "tight": ("0", "0", "1"),
                "links": none,
                "cards": none,
                "row": none,
                "bare": none,
                "aside": none,
            },
        )
        self.assertEqual(got["margin"]["paragraph-gap"], "1")

    def test_paragraphs_parted_by_an_indent_set_no_limit_on_the_items(self):
        got = main_of(
            '<p>One.</p><p>Two.</p><ul id="u"><li>A</li><li>B</li></ul>',
            "<style>p { margin: 0 } p + p { text-indent: 1em }</style>",
        )
        self.assertNotIn("paragraph-gap", got["u"])

    def test_an_unmarked_list_needs_its_role_outside_a_nav_and_a_marked_one_restates_it(
        self,
    ):
        body = {
            '<ul style="list-style: none"><li>A</li></ul>': ("fail", "pass"),
            '<ul><li style="list-style: none">A</li></ul>': ("fail", "pass"),
            '<ul style="list-style: none" role="list"><li>A</li></ul>': (
                "pass",
                "pass",
            ),
            '<ul style="list-style: none" role="listbox"><li role="option">A</li></ul>': (
                "no match",
                "pass",
            ),
            '<nav><ul style="list-style: none"><li>A</li></ul></nav>': (
                "no match",
                "pass",
            ),
            '<nav><ul style="list-style: none" role="list"><li>A</li></ul></nav>': (
                "no match",
                "fail",
            ),
            '<div role="navigation"><ul style="list-style: none" role="list"><li>A</li></ul></div>': (
                "no match",
                "fail",
            ),
            '<ul style="list-style: none"><template></template><li>A</li></ul>': (
                "fail",
                "pass",
            ),
            '<ul role="list"><li>A</li></ul>': ("no match", "fail"),
        }
        with tempfile.TemporaryDirectory() as d:
            for html, answers in body.items():
                with self.subTest(html=html):
                    got = found(local(d, html))
                    self.assertEqual(
                        tuple(
                            got[r]["answer"]
                            for r in ("vault.unstyled-list-role", "vault.native-html")
                        ),
                        answers,
                    )


ARROW = '<path d="M5 12h14M12 5l7 7-7 7"/>'
BODY_FONT = "font: 16px/1.5 sans-serif"


def icon(name, size=24, drawing=ARROW, *, css="", attrs=""):
    return (
        f'<svg id="{name}" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none"'
        f' stroke="currentColor" stroke-width="2" style="{css}" {attrs}>{drawing}</svg>'
    )


def row(lead, text, css="", *, tag="div", attrs=""):
    return f'<{tag} {attrs} style="display: flex; align-items: center; gap: 16px; {BODY_FONT}; {css}">{lead}<span>{text}</span></{tag}>'


LABEL_OFF_MOST = 0.125  # guess, #947


ICON_RECORDS = (
    "vault.icon-size",
    "vault.icon-label-size",
    "vault.icon-label-place",
    "vault.avatar-gap",
    "vault.icon-stroke",
    "vault.icon-ends",
    "vault.icon-colour",
)
ICON_BLOCKS = blocks_of(ICON_RECORDS)


def failing(body):
    with tempfile.TemporaryDirectory() as d:
        got = found(local(d, body), ICON_BLOCKS, {})
    return {r for r, f in got.items() if f["answer"] == "fail"}


class TheIcons(unittest.TestCase):
    def test_a_charts_legend_keys_are_no_interface_icons_1055(self):
        def key(drawing, width=26, height=18):
            return f'<svg width="{width}" height="{height}">{drawing}</svg>'

        def legend(*keys, tag="span"):
            items = "".join(
                f'<{tag} style="display: inline-flex; align-items: center; gap: 8px">{k}Draws</{tag}>'
                for k in keys
            )
            return f'<div style="display: flex; gap: 24px; {BODY_FONT}">{items}</div>'

        line = key(
            '<line x1="0" x2="26" y1="9" y2="9" stroke="black" stroke-width="2"/>'
        )
        band = key(
            '<line x1="0" x2="34" y1="9" y2="9" stroke="black" stroke-width="6"/>', 34
        )
        dot = key('<circle cx="6" cy="6" r="5"/>', 12, 12)
        sprite = key('<use href="#s"/>', 26, 26)
        symbol = '<svg width="0" height="0" style="position: absolute"><symbol id="s" viewBox="0 0 24 24"><path d="M4 4h16v16z"/></symbol></svg>'

        round_icon = row(
            icon("i", 24, '<path d="M4 12h16" stroke-linecap="round"/>'), "Lockers"
        )
        self.assertEqual(failing(legend(line, band, dot) + round_icon), set())
        bare = key('<path d="M4 4h16v16z"/>', 26, 26)
        chart = key('<path d="M0 0h600v300z"/>', 600, 300)
        for name, body in (
            (
                "a set icon at an off-set size",
                legend(line, dot) + row(icon("i", 26), "Lockers"),
            ),
            ("one drawing with no viewBox", legend(bare)),
            (
                "a lone drawing beside a chart",
                f"<div><span>{bare}Draws</span>{chart}</div>",
            ),
            ("lone drawings in the body's rows", row(bare, "Draws") * 2),
            ("sprite icons", symbol + legend(sprite, sprite)),
            ("icons in controls", legend(band, band, tag="button")),
        ):
            with self.subTest(name):
                self.assertIn("vault.icon-size", failing(body))

    def test_each_figure_is_held_at_its_edge_947(self):
        def sized(size, text=16, stroke=0):
            fixed = icon(
                "i",
                size,
                '<path d="M4 4h16v16z" fill="currentColor" stroke="none"/>'
                if not stroke
                else f'<circle cx="12" cy="12" r="8" stroke-width="{stroke * 24 / size}"/>',
            )
            return row(fixed, "Lockers", f"font-size: {text}px")

        def tile(lines):
            box = f'<span style="display: flex; padding: 8px; background: #eee">{sized(24)}</span>'
            box = box.replace("<span>Lockers</span>", "")
            return row(box, "<br>".join(["Room"] * lines), "line-height: 22px")

        def face(gap, css=""):
            return row(
                '<span class="avatar" style="width: 40px; height: 40px"></span>',
                "Ana",
                f"gap: {gap}px; {css}",
            )

        def nudged(px):
            return row(
                icon(
                    "i",
                    20,
                    css=f"position: relative; top: {px}px",
                    drawing='<path d="M4 4h16v16z" fill="currentColor" stroke="none"/>',
                ),
                "Lockers",
            )

        for passes, fails, record in (
            (sized(20), sized(18), "vault.icon-size"),
            (
                "".join(sized(n, n) for n in (16, 20, 24)),
                "".join(sized(n, n) for n in (16, 20, 24, 32)),
                "vault.icon-size",
            ),
            (sized(24), sized(24, 15), "vault.icon-label-size"),
            (
                sized(24).replace("1.5 sans", "2 sans"),
                sized(24, 15).replace("1.5 sans", "2 sans"),
                "vault.icon-label-size",
            ),
            (
                sized(20).replace("1.5 sans", "1.25 sans"),
                sized(20).replace("1.5 sans", "1.2 sans"),
                "vault.icon-label-size",
            ),
            (sized(16), sized(16, 17), "vault.icon-label-size"),
            (sized(12), sized(16, 20), "vault.icon-label-size"),
            (tile(2), tile(1), "vault.icon-label-size"),
            (nudged(1), nudged(3), "vault.icon-label-place"),
            (face(12), face(11), "vault.avatar-gap"),
            (face(24), face(25), "vault.avatar-gap"),
            (sized(16, stroke=1.5), sized(16, stroke=1.3), "vault.icon-stroke"),
            (sized(24, stroke=2), sized(24, stroke=2.2), "vault.icon-stroke"),
            (
                row(
                    icon("i", 48, '<circle cx="12" cy="12" r="8" stroke-width=".5"/>'),
                    "Lockers",
                    "font-size: 40px",
                ),
                row(
                    icon("i", 48, '<circle cx="12" cy="12" r="8" stroke-width=".45"/>'),
                    "Lockers",
                    "font-size: 40px",
                ),
                "vault.icon-stroke",
            ),
        ):
            with self.subTest(record, fails=fails):
                self.assertEqual(failing(passes), set())
                self.assertEqual(failing(fails), {record})

    def test_a_label_no_set_size_fits_takes_the_nearest_one_977(self):
        def heading(size):
            return row(icon("i", size), "Lockers", "font-size: 25px; line-height: 1.2")

        self.assertEqual(failing(heading(24)), set())
        self.assertIn("vault.icon-label-size", failing(heading(16)))
        self.assertIn("vault.icon-label-size", failing(heading(32)))
        self.assertEqual(failing(heading(25)), {"vault.icon-size"})
        with tempfile.TemporaryDirectory() as d:
            got = found(local(d, row(icon("i", 20), "Lockers")), ICON_BLOCKS, {})
        self.assertEqual(got["vault.icon-label-size"]["answer"], "pass")
        small = "font-size: 13px; line-height: 1.15"
        self.assertNotIn(
            "vault.icon-label-size", failing(row(icon("i", 16), "Lockers", small))
        )
        tall = "font-size: 28px; line-height: 1.1; gap: 8px"
        self.assertEqual(failing(row(icon("i", 32), "Lockers", tall)), set())

    def test_a_token_or_an_inherited_text_colour_passes_947(self):
        bare = '<svg viewBox="0 0 24 24" width="24" height="24"><path d="M0 0h9v9z"/></svg>'
        for css, want in (
            ("fill: currentColor", set()),
            ("fill: var(--ink, #c00)", set()),
            ("fill: #c00", {"vault.icon-colour"}),
        ):
            with self.subTest(css):
                body = f'<div style="{css}"><a href="/" style="color: #00c">{bare}</a></div>'
                self.assertEqual(failing(body), want)

    def test_an_interface_icon_is_sized_by_its_drawing_as_drawn_947(self):
        got = stamped(
            icon("plain", 20)
            + icon("padded", 40, css="box-sizing: border-box; padding: 8px")
            + icon("wide", 40, css="width: 90px; height: 24px")
            + f'<span style="display: inline-block; transform: scale(.5)">{icon("half", 40)}</span>'
            + '<button><i id="glyph" class="icon" style="font: 20px/1 sans-serif">\u2605</i></button>'
        )
        self.assertEqual(
            {k: got[k].get("icon-size") for k in ("plain", "padded", "wide", "half")},
            {"plain": "20", "padded": "24", "wide": "24", "half": "20"},
        )
        self.assertEqual(got["glyph"]["icon-size"], "20")

    def test_a_picture_a_logo_a_flag_and_words_are_no_interface_icon_947(self):
        got = stamped(
            icon("large", 64)
            + '<svg id="spark" viewBox="0 0 96 24" width="40" height="10"><path d="M0 0h9v9z"/></svg>'
            + f'<a class="mark" href="/">{icon("mark")}</a>'
            + icon("logo", attrs='class="logo-small"')
            + icon(
                "flag",
                24,
                ARROW.replace("/>", ' stroke="#c00"/>') + ARROW,
                attrs='class="flag-gb"',
            )
            + '<button><span id="words" class="icon-label">Save</span></button>'
            + '<a href="/"><img id="photo" alt="" width="24" height="24" src="room.png"></a>',
            parts={"logo": ".mark"},
        )
        for name in ("large", "spark", "mark", "logo", "flag", "words", "photo"):
            with self.subTest(name):
                self.assertNotIn("icon-size", got[name])

    def test_an_icon_is_set_against_the_text_beside_it_947(self):
        got = stamped(
            row(icon("beside", 20), "Lockers")
            + f'<div style="{BODY_FONT}; display: grid; justify-items: start">{icon("above", 20)}<span>Lockers</span></div>'
            + row(icon("far", 12), "Lockers", "justify-content: space-between")
            + f'<a href="/" style="{BODY_FONT}">{icon("counted", 20)}<span>4</span></a>'
        )
        self.assertEqual(
            (got["beside"]["label-share"], got["beside"]["line-share"]),
            ("1.25", "0.83"),
        )
        for name in ("above", "far", "counted"):
            with self.subTest(name):
                self.assertNotIn("label-share", got[name])

    def test_a_tile_is_set_against_the_whole_text_block_947(self):
        tile = '<span id="NAME" style="display: flex; padding: 12px; background: #eee">{}</span>'
        got = stamped(
            row(tile.replace("NAME", "even").format(icon("in", 24)), "Quiet<br>rooms")
            + row(tile.replace("NAME", "short").format(icon("in2", 24)), "A<br>b<br>c")
        )
        self.assertEqual(
            (got["even"]["tile-off"], got["short"]["tile-off"]), ("0", "24")
        )
        for name in ("even", "short"):
            self.assertLessEqual(float(got[name]["label-off"]), LABEL_OFF_MOST)
        self.assertNotIn("label-share", got["in"])

    def test_where_an_icon_sits_depends_on_what_holds_its_label_947(self):
        text = "Bring<br>a towel"
        top, mid = "align-items: flex-start", ""
        got = stamped(
            f"<ul><li>{row(icon('first'), text, top)}</li><li>{row(icon('centred'), text, mid)}</li></ul>"
            f'<div role="alert">{row(icon("high"), text, top)}</div><div role="alert">{row(icon("whole"), text, mid)}</div>'
            + row(icon("either"), text, top)
            + row(icon("or"), text, mid)
            + f'<p style="{BODY_FONT}">{icon("base", 16)} Lockers</p>'
            f'<p style="{BODY_FONT}">{icon("middle", 20, css="vertical-align: middle")} Lockers</p>'
        )
        off = {k: float(v["label-off"]) for k, v in got.items() if "label-off" in v}
        for name in ("first", "whole", "either", "or", "middle"):
            with self.subTest(name):
                self.assertLessEqual(off[name], LABEL_OFF_MOST)
        for name in ("centred", "high", "base"):
            with self.subTest(name):
                self.assertGreater(off[name], LABEL_OFF_MOST)

    def test_a_wrapped_buttons_icon_is_judged_by_its_own_label_976(self):
        def button(name):
            return (
                '<a href="/" style="display: inline-flex; align-items: center; gap: 8px; border: 1px solid">'
                f"{icon(name, 16)}<span>Log tingle<br>in WhatsApp</span></a>"
            )

        def led(name, tag, attrs=""):
            return row(icon(name, 16), "Bring<br>a towel", tag=tag, attrs=attrs)

        itself = '<a id="itself" class="icon" href="/" aria-label="Call">&#9733;</a>'
        got = stamped(
            f'<p style="{BODY_FONT}">Finish the move, then {button("in-p")}</p>'
            f'<ul style="{BODY_FONT}"><li>Then {button("in-li")}</li>{led("li", "li")}</ul>'
            f'<div style="{BODY_FONT}">{led("p", "p")}</div>'
            f'<p style="{BODY_FONT}; display: flex; gap: 8px; align-items: center">'
            f'{icon("by-a-link", 16)}<a href="/">Bring<br>a towel</a></p>'
            f'<a href="/" style="display: block; {BODY_FONT}">{led("card", "p")}</a>'
            f'<ul style="{BODY_FONT}">{led("option", "li", "role=option")}</ul>'
            f"<ul>{row(itself, 'Bring<br>a towel', tag='li')}</ul>"
        )
        names = ("in-p", "in-li", "li", "p", "by-a-link", "card", "option", "itself")
        self.assertEqual(
            {n: float(got[n]["label-off"]) <= LABEL_OFF_MOST for n in names},
            {n: n.startswith("in-") for n in names},
        )

    def test_a_leading_avatars_gap_and_its_like_rows_are_read_947(self):
        face = (
            '<span id="NAME" class="avatar" style="width: 40px; height: 40px">AB</span>'
        )
        rows = "".join(
            f"<li>{row(face.replace('NAME', n), 'Ana', f'gap: {gap}px')}</li>"
            for n, gap in (("a", 12), ("b", 12), ("c", 20))
        )
        got = stamped(
            f'<ul id="uneven">{rows}</ul>'
            + f'<div dir="rtl">{row(face.replace("NAME", "rtl"), "Ana")}</div>'
            + f'<div style="display: flex; {BODY_FONT}"><span>Ana</span>{face.replace("NAME", "after")}</div>'
            + row(icon("small", 24), "Ana")
        )
        self.assertEqual(
            [got[n].get("lead-gap") for n in ("a", "c", "rtl", "after", "small")],
            ["12", "20", "16", None, None],
        )
        self.assertEqual(got["uneven"]["lead-gaps"], "2")

    def test_a_stroke_is_read_as_drawn_against_its_size_947(self):
        got = stamped(
            icon("lucide", 16)
            + icon("twelve", 12)
            + icon("between", 21)
            + icon("big", 48, attrs='vector-effect="non-scaling-stroke"')
            + row(icon("bold"), "Lockers", "font-weight: 700")
            + icon("on-dark", css="color: #fff")
            + icon("solid", drawing='<path d="M0 0h9v9z" fill="currentColor"/>')
        )
        self.assertEqual(
            [
                got["lucide"][k]
                for k in ("stroke", "stroke-thinnest", "stroke-least", "stroke-most")
            ],
            ["1.33", "1.33", "1.4", "1.6"],
        )
        self.assertEqual(got["twelve"]["stroke-least"], "0.9")
        self.assertEqual(
            (got["between"]["stroke-least"], got["between"]["stroke-most"]),
            ("1.46", "1.91"),
        )
        for name in ("big", "bold", "on-dark"):
            with self.subTest(name):
                self.assertNotIn("stroke", got[name])
                self.assertIn("stroke-thinnest", got[name])
        self.assertNotIn("stroke-thinnest", got["solid"])

    def test_ends_and_corners_are_read_only_where_a_line_has_them_947(self):
        cap = 'stroke-linecap="round" stroke-linejoin="round"'
        got = stamped(
            icon("arrow", attrs=cap)
            + icon("line", drawing='<path d="M5 12h14"/><path d="M6 6l12 12"/>')
            + icon("ring", drawing='<circle cx="12" cy="12" r="8"/>')
            + icon("shut", drawing='<path d="M4 4h16v16z"/>')
            + icon("arc", drawing='<path d="M4 12a8 8 0 0 1 16 0"/>')
            + icon(
                "cut",
                drawing='<path d="M5 12h14" stroke-linecap="square"/><path d="M5 9h14"/>',
            )
        )
        self.assertEqual(
            (got["arrow"]["caps"], got["arrow"]["joins"]), ("round", "round")
        )
        self.assertEqual(
            (got["line"]["caps"], got["line"].get("joins")), ("square", None)
        )
        self.assertEqual(
            (got["ring"].get("caps"), got["ring"].get("joins")), (None, None)
        )
        self.assertEqual(
            (got["shut"].get("caps"), got["shut"]["joins"]), (None, "mitre")
        )
        self.assertEqual(got["cut"]["caps"], "square")
        self.assertNotIn("joins", got["arc"])

    def test_a_colour_that_does_not_follow_the_texts_is_named_where_it_is_set_947(self):
        solid = '<path id="NAME" d="M0 0h9v9z" stroke="none" FILL/>'

        def shape(name, fill):
            return solid.replace("NAME", name).replace("FILL", fill)

        masked = "<mask>" + shape("p5", 'fill="#fff"') + "</mask>"
        got = stamped(
            icon("follows", drawing=shape("p1", 'fill="currentColor"'))
            + icon("fixed", drawing=shape("p2", 'fill="#c00"'))
            + icon("token", drawing=shape("p3", 'fill="var(--ink, #c00)"'))
            + icon("same", css="color: #c00", drawing=shape("p4", 'fill="#c00"'))
            + '<svg id="unset" viewBox="0 0 24 24" width="24" height="24"><path d="M0 0h9v9z"/></svg>'
            + icon("masked", drawing=masked)
            + icon(
                "brand",
                attrs='aria-label="Telegram"',
                drawing=shape("p6", 'fill="#0a0"'),
            )
        )
        self.assertEqual(
            {k: v["fixed-fill"] for k, v in got.items() if "fixed-fill" in v},
            {"p2": "rgb(204, 0, 0)", "p4": "rgb(204, 0, 0)", "unset": "rgb(0, 0, 0)"},
        )
        self.assertFalse(any("fixed-stroke" in v for v in got.values()))

    def test_a_sprites_drawing_is_read_through_its_use_947(self):
        got = stamped(
            '<svg style="display: none"><symbol id="s" viewBox="0 0 24 24">'
            '<path id="red" d="M0 0h9v9z" fill="#c00"/>'
            '<path id="line" d="M5 12h14" fill="none" stroke="currentColor" stroke-width="2"/></symbol></svg>'
            '<svg id="used" width="16" height="16"><use href="#s"/></svg>'
        )
        self.assertEqual(got["used"]["stroke-thinnest"], "1.33")
        self.assertEqual(got["used"]["stroke-scale"], "0.6667")
        self.assertEqual(got["red"]["fixed-fill"], "rgb(204, 0, 0)")
        self.assertNotIn("fixed-fill", got["used"])
        self.assertNotIn("fixed-stroke", got["line"])

    def test_the_stroke_figures_are_the_records_947(self):
        text = pathlib.Path(RULES, "imagery.md").read_text()
        said = re.search(r"### vault\.icon-stroke\n(?:- .*\n)*?- output: (.*)", text)[1]
        for words in (
            "1.5 px at 16 px",
            "1.5 to 1.75 px at 18 to 20 px",
            "1.75 to 2 px at 24 px",
            "1 to 1.25 px at 12 px where the set's 12 px drawing is thinner, else its 16 px stroke",
        ):
            self.assertIn(words, said)
        sizes = (12, 16, 18, 20, 24)
        got = stamped("".join(icon(f"i{n}", n) for n in sizes))
        slack = dom.STROKE_SLACK
        self.assertEqual(
            [
                (
                    round(float(got[f"i{n}"]["stroke-least"]) + slack, 2),
                    round(float(got[f"i{n}"]["stroke-most"]) - slack, 2),
                )
                for n in sizes
            ],
            [(1, 1.5), (1.5, 1.5), (1.5, 1.75), (1.5, 1.75), (1.75, 2)],
        )

    def test_a_masked_an_icon_fonts_and_a_listed_svg_icon_are_read_947(self):
        file = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='22' height='22'/%3E"
        got = stamped(
            "<style>.fa::before { content: '\\2605'; font-family: 'Font Awesome 6 Free' }"
            ".icon-bed { display: inline-block; width: 22px; height: 22px; background: red; mask: linear-gradient(#000, #000) }</style>"
            '<div><i id="font" class="fa fa-bed" style="font-size: 22px"></i> Beds</div>'
            '<div><span id="mask" class="icon-bed"></span> Beds</div>'
            f'<ul><li><img id="file" src="{file}" alt="" width="22" height="22"> Beds</li></ul>'
            '<div><span id="empty"></span><i id="words">Beds</i></div>'
        )
        self.assertEqual(
            {
                n: got.get(n, {}).get("icon-size")
                for n in ("font", "mask", "file", "empty", "words")
            },
            {"font": "22", "mask": "22", "file": "22", "empty": None, "words": None},
        )

    def test_a_flag_of_one_colour_is_an_icon_and_a_nations_is_not_947(self):
        nation = (
            '<path d="M0 0h24v8H0z" fill="#c00"/><path d="M0 8h24v8H0z" fill="#fff"/>'
        )
        got = stamped(
            icon("report", attrs='class="lucide-flag"')
            + icon("nation", drawing=nation, attrs='class="flag"')
        )
        self.assertIn("icon-size", got["report"])
        self.assertNotIn("icon-size", got["nation"])

    def test_a_number_labels_an_icon_and_a_badges_count_does_not_947(self):
        got = stamped(row(icon("phone"), "+44 1632 960000") + row(icon("cart"), "12"))
        self.assertIn("label-off", got["phone"])
        self.assertNotIn("label-off", got["cart"])

    def test_only_the_face_beside_the_text_leads_a_pile_947(self):
        face = '<img id="NAME" class="avatar" alt="" style="width: 40px; height: 40px; margin-left: -8px">'
        pile = "".join(face.replace("NAME", n) for n in ("back", "front"))
        body = f'<div style="display: flex; {BODY_FONT}">{pile}<span style="margin-left: 16px">Ana and Ben</span></div>'
        got = stamped(body)
        self.assertEqual(
            (got["back"].get("lead-gap"), got["front"]["lead-gap"]), (None, "16")
        )

    def test_an_avatars_name_and_status_are_no_avatar_947(self):
        got = stamped(
            row(
                '<span id="face" class="user-avatar" style="width: 40px; height: 40px"></span>',
                "Ana",
            )
            + row(
                '<span id="status" class="avatar-status" style="width: 40px; height: 40px"></span>',
                "Ana",
            )
        )
        self.assertIn("lead-gap", got["face"])
        self.assertNotIn("lead-gap", got["status"])

    def test_only_a_messages_own_box_centres_its_icon_on_the_whole_message_947(self):
        def item(name, text="One two<br>three"):
            lead = icon(name, css="flex: none")
            return f'<div style="display: flex; align-items: flex-start; {BODY_FONT}">{lead}<p style="margin: 0">{text}</p></div>'

        listed = item("NAME").replace("<div", "<li", 1).replace("</div>", "</li>")
        got = stamped(
            f'<div class="alert-info">{item("message")}</div>'
            f'<div class="hero-banner"><p>Stay</p>{item("hero")}</div>'
            f'<div class="noticeboard">{item("board")}</div>'
            f'<div role="alert"><ul>{listed.replace("NAME", "listed")}</ul></div>'
        )
        self.assertEqual(
            {
                n: float(got[n]["label-off"]) > LABEL_OFF_MOST
                for n in ("message", "hero", "board", "listed")
            },
            {"message": True, "hero": False, "board": False, "listed": False},
        )

    def test_a_dark_ground_frees_the_stroke_whatever_the_ink_947(self):
        def on(name, css):
            return f'<div style="{css}">{icon(name, css="color: #9ca3af")}</div>'

        got = stamped(
            on("dark", "background: #111")
            + on("pale", "background: #fff")
            + on("bare", "")
        )
        self.assertEqual(
            {n: "stroke" in got[n] for n in ("dark", "pale", "bare")},
            {"dark": False, "pale": True, "bare": True},
        )

    def test_a_symbols_own_box_group_and_nested_use_scale_its_stroke_947(self):
        line = '<path d="M1 4h9" stroke="currentColor" stroke-width="1.5"/>'
        got = stamped(
            f'<svg style="display: none"><symbol id="small" viewBox="0 0 16 16">{line}</symbol>'
            f'<symbol id="group" viewBox="0 0 24 24"><g transform="scale(.5)">{line}</g></symbol>'
            '<symbol id="nest" viewBox="0 0 24 24"><use href="#small"/></symbol></svg>'
            + icon("boxed", drawing='<use href="#small"/>')
            + icon("grouped", drawing='<use href="#group"/>')
            + icon("nested", drawing='<use href="#nest"/>')
            + icon("elsewhere", drawing='<use href="/sprite.svg#bed"/>')
        )
        self.assertEqual(
            {
                n: got[n].get("stroke-thinnest")
                for n in ("boxed", "grouped", "nested", "elsewhere")
            },
            {"boxed": "2.25", "grouped": "0.75", "nested": "2.25", "elsewhere": None},
        )
        self.assertNotIn("caps", got["elsewhere"])


class TheLinks(unittest.TestCase):
    def answers(self, body, record):
        with tempfile.TemporaryDirectory() as d:
            return found(local(d, body), LINK_BLOCKS, {})[record]["answer"]

    def test_a_link_name_is_the_one_a_screen_reader_reads_960(self):
        got = stamped(
            '<a id="a" href="/a">Edit <span style="display: none">address</span></a>'
            '<a id="b" href="/b" aria-label="Edit">Change</a>'
            '<a id="c" href="/c">Edit <span style="position: absolute; clip-path: inset(50%)">name</span></a>'
            '<a id="d" href="/d" target="_blank" aria-hidden="true">Edit</a>'
        )
        self.assertEqual(got["a"]["name-leads-to"], "file:///a file:///b")
        self.assertEqual(got["b"]["name-leads-to"], "file:///a file:///b")
        self.assertEqual(got["c"]["name-leads-to"], "file:///c")
        self.assertNotIn("name-leads-to", got["d"])
        self.assertNotIn("new-tab", got["d"])

    def test_a_name_leaves_out_hidden_text_and_keeps_text_whose_wrapper_has_no_box_960(
        self,
    ):
        got = stamped(
            '<button id="a">Rooms <span style="display: none">help</span></button>'
            '<button id="b"><span style="display: contents">Help</span></button>'
            '<a id="c" href="/a" target="_blank">Rules <span style="display: contents">(new tab)</span></a>'
        )
        self.assertEqual(
            (got["a"]["name"], got["b"]["name"], got["c"]["new-tab"]),
            ("Rooms", "Help", "Rules (new tab)"),
        )
        counted = stamped(
            '<p id="p">See <span style="display: contents">our</span> <a href="/a"><span style="display: contents">bar</span></a></p>'
        )
        self.assertEqual(counted["p"]["paragraph-links"], "1")

    def test_a_link_drawn_in_an_svg_leaves_the_page_readable_960(self):
        got = stamped(
            '<svg viewBox="0 0 9 9"><a href="/a"><rect width="9" height="9"/><text>Lisbon</text></a><a href="#b"><text>Porto</text></a></svg>'
            '<nav><svg viewBox="0 0 9 9"><a href="#b"><text>Porto</text></a></svg></nav><h2 id="b">Porto</h2>'
            '<a id="c" href="/c">Rooms</a><a href="/c">Rooms</a>'
        )
        self.assertEqual(got["c"]["name-leads-to"], "file:///c")

    def test_a_link_with_a_buttons_role_is_not_a_link_by_name_960(self):
        got = stamped(
            '<a id="a" role="button" href="#1">Next</a><a role="button" href="#2">Next</a><a href="/a">Rooms</a><a href="/b">Bar</a>'
        )
        self.assertNotIn("name-leads-to", got["a"])

    def test_one_page_written_two_ways_is_one_address_960(self):
        got = stamped(
            '<a id="a" href="/a/">Rooms</a><a href="/a">Rooms</a><a href="/a/index.html">Rooms</a><a href="/a#">Rooms</a>'
        )
        self.assertEqual(got["a"]["name-leads-to"], "file:///a")
        got = stamped(
            '<a id="a" href="http://www.x.example/a">Rooms</a><a href="https://x.example/a">Rooms</a>'
        )
        self.assertEqual(got["a"]["name-leads-to"], "https://x.example/a")

    def test_links_are_counted_by_sentence_and_paragraph_960(self):
        link = '<a href="/{0}">{0}</a>'.format
        got = stamped(
            f'<p id="two">See {link("bar")} and {link("roof")}. Then {link("yard")}.</p>'
            f'<p id="notes">Prices rose<sup><a href="#n1">1</a></sup> in May <a href="#n2">[2]</a>, and <a href="#deposit">deposit</a> too.</p>'
            '<dl><dt id="deposit">Deposit</dt><dd id="n1">One</dd></dl>'
            f'<p id="list">Tags: {link("beach")}, {link("surfing")}, {link("breakfast")}</p>'
            f'<p id="run">See {link("beach")}, {link("surfing")}, {link("breakfast")}.</p>'
            f'<nav><p id="nav">Go to {link("one")} or {link("two")}.</p></nav>'
            f'<p id="legal">By signing up you agree to the {link("terms")}, {link("privacy-policy")} and {link("cookie-policy")}</p>'
            f'<p id="more">Read more on this in our guides: {link("beach")}, {link("surfing")}, {link("breakfast-hours")}, {link("late-arrivals")}, {link("lockers")}</p>'
            f'<p id="foot">© 2026 Sea Hostel. All rights are reserved. {link("terms")} | {link("privacy")} | {link("cookies")}</p>'
            f'<p id="doctors">We asked <a href="/1">Dr. Smith</a>, <a href="/2">Mr. Jones</a> and <a href="/3">Mrs. Hall</a>.</p>'
            f'<ul><li id="item">Ask at {link("reception")} first.</li></ul>'
        )
        counts = {
            k: (v.get("sentence-links"), v.get("paragraph-links"))
            for k, v in got.items()
        }
        self.assertEqual(counts["two"], ("2", "3"))
        self.assertEqual(counts["notes"], ("0", "0"))
        self.assertEqual(counts["list"], (None, None))
        self.assertEqual(counts["run"], ("3", "3"))
        self.assertEqual(counts["nav"], (None, None))
        self.assertEqual(counts["item"], ("1", "1"))
        self.assertEqual(counts["legal"], ("3", "3"))
        self.assertEqual(counts["more"], (None, None))
        self.assertEqual(counts["foot"], ("0", "0"))
        self.assertEqual(counts["doctors"], ("3", "3"))

    def test_a_target_opens_a_tab_unless_it_names_the_page_or_a_frame_on_it_960(self):
        got = stamped(
            '<iframe name="map"></iframe><a id="blank" href="/a" target="_blank">Rules</a><a id="self" href="/b" target="_self">B</a>'
            '<a id="frame" href="/c" target="map">C</a><a id="named" href="/d" target="shop" lang="es-MX">D</a>'
        )
        self.assertEqual(got["blank"]["new-tab"], "Rules")
        self.assertEqual(got["blank"]["new-tab-lang"], "en")
        self.assertEqual(got["named"]["new-tab-lang"], "es")
        for el in ("self", "frame"):
            self.assertNotIn("new-tab", got[el])
        based = stamped('<base target="_blank"><a id="a" href="/a">Rules</a>')
        self.assertEqual(based["a"]["new-tab"], "Rules")

    def test_a_new_tab_warning_counts_in_the_links_own_language_960(self):
        for body, answer in (
            (
                '<a href="/a" target="_blank">Rules <img alt="opens in a new window" src="x.png"></a>',
                "pass",
            ),
            (
                '<p lang="es"><a href="/a" target="_blank">Normas (se abre en una nueva pestaña)</a></p>',
                "pass",
            ),
            (
                '<p lang="es"><a href="/a" target="_blank">Normas (ventana nueva)</a></p>',
                "pass",
            ),
            ('<p lang="es"><a href="/a" target="_blank">Normas</a></p>', "fail"),
            (
                '<p lang="ja"><a href="/a" target="_blank">\u898f\u5247</a></p>',
                "no match",
            ),
            ('<a href="/a" target="_blank">New tabs we like</a>', "fail"),
        ):
            with self.subTest(body):
                self.assertEqual(self.answers(body, "vault.new-tab-mark"), answer)

    def test_the_external_mark_is_found_by_name_or_as_the_drawing_only_outbound_links_have_960(
        self,
    ):
        svg = '<svg {0} width="12" height="12" viewBox="0 0 12 12"><path d="{1}"/></svg>'.format
        out, home = "M1 11L11 1M4 1h7v7", "M1 6h10"
        one = '<p>By <a id="{0}" href="https://{0}.example/">{0} {1}</a> daily.</p>'.format
        got = stamped(
            one("rail", svg('class="icon-external"', out))
            + one("bus", svg("", out))
            + one("ferry", "")
            + '<a id="button" href="https://x.example/" style="background: #111; color: #fff">Book there</a>'
            + '<a id="card" href="https://y.example/"><h3>Card</h3></a>'
        )
        self.assertEqual(
            [got[k].get("external-mark") for k in ("rail", "bus", "ferry")],
            ["drawing 1", "drawing 1", "none"],
        )
        for el in ("button", "card"):
            self.assertNotIn("external-mark", got[el])
        unnamed = stamped(one("rail", svg("", out)) + one("ferry", ""))
        self.assertEqual(unnamed["ferry"]["external-mark"], "none")
        shared = stamped(
            one("rail", svg("", home))
            + one("ferry", "")
            + f'<a href="/a">Rooms {svg("", home)}</a>'
        )
        self.assertNotIn("external-mark", shared["ferry"])
        brands = stamped(one("insta", svg("", out)) + one("tube", svg("", home)))
        self.assertNotIn("external-mark", brands["insta"])
        leading = stamped(
            f'<p>By <a id="rail" href="https://rail.example/">{svg("", out)} rail</a> daily.</p>'
        )
        self.assertNotIn("external-mark", leading["rail"])

    def test_an_external_mark_is_found_in_an_icon_font_or_a_links_background_960(self):
        art = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='9' height='9'/%3E"
        got = stamped(
            '<style>.fa::before { content: "\\f08e" } '
            f'.ext {{ padding-right: 14px; background: url("{art}") right no-repeat }}</style>'
            '<p>By <a id="font" href="https://a.example/">A <i class="fa fa-arrow-up-right-from-square" aria-hidden="true"></i></a>,'
            ' <a id="bare" href="https://c.example/">C</a>.</p>'
        )
        self.assertEqual(got["font"]["external-mark"], "drawing 1")
        self.assertEqual(got["bare"]["external-mark"], "none")
        got = stamped(
            f'<style>.ext {{ padding-right: 14px; background: url("{art}") right no-repeat }}</style>'
            '<p>By <a id="drawn" class="ext" href="https://a.example/">A</a>, <a id="bare" href="https://c.example/">C</a>.</p>'
        )
        self.assertEqual(got["drawn"]["external-mark"], "drawing 1")
        self.assertEqual(got["bare"]["external-mark"], "none")

    def test_a_mark_drawn_by_css_counts_and_a_subdomain_is_the_same_site_960(self):
        page = browser().new_page()
        self.addCleanup(page.close)
        page.route(
            "**/*",
            lambda route: route.fulfill(
                content_type="text/html",
                body='<!doctype html><html lang="en"><style>.out::after { content: "\\2197"; }</style>'
                '<p>By <a id="rail" class="out" href="https://rail.example/">Rail</a>, <a id="blog" href="https://blog.hostel.example/">our blog</a>'
                ' and <a id="ferry" href="https://ferry.example/">Ferry</a>.</p>',
            ),
        )
        page.goto("https://www.hostel.example/")
        dom.stamp(page, {})
        self.assertEqual(
            page.evaluate(
                "() => ['rail', 'blog', 'ferry'].map((id) => document.getElementById(id).getAttribute('data-vault-external-mark'))"
            ),
            ["drawing 1", None, "none"],
        )

    def test_a_file_link_gives_its_format_and_size_in_or_after_it_960(self):
        for body, answer in (
            ('<p><a href="/m.pdf">Map (PDF, 19.5KB)</a></p>', "pass"),
            ('<p><a href="/m.pdf">Map</a> (PDF, 2 pages)</p>', "pass"),
            ('<div><p><a href="/m.pdf">Map</a></p><p>PDF, 2 MB</p></div>', "pass"),
            ('<p><a href="/t.mp3">Tour</a> audio, 4:30</p>', "pass"),
            ('<p><a href="/m.xlsx?v=2">Prices (Excel, 40 KB)</a></p>', "pass"),
            ('<p><a href="/m.pdf">Map (PDF, 2 megabytes)</a></p>', "pass"),
            ('<p><a href="/m.pdf">Map (PDF)</a></p>', "fail"),
            ('<p><a href="/m.pdf">Map (2 MB)</a></p>', "fail"),
            ('<p><a href="/export" download>Your data</a></p>', "fail"),
            (
                '<p><a href="/export" download="stay.csv">Your data (CSV, 3 KB)</a></p>',
                "pass",
            ),
            (
                '<p><a href="/m.pdf">Map</a> and <a href="/p.pdf">Prices (PDF, 1 MB)</a></p>',
                "fail",
            ),
            (
                '<p><a href="/photo.jpg">Photo</a> <a href="/about.html">About</a></p>',
                "no match",
            ),
        ):
            with self.subTest(body):
                self.assertEqual(self.answers(body, "vault.file-link"), answer)

    def test_a_phone_number_is_a_tel_link_with_its_country_code_960(self):
        for body, answer in (
            ('<a href="tel:+442079476330">020 7947 6330</a>', "pass"),
            ('<a href="tel:+44-20-7947-6330">+44 (0)20 7947 6330</a>', "pass"),
            ('<a href="tel:02079476330">020 7947 6330</a>', "fail"),
            (
                '<p>Or <a href="#%">call</a> <a href="tel:%">020 7947 6330</a></p>',
                "fail",
            ),
            ("<p>+44 20 7947 6330</p>", "fail"),
            ('<a href="tel:+44(0)2079476330">+44 (0)20 7947 6330</a>', "fail"),
            ("<p>(415) 555-0132</p>", "fail"),
            ("<p>Tel. 030/12345678</p>", "fail"),
            ("<p>+49 30 / 1234567</p>", "fail"),
            ("<p>01 234 5678</p>", "fail"),
            ("<p>Questions about your order? 0161 496 0000</p>", "fail"),
            ("<p>From 05.01.2026 19:30, am 05.01.2026 19 Uhr</p>", "no match"),
            ("<p>Llámanos: 912 345 678</p>", "fail"),
            ("<table><tr><th>Phone</th><td>912 345 678</td></tr></table>", "fail"),
            ('<a href="tel:+442079476330">Call us</a>', "no match"),
            ("<p>Fax: 020 7947 6330</p>", "no match"),
            ("<p>Tel or fax: see below<br>Fax 020 7947 6330</p>", "no match"),
            ("<table><tr><th>Fax</th><td>020 7947 6330</td></tr></table>", "no match"),
            ("<p>Write it in full, for example 020 7947 6330.</p>", "no match"),
            ('<a href="https://wa.me/447700900123">+44 7700 900123</a>', "no match"),
            ("<p>In an emergency call 999 or 112.</p>", "no match"),
            ("<p>Order 0123456789, ISBN 0-306-40615-2</p>", "no match"),
            (
                "<p>Open 01.02.2026 – 03.04.2026, £1 000 000 raised, 978 0 306 40615 7</p>",
                "no match",
            ),
        ):
            with self.subTest(body):
                self.assertEqual(self.answers(body, "vault.phone-link"), answer)


class TheStamps(unittest.TestCase):
    def test_listeners_by_add_event_listener_and_by_handler_property(self):
        got = stamped(
            '<div id="a"></div><div id="b"></div><script>'
            "a.addEventListener('drop', () => {}); b.ondragover = () => {}; window.addEventListener('deviceorientation', () => {});"
            "</script>"
        )
        self.assertEqual(got["a"]["listens"], "drop")
        self.assertEqual(got["b"]["listens"], "dragover")
        self.assertIn("deviceorientation", got["root"]["listens"].split())

    def test_a_cancelled_paste_a_set_value_and_a_link_address_are_stamped(self):
        got = stamped(
            '<input id="p" type="password" onpaste="event.preventDefault()"><input id="q" type="password">'
            '<input id="v"><script>v.value = "set by script"</script><a id="l" href="/x">x</a>'
        )
        self.assertEqual(got["p"].get("paste"), "blocked")
        self.assertNotIn("paste", got["q"])
        self.assertEqual(got["v"]["value"], "set by script")
        self.assertTrue(got["l"]["href"].endswith("/x"))

    def test_each_form_field_says_next_or_last_and_the_root_counts_its_questions(self):
        got = stamped(
            '<form><input id="a"><select id="s"><option>1</option></select><input id="b" type="email">'
            '<fieldset><legend>When</legend><input name="d"><input id="m" name="m"></fieldset>'
            '<input type="radio" name="r"><input type="radio" name="r"><input type="hidden" name="h"><button>Go</button></form>'
            '<form role="search"><input type="search"><input></form>'
            '<form><input type="search"></form>'
        )
        self.assertEqual(
            (got["a"]["field"], got["b"]["field"], got["m"]["field"]),
            ("next", "next", "last"),
        )
        self.assertEqual(got["root"]["questions"], "5")

    def test_an_icon_gets_its_name_whether_it_is_mirrored_and_its_stroke_scale(self):
        got = stamped(
            '<button id="b"><svg id="i" class="icon arrow-right" viewBox="0 0 24 24" width="48" height="48">'
            '<line x1="2" y1="12" x2="22" y2="12" stroke="black" stroke-width="2"/></svg>Next</button>'
            '<span style="scale: -1 1; display: inline-block"><svg id="m" viewBox="0 0 24 24" width="48" height="48">'
            '<line x1="2" y1="12" x2="22" y2="12" stroke="black" stroke-width="2" vector-effect="non-scaling-stroke"/></svg></span>'
            '<svg id="t" viewBox="0 0 24 24" width="24" height="24" style="transform: scaleX(-1)"><title>Clock</title><circle cx="12" cy="12" r="8" fill="black"/></svg>'
        )
        self.assertEqual(got["i"]["icon-name"], "icon arrow right")
        self.assertEqual(got["i"]["stroke-scale"], "2")
        self.assertEqual(got["m"]["stroke-scale"], "1")
        self.assertEqual(
            (got["i"]["mirrored"], got["m"]["mirrored"], got["t"]["mirrored"]),
            ("0", "1", "1"),
        )
        self.assertEqual(got["t"]["icon-name"], "clock")
        self.assertNotIn("stroke-scale", got["t"])
        self.assertEqual(
            (got["b"]["side"], got["b"]["side-icon"]), ("before", "icon arrow right")
        )

    def test_the_icon_side_follows_the_reading_direction(self):
        got = stamped(
            '<button id="l"><svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="12" r="8"/></svg>Save</button>'
            '<button id="r" dir="rtl"><svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="12" r="8"/></svg>Save</button>'
        )
        self.assertEqual((got["l"]["side"], got["r"]["side"]), ("before", "before"))

    def test_ink_lead_compares_the_current_icon_with_its_set(self):
        icon = '<svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="12" r="8" {}/></svg>'
        ring = icon.format('fill="none" stroke="black" stroke-width="2"')
        got = stamped(
            f'<nav><a id="c" aria-current="page" href="/">{icon.format('fill="black"').replace("<svg", '<svg id="f"')}Home</a>'
            f'<a href="/a"><svg id="r"{ring[4:]}A</a></nav>'
        )
        self.assertGreater(float(got["f"]["ink-lead"]), 1.5)
        self.assertEqual(
            float(got["f"]["ink-lead"]),
            round(float(got["f"]["ink"]) / float(got["r"]["ink"]), 4),
        )
        self.assertNotIn("ink-lead", got["c"])

    def test_declared_parts_count_buttons_and_find_the_top_control(self):
        got = stamped(
            '<div id="s"><button style="width:30px;height:5px"></button><h2>Filters</h2><button>Apply</button></div>'
            '<div id="u"><h2>Filters</h2><button>Close</button></div><button hidden>Hidden</button>',
            {"sheet": "#s, #u"},
        )
        self.assertEqual((got["s"]["buttons"], got["s"]["top-control"]), ("2", "1"))
        self.assertEqual((got["u"]["buttons"], got["u"]["top-control"]), ("1", "0"))
        self.assertEqual(got["root"]["button-names"], " / Apply / Close")

    def test_icon_files_load_and_give_their_size(self):
        png = str(FIXTURES / "dom-icons" / "touch-180.png")
        with tempfile.TemporaryDirectory() as d:
            os.symlink(png, os.path.join(d, "t.png"))
            url = local(
                d,
                "",
                '<link id="t" rel="apple-touch-icon" href="t.png"><link id="g" rel="icon" href="gone.png">',
            )
            with dom.conditions.open_page(browser(), url) as page:
                dom.stamp(page, {})
                got = page.evaluate(
                    "[t.dataset.vaultLoaded, t.dataset.vaultSize, g.dataset.vaultLoaded]"
                )
        self.assertEqual(got, ["1", "180x180", "0"])

    def test_names_said_by_a_part_and_its_home_link(self):
        got = stamped(
            '<a id="h" href="/"><img id="l" class="logo" alt="Sea Hostel home" src="x.png" width="9" height="9"></a>'
            '<a href="/inbox"><svg aria-hidden="true" width="9" height="9"><title>Bell</title></svg>'
            '<span id="b" class="badge">4</span><span class="vh"> unread</span></a>'
            '<span id="n" class="badge" aria-label="Nine new">9</span>'
            '<a href="/" aria-labelledby="t"><span id="o" class="logo">Logo</span></a><p id="t">Home page</p>',
            {"logo": ".logo", "badge": ".badge"},
            head="<title>Sea Hostel: rooms</title>",
        )
        self.assertEqual(
            (got["l"]["link-name"], got["l"]["link-site"]), ("Sea Hostel home", "1")
        )
        self.assertTrue(got["l"]["link-href"].endswith("/"))
        self.assertEqual((got["b"]["said"], got["n"]["said"]), ("4 unread", "Nine new"))
        self.assertEqual(
            (got["o"]["link-name"], got["o"]["link-site"]), ("Home page", "0")
        )

    def test_a_declared_table_counts_its_loose_header_cells(self):
        got = stamped(
            '<table id="a" class="t"><thead><tr><th scope="col">A</th><td>B</td><th>C</th></tr></thead>'
            '<tbody><tr><th scope="row">r</th><td>1</td></tr><tr><th>s</th><td>2</td></tr></tbody></table>'
            '<table id="b" class="t"><tr><td>1</td></tr></table>',
            {"table": ".t"},
        )
        a, b = got["a"], got["b"]
        self.assertEqual(
            (a["head-cols"], a["head-loose"], a["row-loose"]), ("1", "2", "1")
        )
        self.assertEqual(
            (b["head-cols"], b["head-loose"], b["row-loose"]), ("0", "0", "0")
        )

    def test_a_progress_label_and_a_line_number_a_screen_reader_announces_are_stamped(
        self,
    ):
        got = stamped(
            '<style>.c span::before { content: counter(x); } .q span::before { content: counter(x) / ""; } .d::after { content: "x"; }</style>'
            '<label for="p">Upload progress</label><progress id="p"></progress><progress id="u">40%</progress>'
            '<pre class="c"><span id="c1">a</span></pre><pre class="q"><span id="c2">a</span></pre>'
            '<pre class="c" aria-hidden="true"><span id="c3">a</span></pre><pre><code id="d" class="d">a</code></pre>'
        )
        self.assertEqual(
            (got["p"]["label"], "label" in got["u"]), ("Upload progress", False)
        )
        self.assertEqual(got["c1"]["counter"], "counter(x)")
        self.assertRegex(got["c2"]["counter"], r'/\s*""$')
        self.assertNotIn("counter", got["c3"])
        self.assertNotIn("counter", got["d"])

    def test_a_block_drawn_as_a_heading_and_text_whose_spaces_are_kept_are_stamped(
        self,
    ):
        got = stamped(
            '<div id="h" style="font-size: 24px; font-weight: 700">Rooms</div><p style="font-style: italic">Bright.</p>'
            '<div id="x"><p>holds a block</p></div><p>after</p>'
            '<div id="r" role="note">Note</div><p>after</p>'
            '<pre id="s">a  b\tc\nd</pre><div id="w" style="white-space: pre-wrap"><span id="i">x  y</span></div>'
            '<div id="z">Over a rule</div><hr>'
            '<div id="e">Last</div>'
        )
        h = got["h"]
        self.assertEqual(
            (h["heads"], h["size-ratio"], h["next-weight"], h["next-style"]),
            ("1", "1.5", "400", "italic"),
        )
        for el in ("x", "r", "z", "e"):
            self.assertNotIn("heads", got[el], el)
        self.assertEqual(got["s"]["spaced-text"], "a\u2420\u2420b\u2409c\u2424d")
        self.assertEqual(got["w"]["spaced-text"], "x\u2420\u2420y")
        self.assertNotIn("spaced-text", got["i"])

    def test_ink_is_the_drawn_share_of_the_shot(self):
        from PIL import Image
        import io

        im = Image.new("RGB", (10, 10), "white")
        for x in range(10):
            im.putpixel((x, 0), (0, 0, 0))
        buf = io.BytesIO()
        im.save(buf, "PNG")
        self.assertEqual(dom.ink(buf.getvalue()), 0.1)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
