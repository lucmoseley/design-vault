import concurrent.futures
import json
import os
import sys
import tempfile
import time
import unittest
from unittest import mock

from PIL import Image

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "parts-map.py"
)
sys.path.insert(0, os.path.dirname(SCRIPT))
import siblings  # noqa: E402

parts_map = siblings.load(os.path.dirname(SCRIPT), "parts-map.py")
FIXTURES = os.path.join(HERE, "fixtures", "parts")
RUNS = (
    "pill",
    "card",
    "clean",
    "links",
    "tall",
    "pane",
    "clickable",
    "routes",
    "strict-routes",
    "idle-listener",
    "ticking",
    "home-hash",
    "drawn-routes",
)
PARALLEL = 4  # guess, #863
REVIEWS_S = 1.5  # guess, #863
SCRATCH = tempfile.TemporaryDirectory()
DONE = {}


def setUpModule():
    with concurrent.futures.ThreadPoolExecutor(PARALLEL) as pool:
        DONE.update(zip(RUNS, pool.map(check, RUNS), strict=True))


def tearDownModule():
    SCRATCH.cleanup()


def check(name):
    out = os.path.join(SCRATCH.name, name)
    r = child.run(
        [
            sys.executable,
            SCRIPT,
            os.path.join(FIXTURES, f"{name}.html"),
            "--out",
            out,
        ],
        timeout=600,
    )
    found = None
    if os.path.exists(os.path.join(out, "parts.json")):
        with open(os.path.join(out, "parts.json"), encoding="utf8") as fh:
            found = json.load(fh)
    return r.returncode, r.stdout, r.stderr, found, out


def by_text(found):
    return {p["text"]: p for p in found["parts"]}


def faults(found):
    return [
        (f["subject"], f["detail"], f["at"])
        for f in found["answers"]["vault.one-target"]["faults"]
    ]


class StaticPill(unittest.TestCase):
    def setUp(self):
        self.code, self.out, self.err, self.found, self.dir = DONE["pill"]
        self.parts = by_text(self.found)

    def test_the_answers_file_keeps_its_keys_in_order(self):
        self.assertEqual(
            list(self.found),
            ["url", "run_at", "viewports", "unread_stylesheets", "answers", "parts"],
        )

    def test_one_tap_target_each_passes(self):
        self.assertEqual(self.code, 0, self.out + self.err)
        self.assertEqual(
            self.found["answers"]["vault.one-target"], {"answer": "pass", "faults": []}
        )

    def test_the_pill_is_listed_and_cannot_be_acted_on(self):
        pill = self.parts["Free breakfast"]
        self.assertFalse(pill["actable"])
        self.assertIn("draws its own box", pill["listed"])
        self.assertIsNone(pill["at"]["desktop"]["hit"])

    def test_the_button_beside_it_can_be_acted_on_with_its_rules(self):
        button = self.parts["Book a bed"]
        self.assertTrue(button["actable"])
        self.assertEqual(button["role"], "button")
        self.assertEqual(button["hover"], [".btn:hover"])
        self.assertEqual(button["focus"], [".btn:focus-visible"])
        self.assertEqual(button["at"]["phone"]["hit"], 100)

    def test_links_carry_their_href(self):
        self.assertTrue(self.parts["Rooms"]["href"].endswith("pill.html#rooms"))
        self.assertTrue(self.parts["Rooms"]["actable"])

    def test_each_reason_a_static_part_could_look_actable_lists_it(self):
        for text, why in (
            ("Open every day", "cursor: pointer"),
            ("Ten minutes from the beach", "underlined"),
            ("A small house by the sea", "a :hover rule selects it"),
            ("Our rooms", "a link's colour"),
            ("Quiet rooms", "draws its own box"),
        ):
            with self.subTest(text):
                self.assertEqual(self.parts[text]["listed"], [why])
                self.assertFalse(self.parts[text]["actable"])

    def test_a_cursor_only_inherited_lists_nothing(self):
        self.assertNotIn("every", self.parts)

    def test_a_disabled_control_cannot_be_acted_on(self):
        self.assertFalse(self.parts["Sold out"]["actable"])

    def test_a_click_the_page_adds_by_script_makes_a_part_actable(self):
        for text in (
            "Read more about the house",
            "See the garden",
            "Open the gallery",
            "See the bar",
            "Hold to hear",
        ):
            with self.subTest(text):
                self.assertTrue(self.parts[text]["actable"])
                self.assertEqual(self.parts[text]["role"], "click handler on p")

    def test_ids_follow_document_order(self):
        self.assertEqual(
            [p["id"] for p in self.found["parts"]], [f"p{i}" for i in range(1, 16)]
        )
        self.assertEqual(self.parts["Rooms"]["id"], "p1")

    def test_the_key_names_each_part_and_never_what_it_does(self):
        with open(os.path.join(self.dir, "key.txt"), encoding="utf8") as fh:
            lines = [ln for ln in fh.read().splitlines() if ln.startswith("p")]
        self.assertEqual(len(lines), 15)
        self.assertTrue(lines[2].startswith('p3  "Book a bed"  desktop at'))
        for line in lines:
            self.assertNotRegex(line, r"button|link|actable|click|static|role")
        for width in ("desktop", "phone"):
            self.assertTrue(
                os.path.getsize(os.path.join(self.dir, f"key-{width}.png")) > 0
            )


