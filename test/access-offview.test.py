import os
import sys
import unittest

from playwright.sync_api import sync_playwright

SCRIPTS = os.path.join(
    os.path.dirname(__file__), "..", "plugin", "skills", "design-round", "scripts"
)
sys.path.insert(0, os.path.dirname(__file__))
import child  # noqa: E402

sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

offview = siblings.load(SCRIPTS, "access-offview.py")
prelude = siblings.load(SCRIPTS, "access-page.py")

PAGE = """<!doctype html><style>
#box { width: 200px; height: 50px; overflow: auto; white-space: nowrap; }
span { display: inline-block; width: 150px; }
</style><div id="box"><span>a</span><span>b</span><span>c</span><span>d</span></div>"""
REGISTER = "() => { window.__list = [...document.querySelectorAll('span')].map((el) => ({ el })); }"
LEFT = "() => document.getElementById('box').scrollLeft"
SHIFT = (
    "() => { %s return shiftOf([document.getElementById('box')]); }" % offview.SHIFT_JS
)


class Stops(unittest.TestCase):
    def setUp(self):
        self.play = sync_playwright().start()
        self.addCleanup(self.play.stop)
        browser = self.play.chromium.launch()
        self.addCleanup(browser.close)
        self.page = browser.new_page()
        self.page.set_content(PAGE)
        self.page.evaluate("() => { document.getElementById('box').scrollLeft = 10; }")
        self.page.evaluate(REGISTER)

    def test_every_item_is_judged_and_the_page_put_back(self):
        read, judged, moved, shifts = set(), [], [], []
        for stop in offview.stops(self.page, "__list", [[0, 1], [2, 3]], read):
            first, second = stop.to_read
            self.assertLessEqual(set(first), {0, 1})
            self.assertLessEqual(set(second), {2, 3})
            judged += first + second
            read.update(first + second)
            moved.append(stop.moved)
            shifts.append(self.page.evaluate(prelude.labelled_js(SHIFT))[0])
        self.assertEqual(set(judged), {0, 1, 2, 3})
        self.assertEqual((moved[0], moved[-1]), (False, True))
        self.assertGreater(shifts[-1], 0)
        self.assertEqual(self.page.evaluate(LEFT), 10)
        self.assertEqual(self.page.evaluate(prelude.labelled_js(SHIFT)), [0, 0])


class Unreached(unittest.TestCase):
    def test_tells_a_group_never_read_from_one_read_in_part(self):
        groups = {0: "a", 1: "a", 2: "b", 3: "c"}
        self.assertEqual(
            offview.unreached(groups, {0, 3}),
            {"a": offview.PARTLY_REACHED, "b": offview.UNREACHED},
        )


if __name__ == "__main__":
    child.main()
