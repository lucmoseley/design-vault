import contextlib
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

from playwright.sync_api import Error as PlaywrightError

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402 - imported after the sys.path.insert above puts test/ on the path
import localhost  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
SCRIPT = os.path.join(SCRIPTS, "check-layout.py")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

layout = siblings.load(SCRIPTS, "check-layout.py")
records = siblings.load(SCRIPTS, "layout-records.py")

ALWAYS = ("phone-width", "line-length", "content-width")
TEXT = "Weight, sets and reps, written down after each set so none is lost. "
PARTS = {"badge": ".badge", "tag": ".tag", "card": ".card", "dialog": ".dialog"}
SWEEP_S = 300  # guess, #957


def _answer(said):
    if isinstance(said, Exception):
        raise said
    return said


def page_of(body, css="", *, lang="en", head=""):
    return (
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"{head}<style>*{{box-sizing:border-box}}"
        "body,ul,ol,h1,h2,h3,p,form,table{margin:0;padding:0}ul{list-style:none}"
        f"body{{font:16px/24px sans-serif}}{css}</style></head><body>{body}</body></html>\n"
    )


def line_of(mode):
    for line in pathlib.Path(layout.TABLE).read_text().splitlines():
        if f"| {mode} |" in line:
            return line
    raise KeyError(mode)


class Spacing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stack = contextlib.ExitStack()
        cls.addClassCleanup(stack.close)
        cls.browser = stack.enter_context(layout.runner.chromium())
        cls.folder = pathlib.Path(stack.enter_context(tempfile.TemporaryDirectory()))
        (cls.folder / "parts.json").write_text(json.dumps({"declared": PARTS}))

    def judged(self, mode, body, css="", *, widths=(1280,), head="", more=(), url=None):
        (self.folder / "page.html").write_text(page_of(body, css, head=head))
        table = self.folder / "one.table"
        table.write_text("\n".join(map(line_of, dict.fromkeys((*ALWAYS, mode)))) + "\n")
        _, at = layout.parse(
            [
                *(url or str(self.folder / "page.html"), "--out", str(self.folder)),
                *("--records", "--table", str(table)),
                *("--parts", str(self.folder / "parts.json"), *more),
            ]
        )
        rec = layout.Records(at)
        viewer = layout.Viewer(self.browser, at, rec)
        for width in widths:
            rec.take(layout.at_width(viewer, at, width, rec)[4])
        layout.records_after(self.browser, at, rec, viewer.page_as, tick=lambda **_: 0)
        for opened in viewer.pages.values():
            opened.context.close()
        faults = [
            (w, f["subject"], f["detail"])
            for w, found in [*rec.found.items(), *rec.in_views]
            for f in found
            if f["kind"] == mode
        ]
        line = at.checks[mode]
        got = records.answers({mode: line}, {mode: faults}, rec.seen, rec.unmet)
        return got[line.id], faults or rec.unmet.get(mode)

    def assert_answer(self, answer, mode, body, css="", **how):
        got, faults = self.judged(mode, body, css, **how)
        self.assertEqual(got, answer, faults)
        return faults

    def assert_fault(self, says, mode, body, css="", **how):
        faults = self.assert_answer("fail", mode, body, css, **how)
        self.assertRegex(" / ".join(f"{s} {d}" for _, s, d in faults), says)
        return faults


class WiderWindow(Spacing):
    def test_text_the_narrower_window_clips_counts_once_the_wider_shows_it_833(self):
        items = f"<li><p>{TEXT * 6}</p></li>" * 40
        far = "<li class=far><p>Best set</p></li>"
        body = f"<main><ul>{far}{items}</ul></main>"
        for cut, answer in ((1150, "pass"), (1350, "fail")):
            with self.subTest(cut):
                css = (
                    "ul{position:relative}li{max-width:500px}"
                    ".far{position:absolute;top:0;width:100%;max-width:none;"
                    f"text-align:right;clip-path:inset(0 0 0 {cut}px)}}"
                )
                self.assert_answer(answer, "content-width", body, css, widths=(1100,))


BLOCKS = (
    "<header><a href='/'>Log</a></header><main>"
    "<section id=a><h2>Gym</h2><p>Log each set.</p></section>"
    "<section id=b><h2>Food</h2><p>Log each meal.</p></section></main>"
    "<footer><p>Made in Lisbon</p></footer>"
)


class LargeSpaces(Spacing):
    PHONE = "@media(max-width:599px){{{}}}"

    def assert_spaces(self, answer, desk, phone, body=BLOCKS, **how):
        css = desk + self.PHONE.format(phone)
        return self.assert_answer(answer, "large-spaces", body, css, **how)

    def test_a_large_space_between_half_and_four_fifths_on_a_phone_passes(self):
        for phone in (40, 56, 64):
            with self.subTest(phone):
                self.assert_spaces(
                    "pass", "#a{padding:80px 0 0}", f"#a{{padding:{phone}px 0 0}}"
                )

    def test_one_kept_whole_or_cut_past_half_fails(self):
        for phone, share in ((80, 100), (72, 90), (32, 40), (0, 0)):
            with self.subTest(phone):
                faults = self.assert_spaces(
                    "fail", "#a{padding:80px 0 0}", f"#a{{padding:{phone}px 0 0}}"
                )
                self.assertEqual([w for w, *_ in faults], [390])
                self.assertRegex(
                    " ".join(faults[0][1:]),
                    f"^header and main sit {phone} px apart, {share}% of the 80 px",
                )

    def test_a_space_under_40_px_stays_as_it_is(self):
        self.assert_spaces("no match", "#a{padding:39px 0 0}", "")

    def test_the_space_drawn_counts_however_it_is_made(self):
        desk = "#a{padding-bottom:30px}#b{padding-top:30px}"
        for phone in (
            "#b{padding-top:6px}",
            "section#a{padding:0;margin-bottom:36px}section#b{padding:0}",
        ):
            with self.subTest(phone):
                self.assert_spaces("pass", desk, phone)
        self.assert_spaces("fail", desk, "")

    def test_a_stacks_gap_is_a_space(self):
        self.assert_spaces(
            "fail",
            "main{display:flex;flex-direction:column;gap:48px}",
            "",
            "<main><p>1</p><p>2</p></main>",
        )

    def test_a_space_no_rule_sets_is_left_out(self):
        body = "<main><div class=f><p>Log</p><p class=end>Later</p></div></main>"
        column = ".f{display:flex;flex-direction:column;height:300px}"
        for css in (
            column + ".end{margin-top:auto}",
            column + ".f{justify-content:space-between}",
        ):
            with self.subTest(css):
                self.assert_spaces("no match", css, "", body)
        self.assert_spaces("fail", column + ".end{margin-top:90px}", "", body)
        body = "<main><div class=f><p>Log</p></div><p>Later</p></main>"
        self.assert_spaces("no match", ".f{min-height:300px}", "", body)

    def test_a_grids_gutter_is_no_space_between_blocks(self):
        body = f"<main><div class=g>{'<p>Gym</p>' * 6}</div></main>"
        css = ".g{display:grid;grid-template-columns:1fr 1fr;gap:48px}"
        self.assert_spaces("no match", css, css, body)

    def test_a_rule_between_rows_ends_the_space(self):
        body = "<main><div class=r>Gym</div><div class=r>Food</div></main>"
        css = ".r{{padding:{}px 0;border-bottom:1px solid}}"
        self.assert_spaces("no match", css.format(20), "", body)
        self.assert_spaces("fail", ".r{padding:20px 0}", "", body)

    def test_content_in_line_between_two_blocks_ends_the_space_at_its_edges_980(self):
        css = (
            "a{display:inline-flex;height:47px;margin:12px 0 8px;border:2px solid}"
            "ul{padding:0}"
        )
        for between in ('<a href="#">Call 112</a>', "Call 112.<br>Then wait."):
            with self.subTest(between):
                body = f"<main><div><h3>Now</h3>{between}<ul><li>Sit</li></ul></div></main>"
                self.assert_spaces("no match", css, "", body)
        body = "<main><div><h3>Now</h3><ul><li>Sit</li></ul></div></main>"
        faults = self.assert_spaces("fail", "ul{margin-top:60px}", "", body)
        self.assertRegex(faults[0][1], "h3 and .*ul$")
        body = '<main><div><h3>Now</h3><a href="#">Call 112</a><p>Sit</p></div></main>'
        faults = self.assert_spaces("fail", css + "a{margin-top:60px}", "", body)
        self.assertRegex(faults[0][1], "h3 and the content below it$")

    def test_content_in_line_at_a_filled_boxs_edge_is_no_space_980(self):
        css = ".b{background:#dde}a{display:inline-flex;height:47px;border:2px solid}"
        for body in (
            '<main><div class=b><a href="#">Call</a><p>Sit</p></div></main>',
            '<main><div class=b><p>Sit</p><a href="#">Call</a></div></main>',
        ):
            with self.subTest(body):
                self.assert_spaces("no match", css, "", body)

    def test_content_in_line_leaves_the_empty_space_beside_it_measured_980(self):
        body = '<main><div><h3>Now</h3><a href="#">Call 112</a><p>Sit</p></div></main>'
        link = "a{display:inline-flex;height:47px;border:2px solid}"
        for css, said in (
            (link + "p{margin-top:60px}", "p and the content above it$"),
            (
                link
                + "div{text-align:center}h3,p{text-align:left}h3{margin-bottom:60px}",
                "h3 and the content below it$",
            ),
        ):
            with self.subTest(said):
                faults = self.assert_spaces("fail", css, "", body)
                self.assertRegex(faults[0][1], said)
        body = '<main><div class=b><a href="#">Call</a><p>Sit</p></div></main>'
        faults = self.assert_spaces(
            "fail", ".b{background:#dde;padding-top:60px}" + link, "", body
        )
        self.assertRegex(faults[0][2], "^keeps 6[0-9] px above its content")

    def test_a_control_or_a_wrapped_button_between_blocks_is_no_space_980(self):
        css = (
            "a{display:inline-flex;align-items:center;height:47px;border:2px solid}"
            "a,progress,input{margin:14px 0}progress{height:20px}input{height:24px}"
        )
        for between, more in (
            ("<progress></progress>", ""),
            ("<input type=range>", ""),
            ('<x-island style="display:contents"><a href="#">Call</a></x-island>', ""),
            (
                '<a href="#">Call</a>',
                "a{height:auto;min-height:48px;margin:30px 0;border:0}",
            ),
        ):
            with self.subTest(between):
                body = f"<main><div><h3>Now</h3>{between}<p>Sit</p></div></main>"
                self.assert_spaces("no match", css + more, "", body)
        css = ".b{background:#dde}a{display:inline-flex;align-items:center;min-height:120px}"
        body = '<main><div class=b><a href="#">Call</a><p>Sit</p></div></main>'
        self.assert_spaces("no match", css, "", body)

    def test_a_filled_box_keeps_its_own_spaces(self):
        body = f"<main><div class=b><p>{TEXT * 9}</p></div></main>"
        css = ".b{background:#dde;padding:48px 0 32px}"
        faults = self.assert_spaces("fail", css, "", body)
        self.assertRegex(faults[0][2], "^keeps 48 px above its content, 100%")
        self.assertEqual(len(faults), 1)
        faults = self.assert_spaces(
            "fail", ".b{background:#dde;padding:32px 0 48px}", "", body
        )
        self.assertRegex(faults[0][2], "^keeps 4[89] px below its content, 100%")
        self.assert_spaces(
            "no match", ".b{background:#dde;min-height:900px;padding:48px 0}", "", body
        )

    def test_an_embedded_frame_is_content(self):
        body = "<main><div class=b><p>Log</p><iframe srcdoc=Gym></iframe></div></main>"
        css = ".b{background:#dde;padding:12px}iframe{display:block;height:300px;border:0}"
        self.assert_spaces("no match", css, "", body)

    def test_a_filled_box_centring_or_stretched_past_its_text_is_left_out(self):
        body = "<main><div class=b><p>Log</p></div><div class=c><p>Gym</p></div></main>"
        fill = ".b{background:#dde;height:300px;display:grid;align-content:center}"
        self.assert_spaces("no match", fill, "", body)
        row = "main{display:flex}.b{background:#dde}.c{height:300px}"
        self.assert_spaces("no match", row, "", body)

    def test_room_for_a_ratio_or_a_fixed_bar_is_no_space_between_blocks(self):
        body = "<header>Log</header><main><div class=v></div><p>Log</p></main><nav class=t>Gym</nav>"
        css = (
            "header{position:fixed;top:0;left:0;right:0;height:64px}main{padding:80px 0}"
            ".v{height:0;padding-bottom:56.25%;background:#dde}.t{position:fixed;bottom:0}"
        )
        self.assert_spaces("no match", css, "", body)
        self.assert_spaces("fail", css.replace("fixed;top", "relative;top"), "", body)

    def test_blocks_side_by_side_on_one_of_the_two_are_not_compared(self):
        body = "<main><p>Log</p><p id=t>Later</p></main>"
        css = "main{display:flex;gap:24px}#t{margin-top:64px}"
        self.assert_spaces("no match", css, "main{display:block}", body)

    def test_a_device_range_with_no_phone_is_not_judged(self):
        self.assert_spaces(
            "not judged",
            "#a{padding:80px 0 0}",
            "",
            more=("--devices", "1024-1920"),
        )