class NestedCard(unittest.TestCase):
    def setUp(self):
        self.code, self.out, self.err, self.found, _ = DONE["card"]

    def test_162_two_actions_on_one_tap_target_fail(self):
        self.assertEqual(self.code, 1, self.out + self.err)
        self.assertEqual(self.found["answers"]["vault.one-target"]["answer"], "fail")
        self.assertEqual(
            faults(self.found),
            [
                (
                    'p2 (button, "Compare")',
                    'is nested inside p1 (link, "Hostel A From €18 a night Compare")',
                    ["desktop", "phone"],
                ),
                (
                    'p4 (button, "Save")',
                    'sits inside the click area of p3 (link, "Hostel B")',
                    ["desktop", "phone"],
                ),
                (
                    'p6 (button, "Share")',
                    'sits inside the click area of p5 (link, "Hostel C")',
                    ["desktop", "phone"],
                ),
            ],
        )
        self.assertIn('p4 (button, "Save") sits inside the click area of p3', self.out)

    def test_nesting_and_click_area_are_kept_apart(self):
        parts = by_text(self.found)
        self.assertEqual(parts["Compare"]["at"]["desktop"]["inside"], "p1")
        self.assertIsNone(parts["Save"]["at"]["desktop"]["inside"])
        self.assertEqual(parts["Save"]["at"]["desktop"]["enclosed_by"], "p3")

    def test_a_part_taking_clicks_off_another_is_named_with_its_share(self):
        card = by_text(self.found)["Hostel A From €18 a night Compare"]["at"]["desktop"]
        self.assertEqual(card["taken_by"], ["p2"])
        self.assertLess(card["hit"], 100)


class Clean(unittest.TestCase):
    def setUp(self):
        self.code, self.out, self.err, self.found, _ = DONE["clean"]
        self.parts = by_text(self.found)

    def test_a_button_grown_for_a_coarse_pointer_is_measured_grown_at_phone_width(self):
        close = self.parts["×"]["at"]
        self.assertEqual(
            (close["desktop"]["box"][2:], close["phone"]["box"][2:]),
            ([20, 20], [44, 44]),
        )

    def test_one_action_per_target_passes_with_no_faults(self):
        self.assertEqual(self.code, 0, self.out + self.err)
        self.assertEqual(self.found["answers"]["vault.one-target"]["answer"], "pass")

    def test_a_reset_rule_on_every_elements_hover_leaves_its_sheet_read(self):
        self.assertEqual(self.found["unread_stylesheets"], [])

    def test_a_listener_delegating_the_whole_page_makes_nothing_actable(self):
        self.assertTrue(
            all(not p["role"].startswith("click handler") for p in self.found["parts"])
        )

    def test_a_checkbox_in_its_label_and_a_summary_are_one_target_each(self):
        box = self.parts["Send me news"]
        self.assertEqual(box["role"], "checkbox")
        self.assertIsNone(box["at"]["desktop"]["enclosed_by"])
        self.assertTrue(self.parts["Opening hours"]["actable"])

    def test_a_field_is_named_by_its_label(self):
        self.assertEqual(self.parts["Email"]["role"], "textbox")

    def test_two_buttons_side_by_side_are_not_one_inside_the_other(self):
        for text in ("−", "+"):
            with self.subTest(text):
                self.assertEqual(self.parts[text]["at"]["desktop"]["hit"], 100)
                self.assertIsNone(self.parts[text]["at"]["desktop"]["enclosed_by"])

    def test_a_static_box_is_listed_and_fails_nothing(self):
        self.assertEqual(
            self.parts["Breakfast is included."]["listed"], ["draws its own box"]
        )
        self.assertEqual(len(self.found["parts"]), 12)


