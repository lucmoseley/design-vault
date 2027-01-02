import base64
import concurrent.futures
import hashlib
import json
import os
import sys
import tempfile
import threading
import time
import unittest

from PIL import Image

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402

SCRIPT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "parts-map.py"
)
FIXTURES = os.path.join(HERE, "fixtures", "parts")
RUNS = (
    "drawn-routes",
    "cut-routes",
    "pill",
    "card",
    "clean",
    "links",
    "pane",
    "clickable",
    "routes",
    "strict-routes",
    "ticking",
    "home-hash",
    "landing",
    "turning-tabs",
    "sixth-route",
    "details-closed",
    "details-open",
    "details-nested",
    "details-opening",
    "details-refuses",
    "details-route",
    "delegated-table",
    "delegated-pane",
    "delegated-tests",
    "delegated-menu",
    "delegated-above",
    "delegated-leaves",
    "delegated-reads",
    "delegated-logger",
    "delegated-within",
    "delegated-back",
    "delegated-redrawn",
    "delegated-guard",
    "delegated-guard-buttons",
    "delegated-guard-nested",
    "delegated-guard-once",
    "delegated-guard-moves",
    "delegated-guard-em",
    "delegated-guard-child",
    "delegated-guard-select",
    "delegated-guard-removes",
    "delegated-guard-compares",
    "delegated-guard-redraws",
    "delegated-guard-redraws-row",
    "delegated-guard-sections",
    "delegated-guard-panel",
    "delegated-guard-clears",
    "delegated-guard-appends",
    "delegated-two-listeners",
    "widget-roles",
    "tree",
    "tree-buttons",
    "nested-focus",
    "scroll-region",
    "busy-routes",
)
SERVED = ("held", "late", "tall", "idle-listener", "delegated-guard-socket")
PARALLEL = 4  # guess, #863
REVIEWS_S = 3  # guess, #863
SLOW_PAGE_S = 7  # guess, #863
SCRATCH = tempfile.TemporaryDirectory()
DONE = child.Fetched(
    lambda name: check_served(name) if name in SERVED else check(name),
    (*SERVED, *RUNS),
)
LOADS = {}
SENT = {}
TEXT_OPCODE = 0x1


def setUpModule():
    with concurrent.futures.ThreadPoolExecutor(PARALLEL) as pool:
        ahead, runs = child.wanted(SERVED), child.wanted(RUNS)
        served = pool.map(check_served, ahead)
        read = pool.map(check, runs)
        DONE.update(zip(ahead, served, strict=True))
        DONE.update(zip(runs, read, strict=True))


def tearDownModule():
    SCRATCH.cleanup()