class BlockSpace(Spacing):
    def gap(self, gap, inside=12, **how):
        css = (
            f"section h2{{margin-bottom:{inside}px}}main{{padding:{gap}px 0}}"
            f"#a{{margin-bottom:{gap}px}}"
        )
        return ("block-space", BLOCKS, css), how

    def test_each_width_holds_its_own_floor(self):
        for width, floor in ((1280, 32), (800, 24), (390, 20)):
            with self.subTest(width):
                at, how = self.gap(floor, widths=(width,))
                self.assert_answer("pass", *at, **how)
                at, how = self.gap(floor - 4, widths=(width,))
                faults = self.assert_fault(f"under the {floor} px floor", *at, **how)
                self.assertEqual(len(faults), 3, faults)

    def test_a_dense_view_takes_24_px_at_any_width_from_600(self):
        at, how = self.gap(24, more=("--brief", "density=dense"))
        self.assert_answer("pass", *at, **how)
        self.assert_answer("fail", *at)

    def test_blocks_no_further_apart_than_the_groups_inside_fail(self):
        at, how = self.gap(48, inside=48)
        self.assert_fault("no more than the 48 px usual between groups", *at, **how)
        at, how = self.gap(48, inside=40)
        self.assert_answer("pass", *at, **how)

    def test_a_filled_bands_own_padding_is_its_space(self):
        self.assert_answer(
            "pass",
            "block-space",
            BLOCKS,
            "section,header,footer{padding:16px}section{background:#eef}",
        )

    def test_a_list_of_cards_and_an_article_of_paragraphs_are_no_page_blocks(self):
        for body in (
            "<main><article class=card><h2>1</h2></article><article class=card><h2>2</h2></article></main>",
            f"<main><h1>Log</h1><p>{TEXT}</p><p>{TEXT}</p></main>",
        ):
            with self.subTest(body):
                self.assert_answer(
                    "no match", "block-space", body, "main>*{margin-bottom:12px}"
                )

    def test_a_button_in_line_between_groups_ends_the_usual_gap_993(self):
        button = "<a class=go href=/>Log</a>"
        body = BLOCKS.replace("</h2><p>", f"</h2>{button}<p>")
        css = (
            ".go{display:inline-flex;height:47px;margin:12px 0 8px;background:#dde}"
            "main{padding:64px 0}#a{margin-bottom:64px}"
        )
        self.assert_answer("pass", "block-space", body, css)
        wide = css + "section h2{margin-bottom:64px}.go{margin:64px 0}"
        self.assert_fault("no more than the 64 px usual", "block-space", body, wide)

    def test_content_in_line_between_blocks_belongs_to_the_nearer_one_993(self):
        body = BLOCKS.replace("</section><section id=b>", "</section>%s<section id=b>")
        css = (
            ".go{display:inline-block;margin:%dpx 0 %dpx;background:#dde}"
            "main{padding:64px 0}"
        )
        link = "<a class=go href=/>Log</a>"
        for between in (link, f"<div style=display:contents>{link}</div>"):
            with self.subTest(between):
                at = body % f"<div></div>{between}"
                for above, below in ((12, 64), (64, 12)):
                    self.assert_answer("pass", "block-space", at, css % (above, below))
                self.assert_fault(
                    "#a and .*#b sit 16 px apart", "block-space", at, css % (12, 16)
                )

    def test_a_native_control_between_blocks_leaves_them_judged_993(self):
        body = BLOCKS.replace(
            "</section><section id=b>", "</section><input type=checkbox><section id=b>"
        )
        css = "input{margin:4px 0;vertical-align:top}main{padding:64px 0}"
        self.assert_fault("#a and .*#b sit", "block-space", body, css)

    def test_bare_text_between_blocks_does_not_hold_them_apart_993(self):
        body = BLOCKS.replace("</section><section id=b>", "</section>Log<section id=b>")
        self.assert_fault(
            "#a and .*#b sit 0 px apart", "block-space", body, "main{padding:64px 0}"
        )

    def test_a_picture_in_line_across_the_screen_parts_two_blocks_itself_993(self):
        body = BLOCKS.replace(
            "</section><section id=b>",
            "</section><svg width=100% height=200></svg><section id=b>",
        )
        self.assert_answer("pass", "block-space", body, "main{padding:64px 0}")

    def test_content_in_line_under_the_header_is_no_part_of_the_space_993(self):
        body = BLOCKS.replace("<main>", "<main><a href=/>Home</a>")
        css = "main{padding:0 0 64px}a{line-height:24px}#a{margin-bottom:64px}"
        self.assert_fault("header.* sit 0 px apart", "block-space", body, css)
        body = BLOCKS.replace("</main>", "<a href=/>Home</a></main>")
        css = "main{padding:64px 0 0}a{line-height:24px}#a{margin-bottom:64px}"
        self.assert_fault("main and footer sit 0 px apart", "block-space", body, css)

    def test_content_in_line_at_a_wrappers_end_counts_before_the_next_block_993(self):
        body = BLOCKS.replace("<section id=a>", "<div><section id=a>").replace(
            "<section id=b>",
            "<section id=x><h2>Run</h2></section><a class=go href=/>Log</a></div>"
            "<section id=b>",
        )
        css = (
            ".go{display:inline-block;margin:12px 0 16px}main{padding:64px 0}"
            "#a{margin-bottom:64px}"
        )
        self.assert_fault("#x and .*#b sit 16 px apart", "block-space", body, css)

    def test_a_floating_header_inside_the_first_block_is_read_without_a_crash_993(self):
        body = (
            "<div class=hero><header><a href=/>Log</a></header><h2>Gym</h2></div>"
            "<section id=b><h2>Food</h2><p>Log each meal.</p></section>"
        )
        css = "header{position:absolute;top:0}.hero{padding:100px 0 64px}"
        self.assert_answer("pass", "block-space", body, css)

    def test_a_blank_box_in_line_beside_a_wrapper_keeps_its_inner_gaps_993(self):
        body = BLOCKS.replace("<h2>", "<i></i><div><h2>").replace(
            "</p></section>", "</p></div></section>"
        )
        css = "i{display:inline-block;width:1px;height:1px}section h2{margin-bottom:48px}main{padding:48px 0}#a{margin-bottom:48px}"
        self.assert_fault("no more than the 48 px usual", "block-space", body, css)

    def test_content_in_line_before_a_blank_last_block_is_still_read_993(self):
        body = BLOCKS.replace("</main>", "<a href=/>Home</a><div class=s></div></main>")
        css = "a{line-height:24px}.s{height:8px}main{padding:64px 0 0}#a{margin-bottom:64px}"
        self.assert_fault("main and footer sit 8 px apart", "block-space", body, css)

    def test_sections_inside_a_wrapper_are_the_page_blocks(self):
        body = BLOCKS.replace("<section id=a>", "<h1>Log</h1><div><section id=a>")
        body = body.replace("</main>", "</div></main>")
        css = "#a{margin-bottom:%dpx}main{padding:40px 0}h1{margin-bottom:40px}"
        self.assert_answer("pass", "block-space", body, css % 40)
        self.assert_fault("#a and .*#b sit 16 px", "block-space", body, css % 16)

    def test_a_one_line_breadcrumb_is_no_block(self):
        body = BLOCKS.replace("<main>", "<main><nav><a href=/>Home</a></nav>")
        css = "main{padding:40px 0}#a{margin:17px 0 40px}"
        self.assert_answer("pass", "block-space", body, css)
        body = body.replace("Home</a>", "Home</a><br><a href=/1>Gym</a>")
        self.assert_answer("fail", "block-space", body, css)

    def test_a_picture_across_the_screen_parts_the_blocks_itself(self):
        body = "<header><a href='/'>Log</a></header><main><svg width=100% height=200></svg></main>"
        self.assert_answer("no match", "block-space", body, "svg{display:block}")