class DelegatingPane(unittest.TestCase):
    def test_864_a_pane_that_hands_its_clicks_to_its_buttons_is_no_tap_target(self):
        code, out, err, found, _ = DONE["pane"]
        self.assertEqual(code, 0, out + err)
        self.assertEqual(
            found["answers"]["vault.one-target"], {"answer": "pass", "faults": []}
        )
        self.assertEqual(
            [(p["text"], p["actable"]) for p in found["parts"]],
            [("Today's moves", True), ("Why this form", True), ("Next move", True)],
        )
        for part in found["parts"]:
            for name in ("desktop", "phone"):
                with self.subTest(part["text"], width=name):
                    self.assertIsNone(part["at"][name]["inside"])


class ClickableCard(unittest.TestCase):
    def setUp(self):
        self.code, self.out, self.err, self.found, _ = DONE["clickable"]

    def test_864_a_button_in_a_card_with_a_click_and_a_pointer_cursor_fails(self):
        self.assertEqual(self.code, 1, self.out + self.err)
        self.assertEqual(
            faults(self.found),
            [
                (
                    'p3 (button, "Save")',
                    'is nested inside p2 (click handler on div, "Hostel A From €18 a night Save")',
                    ["desktop", "phone"],
                ),
                (
                    'p5 (button, "Share")',
                    'is nested inside p4 (click handler on div, "Hostel B Share")',
                    ["desktop", "phone"],
                ),
            ],
        )

    def test_864_an_image_cursor_falling_back_to_pointer_counts_as_one(self):
        self.assertEqual(
            by_text(self.found)["Open every day"]["listed"], ["cursor: pointer"]
        )


class DeadLinks(unittest.TestCase):
    def setUp(self):
        self.code, self.out, self.err, self.found, _ = DONE["links"]
        self.parts = by_text(self.found)

    def test_a_link_to_hash_alone_or_to_a_missing_id_is_dead(self):
        for text, target in (
            ("Book a bed", "#"),
            ("Destinations", "#destinations"),
            ("Late rooms", "#late"),
        ):
            with self.subTest(text):
                self.assertEqual(self.parts[text]["dead"], target)
                self.assertTrue(self.parts[text]["actable"])

    def test_a_link_to_an_id_a_name_top_its_own_click_quoted_words_or_another_page_is_not(
        self,
    ):
        for text in (
            "Rooms",
            "Old anchor",
            "Summer",
            "Back to top",
            "Menu",
            "Quoted",
            "Elsewhere",
        ):
            with self.subTest(text):
                self.assertIsNone(self.parts[text]["dead"])

    def test_dead_links_are_printed_and_leave_one_target_passing(self):
        self.assertEqual(self.code, 0, self.out + self.err)
        self.assertRegex(
            self.out,
            r'(?m)^  p\d+ \("Destinations"\) goes to #destinations, which nothing on the page carries$',
        )
        self.assertRegex(self.out, r'(?m)^  p\d+ \("Book a bed"\) goes to # alone$')


class FollowedLinks(unittest.TestCase):  # #863
    def dead(self, name):
        code, out, err, found, _ = DONE[name]
        self.assertEqual(code, 0, out + err)
        return {p["text"]: p["dead"] for p in found["parts"] if p["role"] == "link"}

    def test_no_link_of_a_page_routed_by_fragment_is_dead(self):
        self.assertEqual(
            self.dead("routes"),
            dict.fromkeys(["Today", "Home", "Food", "Training", "Gone"]),
        )

    def test_a_link_to_a_fragment_the_router_ignores_is_dead(self):
        self.assertEqual(
            self.dead("strict-routes"),
            {
                "Old": None,
                "Rooms": None,
                "Gone": "#gone",
                "Prices": None,
                "Rates": None,
            },
        )

    def test_a_listener_that_routes_nothing_saves_no_link(self):
        self.assertEqual(
            self.dead("idle-listener"), {"Rooms": "#rooms", "Prices": "#prices"}
        )

    def test_content_that_changes_by_itself_saves_no_link(self):
        self.assertEqual(
            self.dead("ticking"),
            {
                "Rooms": "#rooms",
                "Prices": "#prices",
                "Bar": "#bar",
                "Beach": "#beach",
                "Garden": "#garden",
            },
        )

    def test_the_default_link_beside_routes_whose_ids_exist_is_not_dead(self):
        self.assertEqual(
            self.dead("home-hash"), dict.fromkeys(["Home", "Rooms", "Prices"])
        )

    def test_a_route_seen_only_in_what_is_drawn_is_not_dead(self):
        self.assertEqual(
            self.dead("drawn-routes"),
            dict.fromkeys(["Slide", "Fold", "Frame", "Image", "Canvas", "Icon"])
            | {"Gone": "#gone"},
        )


