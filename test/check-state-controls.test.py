import json
import os
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import child
from check_state import (
    CLI_TIMEOUT_S,
    EXPANDED_LINE,
    FIXTURES,
    HERE,
    PageRun,
    command,
    run_line,
    state,
    table_for,
)

PORTAL = """<!doctype html><html lang="en"><title>Portal</title>
<button id="file" aria-haspopup="menu" aria-expanded="false">File</button>
<script>
  const file = document.getElementById("file");
  const menu = (html) => {
    const el = document.createElement("div");
    el.setAttribute("role", "menu");
    el.innerHTML = html;
    document.body.append(el);
    return el;
  };
  let open = null;
  const shut = () => {
    open?.remove();
    open = null;
    file.setAttribute("aria-expanded", false);
  };
  file.onclick = () => {
    if (open) return shut();
    file.setAttribute("aria-expanded", true);
    open = menu('<button role="menuitem" aria-haspopup="menu" aria-expanded="false">Share</button>');
    open.firstChild.onclick = () => menu('<button role="menuitem">Mail</button>');
  };
  addEventListener("keydown", (e) => e.key === "Escape" && shut());
</script></html>"""


MENUS = pathlib.Path(HERE, "fixtures", "drivers", "overlay-redrawn.html")
REDRAWN = MENUS.resolve().as_uri()


class RedrawnMenus(unittest.TestCase):  # #868
    def test_a_menu_that_shuts_its_submenu_passes_however_it_is_redrawn(self):
        for redraws in ("whole", "content", "whole&unnamed&renames"):
            for line in (
                "vault.submenu-close | submenu",
                EXPANDED_LINE,
            ):
                with self.subTest(redraws=redraws, line=line):
                    code, printed, _ = run_line(f"{REDRAWN}?redraws={redraws}", line)
                    self.assertEqual(code, 0, printed)
                    self.assertIn(f"{line.split(' ')[0]}: pass", printed)

    def test_a_submenu_that_comes_back_open_fails(self):
        for redraws in ("whole", "content"):
            with self.subTest(redraws):
                code, printed, _ = run_line(
                    f"{REDRAWN}?redraws={redraws}&keeps",
                    "vault.submenu-close | submenu",
                )
                self.assertEqual(code, 1, printed)
                self.assertIn("vault.submenu-close: fail", printed)
                self.assertIn(
                    'button#file-share "Share": closing its menu leaves this submenu open',
                    printed,
                )

    def test_a_submenu_left_open_outside_its_menu_fails_though_its_button_moved(self):
        with tempfile.TemporaryDirectory() as out:
            page = pathlib.Path(out, "portal.html")
            page.write_text(PORTAL)
            code, printed, _ = run_line(page, "vault.submenu-close | submenu")
        self.assertEqual(code, 1, printed)
        self.assertIn("closing its menu leaves this submenu open", printed)

    def test_a_menu_another_one_takes_away_leaves_the_check_not_judged(self):
        code, printed, _ = run_line(
            f"{REDRAWN}?once=other",
            EXPANDED_LINE,
        )
        self.assertEqual(code, 0, printed)
        self.assertIn("vault.expanded-state: not judged", printed)
        self.assertIn(
            '? [expanded] button#edit-trigger "Edit": another menu took it off the page',
            printed,
        )

    def test_a_trigger_lost_as_its_menu_opens_leaves_the_open_state_not_judged(self):
        code, printed, _ = run_line(
            f"{REDRAWN}?redraws=whole&unnamed&renames&bare",
            EXPANDED_LINE,
        )
        self.assertEqual(code, 1, printed)
        self.assertIn("shut, it reads aria-expanded None", printed)
        self.assertIn("opening its menu took it off the page", printed)
        self.assertNotIn("open, it reads", printed)

    def test_a_menu_that_does_not_come_back_is_not_judged_and_the_next_one_is(self):
        for once, said in (
            ("trigger", 'button#file-trigger "File" is no longer on the page'),
            ("menu", 'button#file-trigger "File" does not open again once shut'),
            ("never", 'button#file-trigger "File" does not shut'),
            (
                "submenu",
                'button#file-share "Share" is not there when its menu opens again',
            ),
        ):
            with self.subTest(once):
                code, printed, _ = run_line(
                    f"{REDRAWN}?redraws=whole&once={once}",
                    "vault.submenu-close | submenu",
                )
                self.assertEqual(code, 1, printed)
                self.assertIn(
                    f'? [submenu] button#file-trigger "File": {said}',
                    printed,
                )
                self.assertIn(
                    'button#edit-share "Share": closing its menu leaves this submenu open',
                    printed,
                )