class ColumnLines(Spacing):
    BODY = f"<main><div id=c><p>{TEXT * 3}</p><p>{TEXT * 8}</p><p>{TEXT * 4}</p></div></main>"

    def test_paragraphs_a_whole_line_or_nothing_apart_pass(self):
        for space in (0, 24):
            with self.subTest(space):
                self.assert_answer(
                    "pass",
                    "column-lines",
                    self.BODY,
                    f"#c{{columns:3}}p{{margin-bottom:{space}px}}",
                )

    def test_half_a_line_between_paragraphs_fails(self):
        self.assert_fault(
            r"div#c.*off level across its 3 columns.*by 12\.0 px",
            "column-lines",
            self.BODY,
            "#c{columns:3}p{margin-bottom:12px}",
        )

    def test_columns_set_by_width_are_read_too(self):
        self.assert_answer(
            "fail", "column-lines", self.BODY, "#c{columns:400px}p{margin-bottom:12px}"
        )

    def test_text_in_one_column_is_not_judged(self):
        self.assert_answer(
            "no match", "column-lines", self.BODY, "#c{columns:900px}p{margin:12px}"
        )

    def test_a_list_of_links_in_columns_is_no_running_text(self):
        body = f"<main><ul id=c>{'<li><a href=/1>Gym</a></li>' * 9}</ul></main>"
        self.assert_answer(
            "no match", "column-lines", body, "#c{columns:2}li{margin-bottom:9px}"
        )

    def test_cards_in_columns_are_no_running_text(self):
        body = f"<main><div id=c>{f'<div class=card><p>{TEXT * 2}</p></div>' * 5}</div></main>"
        css = "#c{columns:3}.card{border:1px solid;margin-bottom:9px}"
        self.assert_answer("no match", "column-lines", body, css)

    def test_a_heading_across_every_column_starts_the_lines_afresh(self):
        body = f"<main><div id=c><p>{TEXT * 6}</p><h2>Rest</h2><p>{TEXT * 6}</p></div></main>"
        self.assert_answer(
            "pass", "column-lines", body, "#c{columns:2}h2{column-span:all;margin:7px}"
        )


class SiblingGap(Spacing):
    BUTTONS = "<main><div id=r><button>Gym</button><button>Food</button><button>Sleep</button></div></main>"
    LINKS = "<main><ul id=r><li><a href=/1>Gym</a></li><li><a href=/2>Food</a></li><li><a href=/3>Sleep</a></li></ul></main>"
    ROWS = (
        "<main><ul id=r>"
        + "<li><svg width=60 height=60></svg><p>Bench press</p></li>" * 3
        + "</ul></main>"
    )

    def row(self, gap):
        return f"#r{{display:flex;gap:{gap}px}}"

    def test_small_controls_sit_4_to_16_px_apart(self):
        for gap in (4, 16):
            self.assert_answer("pass", "sibling-gap", self.BUTTONS, self.row(gap))
        for gap in (2, 20):
            with self.subTest(gap):
                self.assert_fault(
                    f"3 small items {gap} px apart, outside 4–16 px",
                    "sibling-gap",
                    self.BUTTONS,
                    self.row(gap),
                )

    def test_text_links_in_a_row_sit_16_to_40_px_apart(self):
        self.assert_answer("pass", "sibling-gap", self.LINKS, self.row(24))
        self.assert_fault("text links 8 px", "sibling-gap", self.LINKS, self.row(8))
        self.assert_answer("no match", "sibling-gap", self.LINKS, "li{margin:3px}")

    def test_rows_with_media_sit_12_to_32_px_apart(self):
        css = "#r{{display:grid;gap:{}px}}li{{display:flex;gap:12px}}"
        self.assert_answer("pass", "sibling-gap", self.ROWS, css.format(24))
        self.assert_fault(
            "3 larger items 40 px", "sibling-gap", self.ROWS, css.format(40)
        )

    def test_two_line_items_sit_12_to_32_px_apart(self):
        body = f"<main><ul id=r>{'<li><h3>Gym</h3><p>Monday</p></li>' * 3}</ul></main>"
        css = "li{{margin-bottom:{}px}}"
        self.assert_answer("pass", "sibling-gap", body, css.format(16))
        for gap in (4, 60):
            self.assert_fault(
                f"3 larger items {gap} px", "sibling-gap", body, css.format(gap)
            )

        field = body.replace("<p>Monday</p>", "<p>kg</p><input aria-label=kg>")
        self.assert_answer(
            "no match",
            "sibling-gap",
            field,
            css.format(24) + "input{display:block;height:44px}",
        )
        ruled = css.format(0) + "li{padding:20px 0;border-bottom:1px solid}"
        self.assert_answer("no match", "sibling-gap", body, ruled)

    def test_uneven_gaps_fail(self):
        css = self.row(8) + "button:last-child{margin-left:4px}"
        self.assert_fault(
            "8 px to 12 px apart, not one gap", "sibling-gap", self.BUTTONS, css
        )

    def test_joined_split_and_evenly_shared_sets_are_left_out(self):
        for css in (
            self.row(0),
            self.row(8) + "button:last-child{margin-left:auto}",
            self.row(8) + "button:last-child{margin-left:24px}",
            self.row(8)
            + "#r{width:200px}button{width:60px}button:last-child{margin-left:auto}",
        ):
            with self.subTest(css):
                got, faults = self.judged("sibling-gap", self.BUTTONS, css)
                self.assertNotEqual(got, "fail", faults)
        self.assert_answer(
            "no match",
            "sibling-gap",
            self.LINKS,
            "#r{display:flex}li{flex:1;text-align:center}",
        )