class Twins(unittest.TestCase):  # #863
    def test_a_difference_gone_at_the_next_look_is_no_change(self):
        for seen, changed in (
            ([{"/P1"}, set()], False),
            ([{"/P1"}, {"/P1"}, set()], True),
        ):
            looks = iter([set(), set(), *seen])
            with (
                self.subTest(changed),
                mock.patch.object(
                    parts_map.Twins, "_difference", lambda _, looks=looks: next(looks)
                ),
            ):
                twins = parts_map.Twins((mock.Mock(), set()), (mock.Mock(), set()))
                self.assertIs(twins.follow("#rooms"), changed)


class ServedLoads(unittest.TestCase):  # #863
    def map(self, name, out):
        loads = []

        class Handler(localhost.QuietFiles):
            def do_GET(self):  # noqa: N802
                if self.path == f"/{name}.html":
                    loads.append(self.path)
                answers = {"/reviews": "Four new reviews", "/loads": str(len(loads))}
                if self.path not in answers:
                    super().do_GET()
                    return
                if self.path == "/reviews":
                    time.sleep(REVIEWS_S)
                body = answers[self.path].encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        with localhost.served(Handler, FIXTURES) as host:
            r = child.run(
                [sys.executable, SCRIPT, f"{host}/{name}.html", "--out", out],
                timeout=600,
            )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(out, "parts.json"), encoding="utf8") as fh:
            parts = json.load(fh)["parts"]
        dead = {p["text"]: p["dead"] for p in parts if p["role"] == "link"}
        return dead, len(loads)

    def test_a_page_with_no_suspect_link_is_not_loaded_again(self):
        with tempfile.TemporaryDirectory() as out:
            _, loads = self.map("tall", out)
        self.assertEqual(loads, 2)

    def test_late_content_saves_no_link_but_a_slow_route_s_and_the_key_is_drawn_first(
        self,
    ):
        with tempfile.TemporaryDirectory() as out:
            dead, _ = self.map("late", out)
            colours = set()
            for width in ("desktop", "phone"):
                with Image.open(os.path.join(out, f"key-{width}.png")) as png:
                    colours |= {c for _, c in png.convert("RGB").getcolors(1 << 24)}
        self.assertEqual(
            dead, {"Rooms": "#rooms", "Prices": "#prices", "More reviews": None}
        )
        self.assertNotIn((0, 200, 83), colours)


class Tall(unittest.TestCase):
    FILLS = {
        "Rooms": (255, 128, 128),
        "Prices": (128, 255, 128),
        "Contact": (128, 128, 255),
    }

    def test_860_each_outline_in_the_key_sits_over_its_own_link(self):
        _, stdout, stderr, found, out = DONE["tall"]
        self.assertIsNotNone(found, stdout + stderr)
        parts = by_text(found)
        for name, tall in (("desktop", 20), ("phone", 60)):
            with Image.open(os.path.join(out, f"key-{name}.png")) as png:
                key = png.convert("RGB")
            for text, fill in self.FILLS.items():
                with self.subTest(name, link=text):
                    x, y, w, h = parts[text]["at"][name]["box"]
                    self.assertEqual(h, tall)
                    column = [key.getpixel((x + w // 2, n)) for n in range(key.height)]
                    drawn = [n for n, pixel in enumerate(column) if pixel == fill]
                    self.assertEqual((drawn[0], drawn[-1]), (y, y + h - 1))


class Usage(unittest.TestCase):
    def test_an_earlier_runs_files_are_gone_when_a_load_fails(self):
        out = os.path.join(SCRATCH.name, "stale")
        os.makedirs(out)
        stale = ("parts.json", "key.txt", "key-desktop.png", "key-phone.png")
        for name in stale:
            with open(os.path.join(out, name), "w") as fh:
                fh.write("old")
        r = child.run(
            [
                sys.executable,
                SCRIPT,
                "http://127.0.0.1:9/",
                "--out",
                out,
                "--timeout",
                "5000",
            ],
            timeout=120,
        )
        self.assertIn(r.returncode, (4, 5), r.stdout + r.stderr)
        self.assertIn("the browser could not load http://127.0.0.1:9/", r.stderr)
        self.assertEqual([n for n in stale if os.path.exists(os.path.join(out, n))], [])

    def test_no_out_is_a_usage_error(self):
        r = child.run(
            [sys.executable, SCRIPT, os.path.join(FIXTURES, "clean.html")],
            timeout=60,
        )
        self.assertEqual(r.returncode, 2)
        self.assertIn("the following arguments are required: --out", r.stderr)


if __name__ == "__main__":
    child.main()
