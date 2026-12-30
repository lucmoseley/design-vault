import contextlib
import io
import json
import os
import pathlib
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path
from progress_lines import counted, ticks  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-markup.py"
)
TABLE_FILE = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "check-markup.table"
)
AXE_FILE = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "vendor", "axe-core", "axe.min.js"
)
SCRIPTS = os.path.dirname(SCRIPT)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

markup = siblings.load(SCRIPTS, "check-markup.py")

FIXTURES = pathlib.Path(HERE, "fixtures", "markup").resolve()
FAULT = FIXTURES / "tier01-fault.html"
CLEAN = FIXTURES / "tier01-clean.html"
RECORDS = [
    line.split(" | ")[0]
    for line in pathlib.Path(TABLE_FILE).read_text().splitlines()
    if line.strip() and not line.startswith(("#", "off "))
]
NAMING = {
    "vault.control-name": "button-name input-button-name input-image-alt link-name area-alt summary-name aria-command-name aria-toggle-field-name aria-tab-name aria-meter-name aria-tooltip-name",
    "vault.field-name": "label select-name aria-input-field-name",
    "vault.image-alt": "image-alt role-img-alt svg-img-alt object-alt",
    "vault.frame-title": "frame-title",
    "vault.aria-valid": "aria-allowed-attr aria-conditional-attr aria-deprecated-role aria-hidden-focus aria-prohibited-attr aria-required-attr aria-required-children aria-required-parent aria-roles aria-valid-attr aria-valid-attr-value",
    "vault.nested-control": "nested-interactive vault-control-in-link",
}
REVIEWED = {"aria-braille-equivalent", "duplicate-id-aria"}
PHONE, DESKTOP = 390, 1920
RUNS = {}
CLI_TIMEOUT_S = 300  # guess, #501


def run(page, *argv, table=None):
    key = (str(page), argv, table)
    if key in RUNS:
        return RUNS[key]
    with tempfile.TemporaryDirectory() as out:
        extra = []
        if table is not None:
            path = pathlib.Path(out, "given.table")
            path.write_text(table)
            extra = ["--table", str(path)]
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                code = markup.main([str(page), "--out", out, *argv, *extra])
            except SystemExit as exc:
                code = exc.code
        written = pathlib.Path(out, "markup.json")
        data = json.loads(written.read_text()) if written.exists() else None
    child.raise_if_crashed(stderr.getvalue())
    RUNS[key] = (code, stdout.getvalue(), stderr.getvalue(), data)
    return RUNS[key]


def found(page, *argv, table=None):
    _, _, _, data = run(page, *argv, table=table)
    return {f["id"]: f for f in data["findings"]}


def faults(page):
    return set(re.findall(r"<!-- fault: (\S+?):", page.read_text()))


def page_file(folder, body):
    path = pathlib.Path(folder, "page.html")
    path.write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>t</title></head>'
        f"<body>{body}</body></html>"
    )
    return path


class TheFixtures(unittest.TestCase):
    def test_the_fault_page_plants_one_fault_for_each_record_the_table_checks(self):
        self.assertEqual(faults(FAULT), set(RECORDS))
        self.assertEqual(faults(CLEAN), set())

    def test_every_record_fails_on_the_fault_page_on_its_marked_element_307(self):
        code, stdout, _, data = run(FAULT)
        self.assertEqual(code, 1)
        self.assertEqual(data["answers"], dict.fromkeys(RECORDS, "fail"))
        for f in data["findings"]:
            with self.subTest(f["id"]):
                self.assertIn(f"{f['id']}: fail", stdout)
                self.assertTrue(f["misses"])
                for miss in f["misses"]:
                    self.assertIn(f'data-fault="{f["id"]}"', miss["html"])

    def test_every_naming_and_aria_rule_is_in_force_801(self):
        got = found(FAULT)
        for record, rules in NAMING.items():
            with self.subTest(record):
                self.assertEqual(
                    {m["rule"] for m in got[record]["misses"]}, set(rules.split())
                )

    def test_the_rules_axe_only_reviews_reach_aria_valid_801(self):
        review = found(FAULT)["vault.aria-valid"]["review"]
        self.assertLessEqual(REVIEWED, {r["rule"] for r in review})

    def test_each_control_inside_each_kind_of_link_fails_801(self):
        held = [
            '<audio controls id="a"></audio>',
            '<button id="b">b</button>',
            '<details id="c"><summary>c</summary></details>',
            '<embed id="d" src="l.svg" width="9" height="9">',
            '<iframe id="e" title="e"></iframe>',
            '<img id="f" src="l.svg" usemap="#m" alt="f" width="9" height="9">',
            '<input id="g" aria-label="g">',
            '<label id="h">h</label>',
            '<select id="i" aria-label="i"></select>',
            '<textarea id="j" aria-label="j"></textarea>',
            '<video controls id="k"></video>',
            '<span id="l" tabindex="0">l</span>',
        ]
        for link in ('a href="x.html"', 'div role="link" tabindex="0"'):
            with self.subTest(link), tempfile.TemporaryDirectory() as d:
                tag = link.split()[0]
                body = "".join(f"<{link}>{h}</{tag}>" for h in held)
                got = found(page_file(d, f"<main>{body}</main>"))
                self.assertEqual(
                    {
                        m["target"]
                        for m in got["vault.nested-control"]["misses"]
                        if m["rule"] == "vault-control-in-link"
                    },
                    {f"#{i}" for i in "abcdefghijkl"},
                )

    def test_a_hidden_body_fails_aria_valid_801(self):
        with tempfile.TemporaryDirectory() as d:
            page = pathlib.Path(d, "page.html")
            page.write_text(
                '<!doctype html><html lang="en"><head><title>t</title></head>'
                '<body aria-hidden="true"><main><p>x</p></main></body></html>'
            )
            got = found(page)["vault.aria-valid"]
        self.assertEqual({m["rule"] for m in got["misses"]}, {"aria-hidden-body"})

    def test_each_page_is_read_at_phone_and_desktop_width(self):
        got = found(FAULT)
        self.assertEqual(
            {m["width"] for m in got["vault.lang-parts"]["misses"]}, {PHONE, DESKTOP}
        )
        self.assertEqual(
            [m["width"] for m in got["vault.label-in-name"]["misses"]], [PHONE]
        )

    def test_each_width_prints_one_stderr_line_834(self):
        _, stdout, stderr, _ = run(FAULT)
        self.assertEqual(
            ticks(stderr, "markup"), [f"markup: width {n}" for n in counted(2)]
        )
        self.assertEqual(ticks(stdout, "markup"), [])

    def test_the_clean_page_passes_every_record(self):
        code, _, _, data = run(CLEAN)
        self.assertEqual(code, 0)
        self.assertEqual(data["answers"], dict.fromkeys(RECORDS, "pass"))
        for f in data["findings"]:
            self.assertEqual(f["misses"], [])

    def test_the_loaded_axe_is_the_vendored_version(self):
        _, _, _, data = run(CLEAN)
        with open(AXE_FILE, encoding="utf8") as fh:
            self.assertTrue(fh.readline().startswith(f"/*! axe v{data['axe']}"))