def check(name, folder=FIXTURES):
    out = os.path.join(SCRATCH.name, name)
    r = child.run(
        [
            sys.executable,
            SCRIPT,
            f"{folder}/{name}.html",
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


def check_served(name):
    loads, sent, over = [], [], threading.Event()

    class Handler(localhost.QuietFiles):
        def do_GET(self):  # noqa: N802
            if self.path == f"/{name}.html":
                loads.append(self.path)
            if self.path == "/socket":
                self.socket()
            elif self.path == "/reviews":
                time.sleep(REVIEWS_S)
                self.answer(b"Four new reviews")
            elif self.path == "/loads":
                self.answer(str(len(loads)).encode())
            elif self.path == "/hold":
                over.wait()
                self.answer(b"")
            elif self.path == "/slow-page":
                self.answer(
                    b"<!doctype html><title>slow</title>", b"<p>Moved here.</p>"
                )
            else:
                super().do_GET()

        def socket(self):
            # The handshake: https://www.rfc-editor.org/rfc/rfc6455#section-4.2.2
            key = self.headers["Sec-WebSocket-Key"]
            accept = hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()
            ).digest()
            self.protocol_version = "HTTP/1.1"
            self.send_response(101)
            self.send_header("Upgrade", "websocket")
            self.send_header("Connection", "Upgrade")
            self.send_header("Sec-WebSocket-Accept", base64.b64encode(accept).decode())
            self.end_headers()
            self.close_connection = True
            # A short masked frame: https://www.rfc-editor.org/rfc/rfc6455#section-5.2
            while len(head := self.rfile.read(2)) == 2:
                size = head[1] & 0x7F
                self.rfile.read(4 + size)
                if head[0] & 0x0F == TEXT_OPCODE:
                    sent.append(size)

        def answer(self, first, late=b""):
            self.send_response(200)
            self.send_header("Content-Length", str(len(first + late)))
            self.end_headers()
            self.wfile.write(first)
            if late:
                over.wait(SLOW_PAGE_S)
                self.wfile.write(late)

    with localhost.served(Handler, FIXTURES) as host:
        done = check(name, host)
        over.set()
    LOADS[name] = len(loads)
    SENT[name] = set(sent)
    return done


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
            [
                "url",
                "run_at",
                "viewports",
                "unread_stylesheets",
                "unopened",
                "text_not_judged",
                "answers",
                "parts",
            ],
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


class Delegated(unittest.TestCase):  # #925
    def actable(self, name):
        code, out, err, found, _ = DONE[name]
        self.assertEqual(code, 0, out + err)
        return {p["text"]: p["actable"] for p in found["parts"]}

    def test_a_button_in_a_row_a_table_s_listener_acts_on_fails(self):
        code, out, err, found, _ = DONE["delegated-table"]
        self.assertEqual(code, 1, out + err)
        self.assertEqual(
            faults(found),
            [
                (
                    'p3 (button, "Delete")',
                    'is nested inside p2 (click handler on tr, "Hostel A Delete")',
                    ["desktop", "phone"],
                )
            ],
        )

    def test_a_pane_s_rows_can_be_acted_on_and_its_boxes_cannot(self):
        self.assertEqual(
            self.actable("delegated-pane"),
            {
                "Hostel A": True,
                "Hostel B": True,
                "Add a hostel": True,
                "Breakfast is included.": False,
                "Open every day": False,
            },
        )

    def test_each_kind_of_test_a_handler_above_makes_counts(self):
        self.assertEqual(
            self.actable("delegated-tests"),
            dict.fromkeys(
                [
                    "Closest",
                    "Dataset",
                    "Class list",
                    "Matches",
                    "Get attribute",
                    "Has attribute",
                    "Async",
                    "Add a hostel",
                ],
                True,
            ),
        )

    def test_a_menu_an_outside_click_closes_is_no_part(self):
        self.assertEqual(
            self.actable("delegated-menu"), {"Rooms": True, "Book a bed": True}
        )

    def test_what_a_handler_matches_above_its_own_listener_is_not_acted_on(self):
        self.assertEqual(
            self.actable("delegated-above"),
            {"on the map": True, "Book a bed": True},
        )

    def test_a_child_a_listener_reads_wherever_the_click_is_is_no_part(self):
        self.assertEqual(
            self.actable("delegated-reads"),
            {"Hostel A Beach": True, "Add a hostel": True},
        )

    def test_reading_an_element_s_class_or_id_is_no_test_of_it(self):
        self.assertEqual(
            self.actable("delegated-logger"),
            {"Breakfast is included.": False, "Add a hostel": True},
        )

    def test_a_selector_reaching_into_a_row_makes_only_the_row_a_part(self):
        self.assertEqual(
            self.actable("delegated-within"),
            {"Hostel A Beach": True, "Add a hostel": True},
        )

    def test_a_handler_that_goes_back_leaves_the_map_whole(self):
        self.assertEqual(
            self.actable("delegated-back"),
            dict.fromkeys(["Back", "Earlier", "Hostel A", "Add a hostel"], True),
        )

    def test_rows_a_handler_draws_anew_are_still_found(self):
        self.assertEqual(
            self.actable("delegated-redrawn"),
            dict.fromkeys(["Hostel A", "Hostel B", "Add a hostel"], True),
        )

    def test_a_handler_that_navigates_leaves_the_map_whole_and_unclicked(self):
        self.assertEqual(
            self.actable("delegated-leaves"),
            dict.fromkeys(["Hostel A", "Hostel B", "Elsewhere", "Add a hostel"], True),
        )
        *_, out = DONE["delegated-leaves"]
        for width in ("desktop", "phone"):
            with Image.open(os.path.join(out, f"key-{width}.png")) as png:
                drawn = {c for _, c in png.convert("RGB").getcolors(1 << 24)}
            self.assertNotIn((0, 200, 83), drawn, width)

    def test_pointer_rows_behind_a_guard_on_their_list_are_parts(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard"),
            {"Hostel A": True, "Hostel B": True, "Add a hostel": True},
        )

    def test_a_button_in_a_row_behind_a_guard_fails(self):  # #1032
        code, out, err, found, _ = DONE["delegated-guard-buttons"]
        self.assertEqual(code, 1, out + err)
        self.assertEqual(
            [(subject, detail.split(" (")[0]) for subject, detail, _ in faults(found)],
            [
                ('p2 (button, "Delete")', "is nested inside p1"),
                ('p4 (button, "Delete")', "is nested inside p3"),
            ],
        )

    def test_rows_behind_two_guards_are_parts_and_neither_wrapper_is(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard-nested"),
            {"Hostel A": True, "Hostel B": True, "Add a hostel": True},
        )

    def test_a_handler_is_stopped_on_a_pointer_row_behind_a_guard(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard-once"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_a_row_a_handler_moves_keeps_its_path(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard-moves"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_what_is_in_a_row_its_handler_removes_is_still_found(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard-em"), {"Save": True, "Add a hostel": True}
        )

    def test_a_child_read_from_its_wrapper_is_no_part(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard-child"),
            {"Beach Hostel A": True, "Add a hostel": True},
        )

    def test_rows_a_handler_compares_with_each_other_stay_parts(self):  # #1032
        self.assertEqual(
            self.actable("delegated-guard-select"),
            {"Hostel A": True, "Hostel B": True, "Add a hostel": True},
        )

    def test_a_row_is_listed_and_not_the_child_read_before_it_is_removed(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-removes"),
            dict.fromkeys(["A Hostel", "B Hostel", "C Hostel", "Add a hostel"], True),
        )

    def test_guarded_rows_compared_with_each_other_are_parts(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-compares"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_guarded_rows_redrawn_under_a_new_entry_are_parts(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-redraws"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_rows_a_handler_redraws_and_then_reads_are_parts(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-redraws-row"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_compared_rows_each_in_a_section_are_parts(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-sections"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_a_panel_read_before_its_row_is_matched_is_no_part(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-panel"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_rows_a_handler_clears_are_all_found(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-clears"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_what_a_handler_draws_and_reads_strikes_nothing(self):  # #1053
        self.assertEqual(
            self.actable("delegated-guard-appends"),
            dict.fromkeys(["Hostel A", "Hostel B", "Hostel C", "Add a hostel"], True),
        )

    def test_a_second_listener_s_tests_are_judged_on_their_own(self):  # #1053
        self.assertEqual(
            self.actable("delegated-two-listeners"),
            {"Hostel A": True, "Hostel B": True},
        )

    def test_a_handler_that_runs_on_sends_nothing_over_an_open_socket(self):  # #1032
        code, out, err, _, _ = DONE["delegated-guard-socket"]
        self.assertEqual(code, 0, out + err)
        self.assertEqual(SENT["delegated-guard-socket"], {len("up")})


class ClosedDetails(unittest.TestCase):  # #927
    def test_a_link_in_a_closed_details_is_a_part_drawn_in_a_key_image_of_its_own(self):
        code, out, err, found, folder = DONE["details-closed"]
        self.assertEqual(code, 0, out + err)
        self.assertEqual(
            sorted(by_text(found)), ["How to do it", "Wall slide", "Watch"]
        )
        self.assertEqual(found["answers"]["vault.one-target"]["answer"], "pass")
        watch = by_text(found)["Watch"]
        self.assertTrue(watch["actable"])
        with open(os.path.join(folder, "key.txt"), encoding="utf8") as fh:
            key = fh.read()
        for width in ("desktop", "phone"):
            image = watch["at"][width]["image"]
            self.assertIn(image, key)
            with Image.open(os.path.join(folder, image)) as png:
                self.assertIn(
                    (224, 0, 122),
                    {c for _, c in png.convert("RGB").getcolors(1 << 24)},
                    width,
                )

    def test_what_opening_draws_outside_and_what_fades_in_inside_leave_the_map_whole(
        self,
    ):
        code, out, err, found, _ = DONE["details-opening"]
        self.assertEqual(code, 0, out + err)
        self.assertIn("Show the season", by_text(found))
        self.assertIn("Next season", by_text(found))
        week = by_text(found)["A week for six nights"]
        self.assertIn("button.bar", str(week["at"]["desktop"]["taken_by"]))

    def test_a_details_the_page_shuts_again_is_named_unopened(self):
        code, out, err, found, _ = DONE["details-refuses"]
        self.assertEqual(code, 0, out + err)
        self.assertIn("was shut or hidden", str(found["unopened"]), out + err)

    def test_two_actions_in_a_closed_details_fail_one_target(self):
        code, out, err, found, _ = DONE["details-nested"]
        self.assertEqual(code, 1, out + err)
        [(subject, detail, at)] = faults(found)
        self.assertIn('(button, "Keep it")', subject)
        self.assertIn("is nested inside", detail)
        self.assertEqual(at, ["desktop", "phone"])

    def test_a_link_in_an_open_details_is_a_part(self):
        code, out, err, found, _ = DONE["details-open"]
        self.assertEqual(code, 1, out + err)
        self.assertTrue(by_text(found)["Watch"]["actable"])
        [(subject, detail, at)] = faults(found)
        self.assertEqual(subject, 'p2 (link, "Watch")')
        self.assertIn('p3 (button, "Wall slide")', detail)
        self.assertEqual(at, ["desktop", "phone"])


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
                "Lost": "#lost",
                "Rates": None,
            },
        )

    def test_869_a_link_whose_route_opens_a_details_is_not_dead(self):
        self.assertEqual(
            self.dead("details-route"), {"Opening hours": None, "Gone": "#gone"}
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

    def test_a_route_is_seen_in_whatever_it_draws_in_view(self):
        self.check_drawn(
            "drawn-routes",
            live="Frame Image Canvas Icon Video Photo More Fade Wrap",
            dead="Ghost Veil Track Gone",
        )

    def test_a_route_that_moves_its_text_into_view_is_not_dead(self):
        self.check_drawn(
            "cut-routes", live="Slide Fold Badge Toast Drawer", dead="Panel Aside Gone"
        )

    def check_drawn(self, name, live, dead):
        self.assertEqual(
            self.dead(name),
            dict.fromkeys(live.split()) | {n: f"#{n.lower()}" for n in dead.split()},
        )

    def test_a_link_to_a_tab_that_also_turns_by_itself_is_not_dead(self):
        self.assertEqual(
            self.dead("turning-tabs"),
            {"One": None, "Two": None, "Three": None, "Instagram": "#"},
        )

    def test_only_the_first_five_of_the_page_s_own_fragments_are_tried_as_routes(self):
        self.assertEqual(self.dead("sixth-route")["Instagram"], "#")

    def test_a_page_that_only_reacts_to_scrolling_saves_no_link(self):
        code, out, err, found, _ = DONE["landing"]
        self.assertEqual(code, 6, out + err)
        self.assertEqual([u["subject"] for u in found["text_not_judged"]], ["button"])
        dead = {p["text"]: p["dead"] for p in found["parts"] if p["role"] == "link"}
        self.assertEqual(dead["Instagram"], "#")


class ServedLoads(unittest.TestCase):  # #863
    def dead(self, name):
        code, out, err, found, _ = DONE[name]
        self.assertEqual(code, 0, out + err)
        return {p["text"]: p["dead"] for p in found["parts"] if p["role"] == "link"}

    def test_only_a_page_with_a_suspect_link_is_loaded_again(self):
        self.assertEqual((LOADS["tall"], LOADS["idle-listener"]), (2, 6))

    def test_a_request_never_answered_and_a_slow_page_do_not_stop_the_follow(self):
        self.assertEqual(self.dead("held"), {"Moved": None, "Gone": "#gone"})

    def test_late_content_saves_no_link_but_a_slow_route_s(self):
        self.assertEqual(
            self.dead("late"),
            {"Rooms": "#rooms", "Prices": "#prices", "More reviews": None},
        )

    def test_the_key_is_drawn_before_any_link_is_followed(self):
        *_, out = DONE["late"]
        for width in ("desktop", "phone"):
            with Image.open(os.path.join(out, f"key-{width}.png")) as png:
                drawn = {c for _, c in png.convert("RGB").getcolors(1 << 24)}
            self.assertNotIn((0, 200, 83), drawn, width)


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


class NotNested(unittest.TestCase):
    def read(self, name):
        code, out, err, found, _ = DONE[name]
        self.assertIn(code, (0, 1), out + err)
        return found

    def test_1130_each_widget_role_a_visitor_operates_is_actable(self):
        parts = by_text(self.read("widget-roles"))
        self.assertEqual(
            {text: p["actable"] for text, p in parts.items()},
            {
                f"A {role}": True
                for role in (
                    "menuitemradio",
                    "menuitemcheckbox",
                    "treeitem",
                    "spinbutton",
                    "searchbox",
                    "scrollbar",
                )
            },
        )

    def test_1130_a_tree_s_child_items_nest_no_target(self):
        found = self.read("tree")
        self.assertEqual(len(found["parts"]), 5)
        self.assertEqual(faults(found), [])

    def test_1130_a_button_in_a_tree_item_s_row_is_nested_in_it(self):
        got = [(s, d) for s, d, _ in faults(self.read("tree-buttons"))]
        self.assertTrue(all(d.startswith("is nested inside") for _, d in got), got)
        self.assertEqual(
            [(s.split('"')[1], d.split('"')[1].split()[0]) for s, d in got],
            [
                ("Book upstairs", "Upstairs"),
                ("Book dorms", "Dorms"),
                ("Delete room", "Garden"),
                ("Open attic", "Open"),
                ("Cellar", "Cellar"),
                ("Remove cellar", "Cellar"),
            ],
            got,
        )

    def test_1130_a_tab_stop_in_a_link_or_button_is_a_part_nested_in_it(self):
        found = self.read("nested-focus")
        self.assertEqual(
            [s.split("(")[1] for s, _, _ in faults(found)],
            [f'focusable span, "{text}")' for text in ("help", "info", "why")],
        )
        texts = by_text(found)
        self.assertNotIn("hint", texts)
        self.assertNotIn("note", texts)

    def test_1130_a_focusable_scrolling_region_is_no_part(self):
        found = self.read("scroll-region")
        self.assertEqual(faults(found), [])
        self.assertEqual([p["text"] for p in found["parts"]], ["All the rules"])

    def test_1130_a_page_that_busy_waits_on_the_clock_is_answered(self):
        parts = self.read("busy-routes")["parts"]
        self.assertEqual(
            {p["text"]: p["dead"] for p in parts}, {"Food": None, "Gone": "#gone"}
        )


if __name__ == "__main__":
    child.main()