class ControlPadding(Spacing):
    ICON = "<svg width={0} height={0}><path d='M0 0h9'/></svg>"

    def test_a_badge_keeps_its_sides_and_ends(self):
        body = "<main><span class=badge>New</span></main>"
        css = ".badge{{display:inline-block;background:#dde;padding:{}}}"
        self.assert_answer("pass", "control-padding", body, css.format("2px 8px"))
        self.assert_fault(
            "2 px on the left", "control-padding", body, css.format("2px")
        )
        self.assert_fault(
            "12 px on the top", "control-padding", body, css.format("12px 8px")
        )
        self.assert_answer("no match", "control-padding", body)

    def test_an_icon_sits_4_to_8_px_from_its_label_in_a_badge(self):
        body = f"<main><span class=badge>{self.ICON.format(12)}<b>New</b></span></main>"
        css = ".badge{{display:inline-flex;align-items:center;background:#dde;padding:2px 8px;gap:{}px}}"
        self.assert_answer("pass", "control-padding", body, css.format(4))
        self.assert_fault(
            "icon 12 px from its label", "control-padding", body, css.format(12)
        )

    def test_a_text_button_in_a_cell_keeps_its_own_gap(self):
        body = f"<main><table><tr><td><button>{self.ICON.format(12)}<b>Edit</b></button></table></main>"
        css = "td{border:1px solid;padding:8px}button{display:flex;gap:12px}"
        self.assert_answer("pass", "control-padding", body, css)
        self.assert_fault(
            "icon 12 px from its label",
            "control-padding",
            body.replace("button", "span"),
            css.replace("button", "span"),
        )

    def test_an_icon_button_pads_its_icon_4_to_12_px_all_round(self):
        body = f"<main><button aria-label=Close>{self.ICON.format(20)}</button></main>"
        css = "svg{{display:block}}button{{border:0;background:#dde;padding:{}px}}"
        self.assert_answer("pass", "control-padding", body, css.format(12))
        self.assert_fault(
            "20 px on the left.*icon button", "control-padding", body, css.format(20)
        )

    def test_a_field_pads_its_sides_4_to_16_px(self):
        body = "<main><input aria-label=Name></main>"
        css = "input{{border:1px solid #777;padding:8px {}px}}"
        self.assert_answer("pass", "control-padding", body, css.format(12))
        for sides in (2, 24):
            with self.subTest(sides):
                self.assert_fault(
                    f"{sides} px on the left.*as a field",
                    "control-padding",
                    body,
                    css.format(sides),
                )

    def test_a_fields_side_holding_an_icon_is_left_out(self):
        body = f"<main><div>{self.ICON.format(20)}<input aria-label=Find></div></main>"
        css = "div{position:relative;width:200px}svg{position:absolute;left:12px;top:8px}input{border:1px solid #777;padding:8px 12px 8px 40px;width:100%}"
        self.assert_answer("pass", "control-padding", body, css)

    def test_drawings_that_look_like_legend_keys_still_pad_1055(self):
        badge = f"<span class=badge>{self.ICON.format(8)}<b>New</b></span>"
        css = ".badge{display:inline-flex;align-items:center;background:#dde;padding:2px 8px;gap:6px}"
        self.assert_answer(
            "pass", "control-padding", f"<main>{badge} {badge}</main>", css
        )
        field = f"<div>{self.ICON.format(16)}<input aria-label=Find></div>"
        css = "div{position:relative;width:200px}svg{position:absolute;left:12px;top:8px}input{border:1px solid #777;padding:8px 12px 8px 40px;width:100%}"
        self.assert_answer(
            "pass", "control-padding", f"<main><form>{field * 2}</form></main>", css
        )

    def test_a_table_cell_keeps_its_sides_and_ends(self):
        body = "<main><table id=t><tr><td>Bench</td><td>80</td></tr><tr><td>Row</td><td>60</td></tr></table></main>"
        css = "table{{border-collapse:collapse}}tr{{border-bottom:1px solid #777}}td{{padding:{}}}"
        self.assert_answer("pass", "control-padding", body, css.format("8px 12px"))
        self.assert_fault(
            "2 px on the top.*with 3 more",
            "control-padding",
            body,
            css.format("2px 12px"),
        )
        flush = css.format("8px 12px") + "td:first-child{padding-left:0}"
        self.assert_answer("pass", "control-padding", body, flush)
        self.assert_fault(
            "0 px on the left",
            "control-padding",
            body,
            flush + "table{border:1px solid}",
        )


class BoxPadding(Spacing):
    def box(self, css, name="note", **how):
        body = f"<main><div class={name}><p>{TEXT * 4}</p></div></main>"
        return ("box-padding", body, f".{name}{{width:400px;{css}}}"), how

    def test_text_keeps_12_px_from_a_boxs_edge(self):
        at, _ = self.box("background:#eef;padding:12px")
        self.assert_answer("pass", *at)
        at, _ = self.box("background:#eef;padding:8px 12px")
        self.assert_fault("8 px from its top edge.*under 12 px", *at)

    def test_a_link_drawn_as_a_button_is_a_control_however_its_label_wraps(
        self,
    ):  # #978
        body = (
            "<main><a href='#' class=btn><svg width=16 height=16></svg>"
            "<span>Skip to the morning routine</span></a></main>"
        )
        css = (
            ".btn{display:inline-flex;align-items:center;gap:8px;width:170px;"
            "min-height:44px;border:1px solid;background:#eef;padding:8px}"
        )
        self.assert_answer("no match", "box-padding", body, css)

    def test_a_link_around_a_cards_blocks_is_still_a_box(self):
        body = f"<main><a href='#' class=note><h2>Week</h2><p>{TEXT}</p></a></main>"
        css = ".note{display:block;width:400px;border:1px solid;padding:8px}"
        self.assert_fault("8 px from its left edge", "box-padding", body, css)

    def test_a_link_declared_a_card_is_judged_as_one(self):
        body = (
            "<main><a href='#' class='note card'><span>Week</span> "
            f"<span>{TEXT * 3}</span></a></main>"
        )
        css = ".note{display:block;width:400px;border:1px solid;padding:8px}"
        self.assert_fault("under 16 px, as a card", "box-padding", body, css)

    def test_a_dense_view_takes_8_px(self):
        dense = {"more": ("--brief", "density=dense")}
        at, how = self.box("border:1px solid;padding:8px", **dense)
        self.assert_answer("pass", *at, **how)
        at, how = self.box("border:1px solid;padding:4px", **dense)
        self.assert_fault("under 8 px, as a box in a dense view", *at, **how)

    def test_a_card_and_a_dialog_take_their_own_ranges(self):
        for name, good, small, large in (
            ("card", 20, 12, 40),
            ("dialog", 32, 16, 64),
        ):
            with self.subTest(name):
                at, _ = self.box(f"border:1px solid;padding:{good}px", name)
                self.assert_answer("pass", *at)
                at, _ = self.box(f"border:1px solid;padding:{small}px", name)
                self.assert_fault(f"{small} px from its left edge", *at)
                at, _ = self.box(f"border:1px solid;padding:{large}px", name)
                self.assert_fault("from its nearest edge, over", *at)

    def test_a_panel_takes_the_cards_range_and_a_page_wide_one_the_dialogs(self):
        body = f"<main><section><h2>Week</h2><p>{TEXT * 2}</p></section></main>"
        css = "main{{padding:24px}}section{{border:1px solid;padding:{}px;{}}}"
        self.assert_answer(
            "pass", "box-padding", body, css.format(20, "") + "main{max-width:408px}"
        )
        for width in (390, 800):
            at = {"widths": (width,)}
            self.assert_answer("pass", "box-padding", body, css.format(32, ""), **at)
        for width, good, bad in (("width:400px", 20, 12), ("", 32, 16)):
            with self.subTest(width):
                self.assert_answer("pass", "box-padding", body, css.format(good, width))
                self.assert_fault(
                    f"{bad} px from its left edge.*panel",
                    "box-padding",
                    body,
                    css.format(bad, width),
                )

    def test_a_side_rule_or_a_painted_word_makes_no_box(self):
        for css in (
            "border-left:4px solid;padding-left:16px",
            "background:linear-gradient(red,blue) text;color:transparent",
        ):
            with self.subTest(css):
                at, _ = self.box(css)
                self.assert_answer("no match", *at)

    def test_a_legend_on_its_fieldsets_border_is_left_out(self):
        body = (
            f"<main><fieldset><legend>Set</legend><p>{TEXT * 4}</p></fieldset></main>"
        )
        css = "fieldset{{width:400px;border:1px solid;padding:{}px}}"
        self.assert_answer("pass", "box-padding", body, css.format(16))
        self.assert_answer("fail", "box-padding", body, css.format(4))

    def test_cards_padded_unlike_each_other_fail(self):
        body = f"<main>{f'<div class=card><p>{TEXT * 3}</p></div>' * 3}</main>"
        css = ".card{border:1px solid;width:400px;padding:16px}"
        self.assert_answer("pass", "box-padding", body, css)
        self.assert_fault(
            "pads its side 24 px, where the page's other boxes of its kind take 16 px",
            "box-padding",
            body,
            css + ".card:last-child{padding:16px 24px}",
        )

    def test_a_band_across_the_page_and_an_unpainted_box_are_no_box(self):
        for css in ("width:auto;background:#eef", "padding:2px"):
            with self.subTest(css):
                at, _ = self.box(css)
                self.assert_answer("no match", *at)

    def test_a_one_line_list_row_with_a_fill_is_no_box(self):
        body = "<main><ul><li>Gym</li><li id=on>Food</li></ul></main>"
        css = "main{width:600px}li{margin-bottom:4px}#on{background:#dde;padding:4px}"
        self.assert_answer("no match", "box-padding", body, css)