class NeedsReview(unittest.TestCase):
    def test_what_axe_cannot_decide_is_reported_and_never_tallied(self):
        with tempfile.TemporaryDirectory() as d:
            page = page_file(d, '<main><video src="v.mp4" controls></video></main>')
            code, stdout, _, data = run(page, table="vault.media | video-caption\n")
        got = data["findings"][0]
        self.assertEqual(code, 0)
        self.assertEqual((got["answer"], got["misses"]), ("no match", []))
        self.assertEqual({r["rule"] for r in got["review"]}, {"video-caption"})
        self.assertIn("  review [video-caption] ", stdout)


class TheTableGivesTheRules(unittest.TestCase):
    def test_a_record_answers_by_the_rule_ids_its_line_names(self):
        got = found(FAULT, table="vault.lang-parts | html-has-lang\n")
        self.assertEqual(got["vault.lang-parts"]["answer"], "pass")

    def test_an_experimental_rule_runs_where_a_line_names_it(self):
        with open(AXE_FILE, encoding="utf8") as fh:
            axe = fh.read()
        for rule in ("label-content-name-mismatch", "p-as-heading"):
            with self.subTest(rule):
                meta = re.search(r'id:"' + rule + r'",[^{}]*?tags:\[([^\]]*)\]', axe)
                self.assertIn('"experimental"', meta[1])
        got = found(FAULT)
        self.assertEqual(got["vault.label-in-name"]["answer"], "fail")
        self.assertEqual(got["vault.heading-markup"]["answer"], "fail")

    def test_the_off_rules_are_the_vault_s_own(self):
        off = [
            line
            for line in pathlib.Path(TABLE_FILE).read_text().splitlines()
            if line.startswith("off ")
        ]
        self.assertEqual(off, ["off | color-contrast, link-in-text-block, target-size"])

    def test_a_malformed_table_exits_2(self):
        for text, why in (
            ("vault.a\n", "want ID"),
            ("vault.a | Region\n", "not an axe rule id"),
            ("vault.a | region | logo\n", "want ID"),
            ("off | region\n", "no record lines"),
            (
                "off | color-contrast\nvault.a | color-contrast, region\n",
                "color-contrast is off",
            ),
        ):
            with self.subTest(text):
                code, _, err, data = run(CLEAN, table=text)
                self.assertEqual((code, data), (2, None))
                self.assertIn(why, err)

    def test_an_axe_rule_axe_does_not_know_exits_2(self):
        code, _, err, _ = run(CLEAN, table="vault.a | no-such-rule\n")
        self.assertEqual(code, 2)
        self.assertIn("axe knows no rule no-such-rule", err)


class TheCommand(unittest.TestCase):
    def test_the_command_line_runs_and_exits_1_on_a_miss(self):
        with tempfile.TemporaryDirectory() as out:
            done = child.run(
                [sys.executable, SCRIPT, str(FAULT), "--out", out],
                timeout=CLI_TIMEOUT_S,
            )
            data = child.output_json(done, pathlib.Path(out, "markup.json"))
        self.assertEqual(done.returncode, 1)
        self.assertEqual(data["answers"], dict.fromkeys(RECORDS, "fail"))
        self.assertEqual(
            list(data), ["url", "run_at", "axe", "answers", "findings"]
        )

    def test_a_missing_page_exits_2(self):
        code, _, err, _ = run(FIXTURES / "nowhere.html")
        self.assertEqual(code, 2)
        self.assertIn("no such file", err)


if __name__ == "__main__":
    child.main()
