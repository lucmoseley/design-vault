import contextlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

page_reading = siblings.load(SCRIPTS, "page-reading.py")
runner = siblings.load(SCRIPTS, "runner.py")
STACK = contextlib.ExitStack()
BROWSER = None


def setUpModule():
    global BROWSER
    BROWSER = STACK.enter_context(runner.chromium())


def tearDownModule():
    STACK.close()


def read(html, helpers, expression):
    page = BROWSER.new_page()
    try:
        page.set_content(html)
        return page.evaluate(f"() => {{ {helpers}\n return {expression}; }}")
    finally:
        page.close()


def each(call):
    return f"[...document.querySelectorAll('i')].map((el) => {call})"


class Naming(unittest.TestCase):
    def test_1000_an_element_is_named_by_id_else_by_place(self):
        html = (
            '<main><p><i id="a">x</i></p><p><i class="b c d">y</i><i>z</i></p></main>'
        )
        self.assertEqual(
            read(html, page_reading.LABEL_JS, each("label(el)")),
            [
                "i#a",
                "main > p:nth-of-type(2) > i.b.c:nth-of-type(1)",
                "main > p:nth-of-type(2) > i:nth-of-type(2)",
            ],
        )


class Drawn(unittest.TestCase):
    def test_1000_laid_out_is_visible_with_a_box(self):
        html = (
            "<i>x</i><i style='display:none'>x</i><i style='visibility:hidden'>x</i>"
            "<i style='opacity:0'>x</i><i></i>"
        )
        self.assertEqual(
            read(html, page_reading.LAID_OUT_JS, each("laidOut(el)")),
            [True, False, False, False, False],
        )

    def test_1000_clipped_to_nothing_is_clipped_away(self):
        html = (
            "<i>x</i><i style='position:absolute;clip:rect(0,0,0,0)'>x</i>"
            "<div style='overflow:hidden;width:0;height:0'><i>x</i></div>"
        )
        self.assertEqual(
            read(
                html,
                page_reading.CLIP_JS + "const clips = clipTests({ flatHides: false });",
                each("clips.clippedAway(el)"),
            ),
            [False, True, True],
        )


class Paths(unittest.TestCase):
    def test_1000_a_path_counts_children_from_the_root(self):
        self.assertEqual(
            read(
                "<p></p><p><i>x</i></p>", page_reading.CHILD_PATH_JS, each("pathOf(el)")
            ),
            [[1, 1, 0]],
        )


if __name__ == "__main__":
    child.main()