class GutterWidth(Spacing):
    CARDS = f"<main><div id=g>{f'<div class=card><h3>Day</h3><p>{TEXT}</p></div>' * 3}</div></main>"
    GRID = "#g{{display:grid;grid-template-columns:repeat(3,1fr);gap:{}px}}.card{{border:1px solid}}"
    SPLIT = f"<main><div id=g><p>{TEXT * 4}</p><svg></svg></div></main>"

    def test_like_columns_take_a_gutter_by_width(self):
        for width, good, bad in ((1280, 32, 40), (390, 24, 28)):
            with self.subTest(width):
                at = {"widths": (width,)}
                self.assert_answer(
                    "pass", "gutter-width", self.CARDS, self.GRID.format(good), **at
                )
                self.assert_fault(
                    f"3 like columns {bad} px apart, outside",
                    "gutter-width",
                    self.CARDS,
                    self.GRID.format(bad),
                    **at,
                )

    def test_unlike_blocks_take_up_to_80_px(self):
        css = "#g{{display:flex;gap:{}px}}#g>*{{flex:1}}"
        self.assert_answer("pass", "gutter-width", self.SPLIT, css.format(64))
        self.assert_fault(
            "2 unlike columns 96 px", "gutter-width", self.SPLIT, css.format(96)
        )

    def test_text_and_an_image_of_one_class_are_unlike(self):
        body = f"<main><div id=g><div class=c><p>{TEXT * 4}</p></div><div class=c><svg width=300></svg></div></div></main>"
        css = "#g{{display:flex;gap:{}px}}.c{{flex:1}}"
        self.assert_answer("pass", "gutter-width", body, css.format(64))
        self.assert_answer("fail", "gutter-width", body, css.format(96))

    def test_columns_parted_by_their_own_padding_are_read(self):
        body = f"<main><div id=g>{f'<div class=c><p>{TEXT * 3}</p></div>' * 3}</div></main>"
        css = "#g{{display:flex}}.c{{flex:1;padding:0 {}px}}"
        self.assert_answer("pass", "gutter-width", body, css.format(12))
        self.assert_fault("3 like columns 100 px", "gutter-width", body, css.format(50))

    def test_a_rule_between_columns_ends_the_gutter(self):
        body = f"<main><div id=g>{f'<div class=c><p>{TEXT * 3}</p></div>' * 3}</div></main>"
        css = "#g{display:flex}.c{flex:1;padding:0 24px}"
        self.assert_answer(
            "pass", "gutter-width", body, css + ".c+.c{border-left:1px solid}"
        )
        self.assert_answer(
            "pass",
            "gutter-width",
            body,
            css + ".c:not(:last-child){border-right:1px solid}",
        )
        self.assert_answer("fail", "gutter-width", body, css)

    def test_a_column_set_off_from_the_rest_shares_no_gutter(self):
        css = "#g{display:flex;gap:24px}.card{border:1px solid;flex:1}.card:last-child{margin-left:100px}"
        self.assert_answer("pass", "gutter-width", self.CARDS, css)

    def test_pictures_alone_take_a_gutter_from_2_px(self):
        body = f"<main><div id=g>{'<svg></svg>' * 3}</div></main>"
        self.assert_answer("pass", "gutter-width", body, self.GRID.format(2))

    def test_a_flex_row_of_columns_unevenly_apart_fails(self):
        css = "#g{display:flex;gap:16px}.card{border:1px solid;flex:1}.card:last-child{margin-left:8px}"
        self.assert_fault(
            "16 px to 24 px apart, not one gutter", "gutter-width", self.CARDS, css
        )

    def test_a_row_of_chips_or_words_is_no_grid(self):
        css = "#g{display:flex;gap:6px}#g>*{border:1px solid;width:60px}"
        for tag in ("button", "span"):
            with self.subTest(tag):
                body = (
                    f"<main><div id=g>{f'<{tag}>Bench press</{tag}>' * 3}</div></main>"
                )
                self.assert_answer("no match", "gutter-width", body, css)

    def test_columns_joined_with_no_gap_are_left_out(self):
        self.assert_answer("no match", "gutter-width", self.CARDS, self.GRID.format(0))


class SideMargin(Spacing):
    def margin(self, side, width):
        return (
            self.assert_answer,
            (
                "side-margin",
                f"<main><p>{TEXT * 8}</p></main>",
                f"main{{padding:0 {side}px}}",
            ),
            {"widths": (width,)},
        )

    def test_text_keeps_its_margin_at_each_width(self):
        for width, good, bad in (
            (390, (16, 24), (8, 32)),
            (800, (16, 32), (8, 40)),
            (1280, (24, 80), (16,)),
        ):
            for side in good:
                with self.subTest(width=width, side=side):
                    check, at, how = self.margin(side, width)
                    check("pass", *at, **how)
            for side in bad:
                with self.subTest(width=width, side=side):
                    check, at, how = self.margin(side, width)
                    check("fail", *at, **how)

    def test_a_control_at_the_screens_right_edge_fails(self):
        body = "<header><button>Menu</button></header><main><p>Log</p></main>"
        css = "main{padding:24px}header{display:flex;justify-content:end}"
        self.assert_fault(
            "button sits 0 px from the viewport's right edge",
            "side-margin",
            body,
            css,
        )

    def test_a_skip_link_kept_above_the_page_is_left_out(self):
        body = f"<header><a class=s href=#m>Skip</a></header><main id=m><p>{TEXT * 9}</p></main>"
        css = (
            "header{height:40px}main{padding:16px}.s{position:absolute;left:4px;top:0}"
        )
        at = {"widths": (390,)}
        self.assert_answer("fail", "side-margin", body, css, **at)
        css += ".s{transform:translateY(-100%)}"
        self.assert_answer("pass", "side-margin", body, css, **at)

    def test_a_card_or_a_capped_container_starts_the_content(self):
        for css in (
            "main{padding:16px}div{border:1px solid;padding:24px}",
            "main{padding:16px}div{max-width:280px;margin:auto}",
        ):
            with self.subTest(css):
                self.assert_answer(
                    "pass",
                    "side-margin",
                    f"<main><div><p>{TEXT * 4}</p></div></main>",
                    css,
                    widths=(390,),
                )

    def test_centred_content_owes_no_top_of_the_range(self):
        body = "<main><p>Log each set.</p></main>"
        for css in (
            "main{display:flex;justify-content:center}",
            "main{display:grid;justify-items:center}",
            "p{width:min(200px,100% - 32px);margin:auto}",
        ):
            with self.subTest(css):
                self.assert_answer("pass", "side-margin", body, css, widths=(390,))
        body += "<footer><p>Terms</p><p>Privacy</p></footer>"
        css = "main{padding:16px}footer{display:flex;gap:16px;justify-content:center}"
        self.assert_answer("pass", "side-margin", body, css, widths=(390,))
        body = f"<main><svg></svg><div><p>{TEXT * 9}</p></div></main>"
        for css in (
            "main{display:grid;justify-items:center}svg{width:100%}div{width:600px}",
            "svg{width:100%}div{padding:0 max(24px,50% - 300px)}",
        ):
            with self.subTest(css):
                self.assert_answer("pass", "side-margin", body, css, widths=(800,))
        body = "<main><p>Log each set.</p></main>"
        for css in ("p{margin:0 40px}", "p{margin-left:40px}"):
            with self.subTest(css):
                self.assert_answer("fail", "side-margin", body, css, widths=(390,))

    def test_content_beside_a_menu_owes_no_top_of_the_range(self):
        body = f"<div class=w><nav><a href=/1>Gym</a></nav><main><p>{TEXT * 4}</p></main></div>"
        css = ".w{display:grid;grid-template-columns:200px 1fr;gap:24px;padding:24px}"
        self.assert_answer("pass", "side-margin", body, css, widths=(800,))

    def test_a_row_that_scrolls_sideways_and_a_side_rail_are_left_out(self):
        body = f"<nav><a href=/1>Gym</a></nav><main><div class=s><p>{TEXT * 9}</p></div><p>Log</p></main>"
        css = "body{display:flex}nav{height:600px;width:80px;padding:4px}main{flex:1;min-width:0;padding-right:24px}.s{overflow-x:auto;margin-right:-24px}.s p{white-space:nowrap}"
        self.assert_answer("pass", "side-margin", body, css)