def undisclosed(*shown):
    return [
        (button, f"shows and hides {panel} with no aria-expanded")
        for button, panel in shown
    ]


class ASecondClickThatEmpties(PageRun, unittest.TestCase):  # #889
    page = FIXTURES / "second-click-empties.html"
    records = ("vault.expanded-state",)

    def test_each_panel_whose_place_is_left_empty_is_a_miss(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [(m["where"], m["what"]) for m in f["misses"]],
            undisclosed(
                ('button "Guides"', 'div#plain "Every guide"'),
                ('button "Library"', 'div#current "Every book"'),
                ('button "Opening hours"', 'div#announced "Nine to five"'),
                ('button#make "Contact"', 'div "Write to us"'),
                ('button#all "Show all moves"', 'li "Row"'),
                ('button#more "Show more stretches"', 'li "Chin tuck"'),
            ),
        )
        self.assertEqual(f["review"], [])


class ASecondClickThatRefills(PageRun, unittest.TestCase):  # #889
    page = FIXTURES / "second-click-refills.html"
    records = ("vault.expanded-state",)

    def test_the_same_text_passes_and_different_text_goes_to_review(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(self.code, 0, self.printed)
        self.assertEqual(f["answer"], "pass")
        self.assertEqual(
            [(r["where"], r["what"]) for r in f["review"]],
            [
                (
                    'button#next "Next tip"',
                    'a second click puts p "Tip three" where p "Tip two" was: '
                    "see whether it shows and hides a panel, which needs aria-expanded",
                )
            ],
        )


class AButtonWithNoFormToSubmit(PageRun, unittest.TestCase):  # #934
    page = FIXTURES / "submits-nothing.html"
    records = ("vault.expanded-state",)

    def test_only_a_button_that_submits_or_leaves_is_passed_over(self):
        f = self.found["vault.expanded-state"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [(m["where"], m["what"]) for m in f["misses"]],
            undisclosed(
                ('button "More"', 'div#untyped "Every guide"'),
                ('button "Hours"', 'div#typed "Nine to five"'),
                ('button "Sizes"', 'div#inside "Small and large"'),
            ),
        )


class AToastItsPageLeaves(unittest.TestCase):  # #934
    def test_it_goes_too_soon_and_the_next_button_is_still_judged(self):
        code, printed, _ = run_line(
            FIXTURES / "toast-leaves.html",
            "vault.status-no-focus | toast | part toast; stays ms >= 4000",
        )
        self.assertEqual(code, 1, printed)
        self.assertEqual(
            re.findall(r"- \[toast\] (.+)", printed),
            [
                'div#paid "Order placed Stay here": it holds an action, '
                "yet goes within 4000 ms, before it is dismissed",
                'div#saved "Saved": it moves focus from button#save "Save" to div#saved "Saved"',
            ],
        )


class ARowWhoseLinkIsNotItsAction(PageRun, unittest.TestCase):  # #899
    page = FIXTURES / "whole-other-rows.html"
    records = ("vault.whole-target",)

    def test_no_row_is_judged_and_the_page_is_no_match(self):
        f = self.found["vault.whole-target"]
        self.assertEqual((f["answer"], f["misses"]), ("no match", []))
        self.assertEqual(self.code, 0, self.printed)


class ARowASmoothScrollingPageHoldsBelowTheFold(PageRun, unittest.TestCase):  # #903
    page = FIXTURES / "whole-smooth-scroll.html"
    records = ("vault.whole-target",)

    def test_a_link_that_fills_its_row_passes_and_one_on_part_of_it_fails(self):
        f = self.found["vault.whole-target"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual([m["where"].split()[0] for m in f["misses"]], ["li#part"])


class ARowWhoseControlIsItsAction(PageRun, unittest.TestCase):  # #899
    page = FIXTURES / "whole-action-rows.html"
    records = ("vault.whole-target",)

    def test_each_row_whose_control_is_only_part_of_it_fails(self):
        f = self.found["vault.whole-target"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [
                (m["where"].split()[0], m["what"].split(": not at ")[0])
                for m in f["misses"]
            ],
            [
                (f"li#{row}", f"only part of it reaches {control}")
                for row, control in (
                    ("label", 'a "Pay rent"'),
                    ("black-border", 'a "Pay rent"'),
                    ("paragraph", 'a "Lisbon"'),
                    ("collection", 'a "Lisbon"'),
                    ("status-after", 'a "Pay rent"'),
                    ("tag-before", 'a "Pay rent"'),
                    ("flex", 'a "Pay"'),
                    ("floated-link", 'a "Pay"'),
                    ("checkbox", 'input "Pay rent"'),
                    ("button", 'button "Pay"'),
                    ("line-break", 'a "Pay rent"'),
                    ("block-between", 'a "Book"'),
                    ("heading-on-its-own-line", 'a "Lisbon"'),
                    ("kept-newline", 'a "Pay rent"'),
                    ("line-break-in-link", 'a "Pay rent"'),
                    ("line-break-in-tag", 'a "Pay rent"'),
                    ("inner-button", 'button "Pay"'),
                    ("other-item-hidden", 'a "Porto"'),
                    ("only-item", 'a "Porto"'),
                    ("number", 'a "Lisbon"'),
                )
            ]
            + [("span#chip", 'only part of it reaches a "Design"')],
        )


class AListLinkThatIsWhatItsItemIsFor(PageRun, unittest.TestCase):  # #918
    page = FIXTURES / "visited-article-links.html"
    records = ("vault.visited-links",)

    def test_each_one_with_no_visited_colour_fails(self):
        f = self.found["vault.visited-links"]
        self.assertEqual(self.code, 1, self.printed)
        self.assertEqual(
            [(m["where"].split()[0], m["what"].split(": ")[-1]) for m in f["misses"]],
            [
                (f"a#{link}", "once visited it looks as it did")
                for link in (
                    "alone",
                    "text-after",
                    "date-before",
                    "number-before",
                    "half",
                    "time-before",
                    "line-after",
                    "line-before",
                    "in-strong",
                    "inline-block",
                    "floated",
                    "same-address",
                )
            ],
        )


class AListLinkThatIsAPhraseOfASentence(PageRun, unittest.TestCase):  # #918
    page = FIXTURES / "visited-in-sentences.html"
    records = ("vault.visited-links",)

    def test_none_is_judged_and_the_page_is_no_match(self):
        f = self.found["vault.visited-links"]
        self.assertEqual((f["answer"], f["misses"]), ("no match", []))
        self.assertEqual(self.code, 0, self.printed)


DRAWN = FIXTURES / "drawn-states.html"
SCRIPTED = FIXTURES / "drawn-script.html"


def missed(finding, field="misses"):
    ids = {}
    for m in finding[field]:
        ident = re.search(r"#([\w-]+)", str(m["where"]))
        ids.setdefault(ident[1] if ident else str(m["where"]), []).append(m["what"])
    return ids


class AStateDrawnOffTheControlsOwnStyle(PageRun, unittest.TestCase):  # #806
    page = DRAWN
    records = ("vault.control-states", "vault.editable-cue", "vault.toggle-state")

    def test_only_the_dead_and_the_alike_states_fail(self):
        self.assertEqual(self.code, 1)
        got = missed(self.found["vault.control-states"])
        dead = ["its hover, press state looks as its rest state"]
        alike = ["its press, as hover state looks as its rest state"]
        self.assertEqual(
            got,
            {
                "dead": dead,
                "dead-idle": dead,
                "dead-slow": dead,
                "dead-row": dead,
                "dead-tip": dead,
                "dead-layer": dead,
                "disabled-dead": ["its disabled look is its live look"],
                "hover-late": alike,
                "press-as-hover": alike,
            },
        )

    def test_a_control_off_screen_is_not_judged(self):
        got = missed(self.found["vault.control-states"], "unjudged")
        self.assertEqual(list(got), ["disabled-off"])
        self.assertIn("sits off the screen", got["disabled-off"][0])

    def test_an_editable_value_cued_on_a_pseudo_element_passes(self):
        f = self.found["vault.editable-cue"]
        self.assertEqual(f["answer"], "pass", f)

    def test_a_toggle_passes_on_a_drawn_mark_and_fails_on_colour_alone(self):
        got = missed(self.found["vault.toggle-state"])
        said = ["its on and off states differ only in colour"]
        colour = ("before", "child", "oklch", "spin")
        self.assertEqual(got, {f"colour-{name}": said for name in colour})


class AControlAScriptMoves(PageRun, unittest.TestCase):  # #806
    page = SCRIPTED
    records = ("vault.control-states",)

    def test_it_is_not_judged_on_its_screenshots(self):
        got = missed(self.found["vault.control-states"], "unjudged")
        self.assertEqual(list(got), ["dead-script"])
        self.assertIn("it moves by itself", got["dead-script"][0])


class TheUnderlinedLinks(unittest.TestCase):
    def test_an_underline_stands_clear_where_it_marks_alone_and_never_fades_960(self):
        looks = {
            "dull": "color: #222; text-decoration-color: #ccc",
            "apart": "color: #ff8080; text-decoration-color: #ddd",
            "near": "color: #1d4ed8; text-decoration-color: #ccc",
            "gone": "",
            "fade": "",
            "grow": "color: #222; text-decoration-color: #888",
            "plain": "text-decoration: none",
            "dims": "",
            "filled": "background: #eee; text-decoration-color: #ccc",
            "drawn": "",
        }
        hover = {
            "gone": "text-decoration: none",
            "fade": "text-decoration-color: #999",
            "dims": "opacity: .4",
            "drawn": "text-decoration: none; box-shadow: inset 0 -1px 0",
            "grow": "text-decoration-color: #222; transition: text-decoration-color .2s",
        }
        folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        page, lines = folder / "a.html", folder / "one.table"
        page.write_text(
            "<!doctype html><title>a</title><style>body { color: #222 } a { color: #222 }"
            + "".join(f".{k} {{ {css} }}" for k, css in looks.items())
            + "".join(f".{k}:hover {{ {css} }}" for k, css in hover.items())
            + "</style>"
            + "".join(f'<p>See <a class="{k}" href="#x">{k}</a> now</p>' for k in looks)
            + '<nav><p>See <a class="dull" href="#x">menu</a> now</p></nav>'
        )
        lines.write_text(table_for({"vault.link-underline-colour"}))
        done = child.run(command(page, folder, "--table", lines), timeout=CLI_TIMEOUT_S)
        (found,) = json.loads((folder / "state.json").read_text())["findings"]
        self.assertEqual(
            [(m["where"], m["what"].split(",")[0]) for m in found["misses"]],
            [
                ('a "dull"', "its underline is 1.61:1 on its ground"),
                ('a "near"', "its underline is 1.61:1 on its ground"),
                ('a "gone"', "hover takes its underline away"),
                ('a "fade"', "hover fades its underline from 15.91:1 to 2.85:1"),
                ('a "dims"', "hover fades its underline from 15.91:1 to 2.41:1"),
            ],
            done.stdout + done.stderr,
        )
        self.assertEqual(
            [(m["where"], m["what"]) for m in found["unjudged"]],
            [
                (
                    'a "drawn"',
                    "on hover, a gradient, a shadow or a pseudo-element may draw its line",
                )
            ],
        )


class TheTableForm(unittest.TestCase):
    def test_each_value_is_read_into_its_kind(self):
        (line,) = state.parse(
            "vault.a | pinch | part zoomable; zoom ratio >= 1.05; drift px <= 8"
        )
        self.assertEqual(line.value, {"part": "zoomable", "zoom": 1.05, "px": 8.0})
        (line,) = state.parse(
            "vault.a | suggest | type a; axe aria-required-attr aria-valid-attr-value"
        )
        self.assertEqual(
            line.value,
            {"text": "a", "rules": ("aria-required-attr", "aria-valid-attr-value")},
        )
        (line,) = state.parse("vault.a | default | not Cancel, not now")
        self.assertEqual(line.value, {"words": ["cancel", "not now"]})

    def test_a_malformed_line_is_refused(self):
        for text, why in (
            ("vault.a", "want ID | CHECK [| VALUE]"),
            ("vault.a | persist", "persist wants a value like"),
            ("vault.a | persist | stays ms > 3000", "persist wants a value like"),
            ("# only a comment", "the table has no lines"),
        ):
            with self.subTest(text):
                with self.assertRaisesRegex(state.TableError, re.escape(why)):
                    state.parse(text)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