class ColumnSpan(Spacing):
    MAIN = "main{max-width:1200px;margin:auto}"

    def test_running_text_spans_two_thirds_at_most(self):
        body = f"<main><section><p>{TEXT * 20}</p></section></main>"
        self.assert_answer(
            "pass", "column-span", body, self.MAIN + "p{max-width:800px}"
        )
        self.assert_fault("with running text", "column-span", body, self.MAIN)
        self.assert_answer("no match", "column-span", body, self.MAIN, widths=(1010,))

    def test_a_reading_page_takes_the_width_its_role_gives(self):
        body = f"<main><p>{TEXT * 20}</p></main>"
        reading = {"more": ("--brief", "page=reading")}
        css = "main{{max-width:{}px;margin:auto}}"
        self.assert_answer("fail", "column-span", body, css.format(800))
        self.assert_answer("pass", "column-span", body, css.format(800), **reading)
        self.assert_answer("fail", "column-span", body, css.format(1000), **reading)

    def test_a_menu_beside_the_main_content_counts_in_the_pages_width(self):
        body = f"<div class=w><nav><a href=/1>Gym</a></nav><main><p>{TEXT * 20}</p></main></div>"
        css = ".w{display:grid;grid-template-columns:200px 1fr;gap:24px}p{max-width:850px}"
        self.assert_answer("pass", "column-span", body, css, widths=(1400,))
        css += "main{max-width:900px}"
        self.assert_answer("fail", "column-span", body.replace("nav", "div"), css)

    def test_a_forms_fields_span_two_thirds_at_most(self):
        body = (
            "<main><form><input aria-label=Name><input aria-label=Mail></form></main>"
        )
        css = self.MAIN + "input{display:block;width:100%}"
        self.assert_answer("pass", "column-span", body, css + "form{max-width:480px}")
        self.assert_fault("form.*a form's fields", "column-span", body, css)

    def test_a_supporting_column_takes_a_quarter_to_a_third(self):
        body = "<div id=p><main><h1>Log</h1></main><aside><p>Next</p></aside></div>"
        css = "#p{{display:grid;gap:24px;grid-template-columns:{}}}"
        self.assert_answer("pass", "column-span", body, css.format("2fr 1fr"))
        self.assert_answer("pass", "column-span", body, css.format("3fr 1fr"))
        for tracks in ("1fr 1fr", "6fr 1fr"):
            with self.subTest(tracks):
                self.assert_fault(
                    "aside takes", "column-span", body, css.format(tracks)
                )

    def test_like_items_take_equal_shares(self):
        body = GutterWidth.CARDS
        css = ".card{{border:1px solid}}#g{{display:grid;gap:16px;grid-template-columns:{}}}"
        self.assert_answer("pass", "column-span", body, css.format("1fr 1fr 1fr"))
        self.assert_fault(
            "not an equal share", "column-span", body, css.format("2fr 1fr 1fr")
        )


class TranslatedColumn(Spacing):
    WORD = "Trainingsfortschrittsaufzeichnung"
    HEAD = '<link rel=alternate hreflang=de href="de.html">'
    GONE = '<link rel=alternate hreflang=fr href="gone.html">'

    def served(self, css, *, word=WORD, lang="de"):
        css += "h2{font-size:16px}"
        (self.folder / "de.html").write_text(
            page_of(f"<main><h2>{word}</h2></main>", css, lang=lang)
        )
        return "translated-column", "<main><h2>Log</h2></main>", css

    def test_a_column_holding_its_longest_word_in_each_language_passes(self):
        at = self.served("h2{width:320px}")
        self.assert_answer("pass", *at, head=self.HEAD)

    def test_a_word_broken_with_no_hyphen_fails_in_its_language(self):
        at = self.served("h2{width:120px;overflow-wrap:anywhere}")
        faults = self.assert_fault(
            f"h2 breaks '{self.WORD}' across lines with no hyphen, in de",
            *at,
            head=self.HEAD,
        )
        self.assertIn(390, {w for w, *_ in faults})

    def test_a_word_past_its_columns_side_fails(self):
        self.assert_fault(
            "narrower than its longest word",
            *self.served("h2{width:120px}"),
            head=self.HEAD,
        )

    def test_a_break_its_language_allows_passes(self):
        css = "h2{width:120px;overflow-wrap:anywhere;"
        for word, more in (
            (self.WORD, "hyphens:auto}"),
            ("Trainings&shy;fort&shy;schritts&shy;auf&shy;zeich&shy;nung", "}"),
            ("筋力トレーニングの記録を毎日つける", "}"),
        ):
            with self.subTest(word):
                self.assert_answer(
                    "pass", *self.served(css + more, word=word), head=self.HEAD
                )

    def test_a_raised_first_letter_is_no_break(self):
        at = self.served("h2{width:320px}h2::first-letter{font-size:64px}")
        self.assert_answer("pass", *at, head=self.HEAD)

    def test_a_language_page_that_answers_an_error_is_not_judged(self):
        at = self.served("h2{width:320px}")
        with localhost.served(directory=self.folder) as origin:
            said = self.assert_answer(
                "not judged", *at, head=self.GONE, url=f"{origin}/page.html"
            )
        self.assertIn("answers 404", said)

    def test_a_page_in_one_language_has_no_match(self):
        at = self.served("h2{width:120px}")
        self.assert_answer("no match", *at)

    def test_a_language_it_cannot_open_is_not_judged(self):
        at = self.served("h2{width:320px}")
        for href, why in (
            ("https://example.com/de/", "on another site"),
            ("gone.html", "answers nothing"),
        ):
            with self.subTest(href):
                head = f'<link rel=alternate hreflang=de href="{href}">'
                said = self.assert_answer("not judged", *at, head=head)
                self.assertIn(why, said)


class Program(unittest.TestCase):
    def test_a_run_on_the_live_table_answers_the_spacing_records(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text(page_of(BLOCKS, "main{padding:8px 0}"))
            r = child.run(
                [
                    *(sys.executable, SCRIPT, str(page), "--out", f"{folder}/out"),
                    *("--widths", "1280-1280", "--records", "--brief", "density=open"),
                ],
                timeout=SWEEP_S,
            )
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            got = json.loads(pathlib.Path(folder, "out", "layout.json").read_text())
        self.assertEqual(got["records"]["answers"]["vault.block-space"], "fail")
        self.assertEqual(got["records"]["answers"]["vault.side-margin"], "fail")
        self.assertRegex(r.stdout, r"\nvault\.block-space: fail\n")

    def test_column_span_without_the_line_it_reads_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            table = pathlib.Path(folder, "t.table")
            table.write_text(f"{line_of('phone-width')}\n{line_of('column-span')}\n")
            r = child.run(
                [sys.executable, SCRIPT, "x.html", "--out", folder, "--records"]
                + ["--table", str(table)],
                timeout=SWEEP_S,
            )
        self.assertEqual(r.returncode, 2)
        self.assertRegex(r.stderr, "no content-width line, which column-span needs")


class TextTracks(Spacing):
    PROSE = "Weight, sets and reps, written down after each set so none is lost. " * 3
    ITEMS = f"<ul><li>{PROSE}</li><li>{PROSE}</li></ul>"
    COLUMN = f"<section><h2>Rules</h2>{ITEMS}</section>"
    PAIR = f'<div class="cols">{COLUMN}{COLUMN}</div>'
    FULL = ".cols{{display:grid;grid-template-columns:1fr 1fr;column-gap:32px;padding:0 {}px}}"
    CAPPED = (
        ".cols{display:grid;grid-template-columns:1fr 1fr;column-gap:32px;"
        "max-width:900px;margin:auto}li{max-width:360px}"
    )

    def verdict(self, answer, body=PAIR, css="", **how):
        return self.assert_answer(answer, "text-tracks", body, css, **how)

    def test_a_gap_over_the_side_margin_fails(self):
        self.verdict("pass", css=self.FULL.format(32))
        (fault,) = self.verdict("fail", css=self.FULL.format(24))
        self.assertIn("32 px apart, over the 24 px side margin", fault[2])
        self.assertIn(
            "0 px of the track of div.cols > section:nth-of-type(1) unused", fault[2]
        )

    def test_a_lists_indent_counts_in_the_gap_and_the_margin(self):
        indent = "ul{padding-left:20px}"
        body = self.PAIR.replace("<h2>Rules</h2>", "")
        self.verdict("pass", body, self.FULL.format(32) + indent)
        self.verdict("fail", body, self.FULL.format(30) + indent)

    def bulleted(self, gap, *, rtl=False, both=False, css=""):
        start, way = ("right", "rtl") if rtl else ("left", "ltr")
        prose = f"<section><p>{self.PROSE}</p></section>"
        bullets = f"<section>{self.ITEMS}</section>"
        first = bullets if both else prose
        body = f'<div class="cols" dir="{way}">{first}{bullets}</div>'
        grid = self.FULL.format(29 if both else 32).replace(
            "gap:32px", f"gap:{gap - 3}px"
        )
        return body, grid + f"ul{{padding-{start}:20px;list-style:disc}}" + css

    def test_a_list_marker_ends_the_gap_and_the_margin_1079(self):
        for rtl in (False, True):
            for both in (False, True):
                with self.subTest(rtl=rtl, both=both):
                    self.verdict("pass", *self.bulleted(32, rtl=rtl, both=both))
                    wide = self.bulleted(60, rtl=rtl, both=both)
                    (fault,) = self.verdict("fail", *wide)
                    self.assertIn("60 px apart, over the 32 px side margin", fault[2])

    def test_a_marker_nobody_sees_leaves_its_indent_in_the_gap_1079(self):
        for how, css in (
            ("no marker", "ul{list-style:none}"),
            ("a clear one", "li::marker{color:transparent}"),
            ("a clear oklch one", "li::marker{color:oklch(0 0 0 / 0)}"),
            ("a blank string", 'ul{list-style-type:" "}'),
        ):
            with self.subTest(how=how):
                (fault,) = self.verdict("fail", *self.bulleted(32, css=css))
                self.assertIn("49 px apart, over the 32 px side margin", fault[2])

    def test_a_number_a_string_and_a_summarys_triangle_are_read_1079(self):
        for how, css in (
            ("a number", "ul{list-style:decimal}"),
            ("a string", 'ul{list-style-type:"->  "}'),
        ):
            with self.subTest(how=how):
                self.verdict("pass", *self.bulleted(32, css=css))
        folded = f"<details open><summary>{self.PROSE}</summary></details>"
        body = f'<div class="cols"><section><p>{self.PROSE}</p></section>'
        body += f"<section>{folded}</section></div>"
        css = self.FULL.format(32).replace("gap:32px", "gap:17px")
        css += "summary{margin-left:20px;list-style-position:outside}"
        self.verdict("pass", body, css)
        self.verdict("fail", body, css + "summary{list-style-type:none}")

    def test_a_devtools_fault_reading_a_marker_is_not_taken_for_no_marker_1079(self):
        root = {"backendNodeId": 1, "pseudoElements": []}
        root["pseudoElements"] = [{"pseudoType": "marker", "backendNodeId": 2}]
        quad = {"model": {"border": [0] * 8}}
        for how, said in (
            ("another error", {"DOM.getBoxModel": PlaywrightError("No node found")}),
            (
                "a thrown script",
                {"Runtime.callFunctionOn": {"exceptionDetails": {"text": "boom"}}},
            ),
        ):
            with self.subTest(how=how):
                answers = {
                    "DOM.getDocument": {"root": root},
                    "DOM.getBoxModel": quad,
                    "DOM.resolveNode": {"object": {"objectId": "o"}},
                    **said,
                }
                page = mock.MagicMock()
                page.context.new_cdp_session.return_value.send.side_effect = (
                    lambda method, params, answers=answers: _answer(answers[method])
                )
                with self.assertRaisesRegex(Exception, "No node found|boom"):
                    layout.spacing.note_markers(page)

    def test_a_marker_with_no_box_does_not_stop_the_check_1079(self):
        body, css = self.bulleted(32)
        self.verdict("pass", body + "<canvas><ul><li>x</li></ul></canvas>", css)

    def test_a_picture_marker_and_a_column_that_is_an_item_are_read_1079(self):
        image = (
            "ul{list-style-image:linear-gradient(red,red)}li::marker{color:transparent}"
        )
        self.verdict("pass", *self.bulleted(29, css=image))
        (fault,) = self.verdict("fail", *self.bulleted(32, css=image))
        self.assertIn("35 px apart, over the 32 px", fault[2])
        items = f"<li>{self.PROSE}</li>" * 2
        css = ".cols{display:grid;grid-template-columns:1fr 1fr;column-gap:32px;"
        css += "padding:0 32px;list-style:disc}"
        self.verdict("pass", f'<ul class="cols">{items}</ul>', css)
        (fault,) = self.verdict(
            "fail",
            f'<ul class="cols">{items}</ul>',
            css.replace("gap:32px", "gap:60px"),
        )
        self.assertIn("43 px apart, over the 15 px", fault[2])

    def test_padding_inside_a_text_blocks_end_is_part_of_the_gap(self):
        css = self.FULL.format(40)
        self.verdict("pass", css=css)
        self.verdict("fail", css=css + "li{padding-right:20px}")

    def test_an_unused_track_fails_however_wide_the_margin(self):
        (fault,) = self.verdict("fail", css=self.CAPPED)
        self.assertEqual(
            fault[2],
            "sets their content 106 px apart, against a 190 px side margin, "
            "with 74 px of the track of div.cols > section:nth-of-type(1) unused",
        )

    def test_the_last_columns_unused_track_fails(self):
        css = self.CAPPED.replace("li{", "section+section li{")
        self.verdict("fail", css=css)

    def test_a_capped_column_in_a_wider_track_fails(self):
        css = self.CAPPED.replace("li{max-width", "section{max-width")
        (fault,) = self.verdict("fail", css=css)
        self.assertIn(
            "74 px of the track of div.cols > section:nth-of-type(1) unused", fault[2]
        )

    def test_named_grid_lines_leave_the_track_readable(self):
        css = self.CAPPED.replace("li{max-width", "section{max-width")
        self.verdict("fail", css=css.replace("1fr 1fr", "[a] 1fr [b] 1fr [c]"))

    def test_safe_justification_packs_as_the_plain_one_does(self):
        css = ".cols{display:grid;grid-template-columns:360px 360px;justify-content:safe center;column-gap:32px;padding:0 240px}"
        self.verdict("pass", css=css)

    def test_a_columns_own_end_padding_is_no_unused_track(self):
        self.verdict("pass", css=self.FULL.format(64) + "section{padding:0 12px}")

    def test_auto_fit_tracks_packed_to_their_text_pass(self):
        css = (
            ".cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),max-content));"
            "justify-content:center;column-gap:32px}li{max-width:360px}"
        )
        self.verdict("pass", css=css, widths=(1332, 2560))

    def test_a_capped_column_spanning_tracks_fails(self):
        css = (
            ".cols{display:grid;grid-template-columns:repeat(12,1fr);column-gap:32px;padding:0 200px}"
            "section{grid-column:span 6;max-width:300px}"
        )
        (fault,) = self.verdict("fail", css=css)
        self.assertIn("124 px of the track of", fault[2])

    def test_a_pane_wrapped_in_its_column_is_no_row_of_text(self):
        body = f'<div class="cols"><div><aside>{self.COLUMN}</aside></div>{self.COLUMN}</div>'
        self.verdict("no match", body, self.CAPPED)

    def test_a_columns_end_border_is_no_unused_track(self):
        self.verdict(
            "pass", css=self.FULL.format(80) + "section{border-right:4px solid}"
        )

    def test_text_in_inline_elements_is_measured_by_its_block(self):
        body = self.PAIR.replace("<li>", "<li><span>").replace("</li>", "</span></li>")
        self.verdict("pass", body, self.FULL.format(32))

    def test_packed_tracks_pass(self):
        css = (
            ".cols{display:grid;grid-template-columns:repeat(2,minmax(0,360px));"
            "justify-content:center;column-gap:32px}"
        )
        self.verdict("pass", css=css)

    def test_ragged_line_ends_in_full_tracks_pass(self):
        words = "Incomprehensibilities counterrevolutionaries " * 6
        body = self.PAIR.replace(self.PROSE, words)
        self.verdict("pass", body, self.FULL.format(32))

    def test_a_right_to_left_page_is_measured_from_the_right(self):
        css = ".cols{{display:grid;grid-template-columns:1fr 1fr;column-gap:32px;padding:0 {}px 0 {}px}}"
        rtl = self.PAIR.replace('class="cols"', 'class="cols" dir="rtl"')
        self.verdict("pass", rtl, css.format(60, 20))
        self.verdict("fail", rtl, css.format(20, 60))
        self.verdict("pass", css=css.format(20, 60))
        capped = self.CAPPED
        (fault,) = self.verdict("fail", rtl, capped)
        self.assertIn(
            "74 px of the track of div.cols > section:nth-of-type(2) unused", fault[2]
        )

    ICON = (
        '<svg class="ico" width="20" height="20"><circle cx="10" cy="10" r="9"/></svg>'
    )
    NOTE_CSS = (
        FULL.format(32) + ".note{display:flex;gap:8px;align-items:flex-start}"
        ".ico{flex:none;width:20px;height:20px}"
    )

    def noted(self, icon, *, first=False, last=False, rtl=False):
        opens = f'<div class="note">{icon}<p>{self.PROSE}</p></div>'
        ends = f'<div class="note"><p>{self.PROSE}</p>{icon}</div>'
        pair = (ends if last else self.COLUMN) + (opens if first else self.COLUMN)
        return f'<div class="cols"{' dir="rtl"' if rtl else ""}>{pair}</div>'

    def assert_wide(self, left, css="", icon=""):
        note = f'<div class="note">{icon}<p>{self.PROSE}</p></div>'
        body = f'<div class="cols">{left}{note}</div>'
        css = self.NOTE_CSS.replace("gap:32px", "gap:60px") + css
        (fault,) = self.verdict("fail", body, css)
        self.assertIn("60 px apart, over the 32 px side margin", fault[2])

    def test_what_is_clipped_or_off_screen_leaves_the_gutter_wide_1062(self):
        prose = f"<p>{self.PROSE}</p>"
        chips = "<div class=chips>" + "<b>Deadlift</b>" * 12 + "</div>"
        chip_css = (
            ".chips{{display:flex;gap:8px;overflow-x:{}}}"
            ".chips b{{flex:none;width:90px;background:#ddd}}"
        )
        for how, extra, css in (
            ("scrolled", chips, chip_css.format("auto")),
            ("cut off", chips, chip_css.format("hidden")),
            (
                "parked off screen",
                "<input class=trap>",
                ".trap{position:absolute;left:-9999px}",
            ),
        ):
            with self.subTest(how):
                self.assert_wide(f"<div style='min-width:0'>{prose}{extra}</div>", css)

    def test_an_icon_opening_the_row_ends_the_side_margin_1062(self):
        opens = f'<div class="note">{self.ICON}<p>{self.PROSE}</p></div>'
        for how in ("", ' dir="rtl"'):
            with self.subTest(how):
                body = f'<div class="cols"{how}>{opens}{self.COLUMN}</div>'
                self.assert_gutter(body, self.NOTE_CSS)

    def test_a_character_that_is_a_letter_or_digit_ends_the_gap_1062(self):
        for how, icon in (("a letter symbol", "&#8505;"), ("a step number", "1")):
            with self.subTest(how):
                icon = f'<span class="ico">{icon}</span>'
                self.assert_gutter(self.noted(icon, first=True), self.NOTE_CSS)

    def test_an_icon_in_a_columns_end_padding_hides_no_unused_track_1062(self):
        css = (
            ".cols{display:grid;grid-template-columns:420px 420px;column-gap:32px;"
            "padding:0 204px}.note{position:relative;max-width:400px;padding-right:28px}"
            ".ico{position:absolute;top:0;right:0;width:20px;height:20px}"
        )
        note = f'<div class="note"><p>{self.PROSE}</p>{self.ICON}</div>'
        (fault,) = self.verdict(
            "fail", f'<div class="cols">{note}{self.COLUMN}</div>', css
        )
        self.assertIn("20 px of the track of div.cols > div.note unused", fault[2])

    def assert_gutter(self, body, css):
        self.verdict("pass", body, css)
        (fault,) = self.verdict("fail", body, css.replace("gap:32px", "gap:60px"))
        self.assertIn("60 px apart, over the 32 px side margin", fault[2])

    def test_an_icon_opening_a_column_ends_the_gap_1062(self):
        glyphed = ".ico::before{content:'\\26a0'}"
        masked = ".ico{background:none;mask-image:linear-gradient(#000,#000)}"
        for how, icon, css in (
            ("svg", self.ICON, ""),
            ("a character", '<span class="ico">&#9888;</span>', ""),
            ("a pseudo-element", '<span class="ico"></span>', glyphed),
            ("a mask", '<span class="ico icon"></span>', masked),
            ("a filled box", '<span class="ico"></span>', ".ico{background:#c00}"),
        ):
            with self.subTest(how):
                self.assert_gutter(self.noted(icon, first=True), self.NOTE_CSS + css)

    def test_an_icon_set_in_a_columns_padding_ends_the_gap_1062(self):
        css = ".note{position:relative;padding-left:28px}.ico{position:absolute;left:0}"
        self.assert_gutter(self.noted(self.ICON, first=True), self.NOTE_CSS + css)

    def test_an_icon_ending_a_column_ends_the_gap_and_fills_its_track_1062(self):
        self.assert_gutter(self.noted(self.ICON, last=True), self.NOTE_CSS)

    def test_icons_end_the_gap_on_a_right_to_left_page_1062(self):
        for side in ("first", "last"):
            with self.subTest(side):
                body = self.noted(self.ICON, rtl=True, **{side: True})
                self.assert_gutter(body, self.NOTE_CSS)

    def test_empty_padding_still_counts_in_the_gap_1062(self):
        body = self.noted("", first=True)
        css = self.NOTE_CSS + ".note{padding-left:28px}"
        (fault,) = self.verdict("fail", body, css)
        self.assertIn("60 px apart, over the 32 px side margin", fault[2])

    def test_cards_show_where_their_columns_end(self):
        css = self.CAPPED + "section{border:1px solid;padding:16px}li{max-width:200px}"
        self.verdict("no match", css=css)
        boxed = self.PAIR.replace("<section>", "<section><div>").replace(
            "</section>", "</div></section>"
        )
        self.verdict("no match", boxed, css.replace("section{", "section>div{"))

    def test_a_column_of_cards_is_no_text_column(self):
        css = self.CAPPED + "li{border:1px solid;padding:8px}"
        self.verdict("no match", css=css)

    def test_short_links_that_never_wrap_are_no_text_column(self):
        links = "<ul><li><a href=a>About us</a></li><li><a href=b>Contact</a></li></ul>"
        body = f'<footer class="cols">{links}{links}</footer>'
        self.verdict("no match", body, self.FULL.format(8))

    def test_columns_stacked_on_a_phone_are_no_row(self):
        css = ".cols{display:grid;padding:0 16px}li{max-width:200px}"
        self.verdict("no match", css=css, widths=(390,))

    def test_the_margin_is_the_rows_not_the_column_befores(self):
        css = self.FULL.format(32).replace("1fr 1fr", "1fr 1fr 1fr")
        body = f'<div class="cols">{self.COLUMN * 3}</div>'
        self.verdict("pass", body, css)
        self.verdict("fail", body, css.replace("padding:0 32px", "padding:0 24px"))

    def test_packed_tracks_pass_however_they_are_justified(self):
        css = ".cols{{display:grid;grid-template-columns:360px 360px;justify-content:{};column-gap:32px;padding:0 240px}}"
        for how in ("start", "end", "space-between", "space-around", "space-evenly"):
            with self.subTest(how):
                self.verdict("pass", css=css.format(how))

    def test_a_wrapping_heading_does_not_fill_its_track(self):
        body = self.PAIR.replace("Rules", self.PROSE)
        self.verdict("fail", body, self.CAPPED)

    def test_a_column_mostly_of_short_lines_is_no_text_column(self):
        items = "<li>Press send, then wait.</li>" * 12
        column = f"<section><ul><li>{self.PROSE[:70]}</li>{items}</ul></section>"
        self.verdict("no match", f'<div class="cols">{column * 2}</div>', self.CAPPED)

    def test_columns_in_a_nav_or_a_sideways_scroller_are_no_row(self):
        self.verdict("no match", f"<nav>{self.PAIR}</nav>", self.CAPPED)
        css = ".cols{display:grid;grid-template-columns:900px 900px;overflow-x:auto}li{max-width:360px}"
        self.verdict("no match", css=css)

    def test_columns_with_a_picture_between_are_not_a_pair(self):
        picture = '<div><img alt="" width="100" height="100" src="data:,"></div>'
        body = f'<div class="cols">{self.COLUMN}{picture}{self.COLUMN}</div>'
        css = self.FULL.format(32).replace("1fr 1fr", "1fr 100px 1fr")
        self.verdict("no match", body, css)

    def test_a_table_or_a_picture_is_no_text_column(self):
        cell = f"<table><tr><td>{self.PROSE}</td></tr></table>"
        picture = '<img alt="" width="360" height="600" src="data:,">'
        for other in (cell, picture + "<p>A short caption.</p>"):
            body = f'<div class="cols">{self.COLUMN}<div>{other}</div></div>'
            self.verdict("no match", body, self.CAPPED)
        tall = f'<div class="cols">{self.COLUMN}<div>{picture}<p>{self.PROSE}</p></div></div>'
        self.verdict("no match", tall, self.CAPPED)

    def test_a_pane_beside_text_is_the_pane_rules(self):
        for tag in ("aside", "nav"):
            body = f'<div class="cols">{self.COLUMN}<{tag}>{self.ITEMS}</{tag}></div>'
            self.verdict("no match", body, self.CAPPED)

    def test_packed_like_items_pass_with_the_content_width(self):
        body = f'<main><div class="cols">{self.COLUMN * 8}</div></main>'
        css = (
            ".cols{display:grid;grid-template-columns:repeat(2,minmax(0,500px));"
            "justify-content:center;column-gap:32px}"
        )
        self.verdict("pass", body, css)
        self.assert_answer("pass", "content-width", body, css)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
