# #767
import os
import pathlib
import sys
import time
import typing
import unittest
import unittest.mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402

RUNNER = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "runner.py"
)
DRIVER = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "drive-form.py"
)
SCRIPTS = os.path.dirname(RUNNER)
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

driver = siblings.load(SCRIPTS, os.path.basename(DRIVER))
runner = siblings.load(SCRIPTS, os.path.basename(RUNNER))
PAGE_FILE = pathlib.Path(HERE, "fixtures", "drivers", "form.html").resolve()
PAGE = PAGE_FILE.as_uri()
SHIPPED_QUIET_MS = driver.QUIET_MS
# guess, #758: over twice the 100 ms between form.html's own timed changes
QUIET_MS = 250
QUIET_PATCH = unittest.mock.patch.object(driver, "QUIET_MS", QUIET_MS)
QUIET_PATCH.start()
browser = child.per_process(runner.chromium)


def shared_page(case):
    page = browser().new_page()
    case.addClassCleanup(page.close)
    page.goto(PAGE)
    return page


def filled(page, form, **kwargs):
    return {t.key: t for t in driver.fill(page, form, **kwargs)}


def field(state, key):
    return next(f for f in state["fields"] if f["key"] == key)


class OnThePage(unittest.TestCase):
    def setUp(self):
        self.page = browser().new_page()
        self.addCleanup(self.page.close)
        self.page.goto(PAGE)


class Fields(OnThePage):
    def test_lists_what_a_visitor_fills_and_a_radio_group_once(self):
        self.assertEqual(
            [f.key for f in driver.fields(self.page, "#book")],
            [
                "#given",
                "#email",
                "#tel",
                "#guests",
                "#arrive",
                "#room",
                'input[name="contact"]',
                "#ref",
                "#note",
                "#terms",
            ],
        )

    def test_reads_the_token_type_and_constraints(self):
        by_key = {f.key: f for f in driver.fields(self.page, "#book")}
        self.assertEqual(by_key["#tel"].token, "section-stay home tel")
        self.assertEqual((by_key["#guests"].min, by_key["#guests"].max), (1, 8))
        self.assertEqual(by_key["#room"].options, ["dorm", "private"])
        self.assertEqual(by_key["#room"].value, "")
        self.assertTrue(by_key['input[name="contact"]'].required)

    def test_the_first_form_when_none_is_named(self):
        self.assertEqual(driver.fields(self.page)[0].key, "#given")

    def test_refuses_a_form_the_page_lacks_and_names_it(self):
        with self.assertRaisesRegex(
            driver.FormError, "no element matches #nowhere"
        ) as caught:
            driver.fields(self.page, "#nowhere")
        self.assertEqual(caught.exception.what, ("#nowhere",))
        with self.assertRaisesRegex(driver.FormError, "#summary is not a form"):
            driver.fields(self.page, "#summary")


class BookFilled(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = shared_page(cls)
        cls.typed = filled(cls.page, "#book")

    def test_types_key_by_key(self):
        self.assertEqual(self.page.locator("#given").get_attribute("data-inputs"), "3")

    def test_a_pattern_no_known_value_meets_is_left_and_said(self):
        self.assertIsNone(self.typed["#ref"].value)
        self.assertIn("pass one in values", self.typed["#ref"].note)
        self.assertEqual(self.page.input_value("#ref"), "")

    def test_values_are_fitted_to_a_maximum_length(self):
        self.assertEqual(self.typed["#note"].value, "A short message for")


class Fill(OnThePage):
    def test_refuses_a_key_the_form_does_not_have_and_names_it(self):
        with self.assertRaisesRegex(
            driver.FormError, "no field #native-name"
        ) as caught:
            driver.fill(self.page, "#book", bad=["#native-name"])
        self.assertEqual(caught.exception.what, ("#native-name",))

    def test_refuses_one_key_given_as_a_bare_string(self):
        with self.assertRaisesRegex(TypeError, "not the string '#email'"):
            driver.fill(self.page, "#book", bad="#email")

    def test_a_field_that_submits_on_change_ends_the_fill_there(self):
        filled = driver.fill(self.page, "#jumpy")
        self.assertEqual(
            filled,
            [
                driver.Filled(
                    "#jumpy-sort", "price", None, None, "setting it left the page"
                )
            ],
        )


class SlowKeys(unittest.TestCase):
    VALUE = "Ada Lovelace"
    # guess, #758: a default action timeout short enough that outlasting it costs little
    TIMEOUT_MS = 300

    def setUp(self):
        self.page = browser().new_page()
        self.addCleanup(self.page.close)
        # guess, #747: typing takes twice that timeout
        per_key_ms = 2 * self.TIMEOUT_MS // len(self.VALUE)
        self.page.set_content(
            '<form id="slow"><input id="slow-name" name="name"></form><script>'
            "document.getElementById('slow-name').addEventListener('keydown', () => {"
            f" const end = performance.now() + {per_key_ms};"
            " while (performance.now() < end); });</script>"
        )
        self.page.set_default_timeout(self.TIMEOUT_MS)

    def test_typing_outlasts_a_short_default_action_timeout_747(self):
        driver.fill(self.page, "#slow", values={"#slow-name": self.VALUE})
        self.assertEqual(self.page.input_value("#slow-name"), self.VALUE)

    def test_a_timeout_shorter_than_the_typing_stops_it_747(self):
        from playwright.sync_api import TimeoutError as PlaywrightTimeout

        with self.assertRaisesRegex(PlaywrightTimeout, "press_sequentially"):
            driver.fill(
                self.page,
                "#slow",
                values={"#slow-name": self.VALUE},
                timeout=self.TIMEOUT_MS,
            )


class Changed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = shared_page(cls)
        cls.page.set_content(
            '<form id="changed"><select id="lookup" onchange="'
            "const a = document.getElementById('after-lookup'); a.disabled = true;"
            ' setTimeout(() => { a.disabled = false; }, 200)">'
            '<option value="">Any</option><option value="a">A</option></select>'
            '<input id="after-lookup"><input id="held" value="Old text">'
            '<input id="count" type="number">'
            '<input id="masked" onfocus="if (!this.value) this.value = \'+44 \'">'
            '<select id="gone" onchange="this.nextElementSibling.remove(); this.remove()">'
            '<option value="">Any</option><option value="a">A</option></select>'
            '<input id="unset" pattern="[0-9]Q"></form>'
        )
        cls.page.locator("#count").press_sequentially("--")
        cls.typed = filled(
            cls.page, "#changed", values={"#count": "3", "#masked": "20 7946 0958"}
        )

    def test_typing_waits_for_a_field_an_earlier_change_disabled(self):
        self.assertEqual(self.page.input_value("#after-lookup"), "Example text")
        self.assertEqual(self.page.input_value("#lookup"), "a")

    def test_typing_replaces_a_value_the_field_already_holds(self):
        self.assertEqual(self.page.input_value("#held"), "Example text")

    def test_typing_replaces_text_a_number_field_cannot_read(self):
        self.assertEqual(self.page.input_value("#count"), "3")

    def test_typing_replaces_text_the_page_puts_in_on_focus(self):
        self.assertEqual(self.page.input_value("#masked"), "20 7946 0958")

    def test_a_field_removed_before_it_was_set_keeps_its_own_note(self):
        self.assertIsNone(self.typed["#unset"].valid)
        self.assertIn("pass one in values", self.typed["#unset"].note)

    def test_a_field_that_removes_itself_is_said(self):
        self.assertEqual(
            self.typed["#gone"],
            driver.Filled("#gone", "a", None, None, "setting it took it off the page"),
        )


class Unmarked(OnThePage):
    def test_a_change_after_which_the_document_is_unmarked_left_the_page(self):
        # #767
        self.page.set_content(
            '<form id="off"><select id="off-to" onchange="delete window.__driveFormMark">'
            '<option value="">Stay</option><option value="a">Leave</option></select>'
            '<input id="off-q"></form>'
        )
        self.assertEqual(
            driver.fill(self.page, "#off"),
            [driver.Filled("#off-to", "a", None, None, "setting it left the page")],
        )


class BadSubmit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = shared_page(cls)
        cls.typed = filled(cls.page, "#book", bad=["#email"], values={"#ref": "AB1234"})
        with unittest.mock.patch.object(driver, "QUIET_MS", SHIPPED_QUIET_MS):
            cls.settled = driver.submit(cls.page, "#book")
        cls.state = cls.settled.state

    def test_plants_only_where_asked(self):
        self.assertEqual(self.typed["#email"].value, "ada.lovelace@")
        self.assertEqual(self.typed["#email"].planted, "malformed email")
        self.assertFalse(self.typed["#email"].valid)
        self.assertEqual(
            self.typed["#given"], driver.Filled("#given", "Ada", None, True, None)
        )

    def test_values_fill_what_the_driver_cannot(self):
        self.assertEqual(self.typed["#ref"].value, "AB1234")
        self.assertTrue(self.typed["#ref"].valid)

    def test_a_second_submit_counts_from_itself(self):
        driver.fill(self.page, "#book", values={"#ref": "AB1234"})
        self.assertEqual(driver.submit(self.page, "#book").submits, 1)

    def test_stays_on_the_page_after_one_submit_event(self):
        self.assertFalse(self.settled.navigated)
        self.assertEqual(self.settled.submits, 1)
        self.assertEqual(self.settled.url, PAGE)

    def test_the_error_state_is_readable_302(self):
        email = field(self.state, "#email")
        self.assertTrue(email["invalid"])
        self.assertFalse(email["valid"])
        self.assertEqual(email["described"], [email["message"]])
        self.assertEqual(self.state["live"], [f"There is a problem {email['message']}"])

    def test_focus_is_readable(self):
        self.assertEqual(self.state["focus"]["id"], "summary")
        self.assertIsNone(self.state["focus"]["key"])

    def test_the_typed_values_are_readable(self):
        self.assertEqual(field(self.state, "#email")["value"], "ada.lovelace@")
        self.assertEqual(field(self.state, "#given")["value"], "Ada")
        self.assertEqual(field(self.state, 'input[name="contact"]')["value"], "email")
        self.assertIs(field(self.state, "#terms")["value"], True)


class GoodSubmit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = shared_page(cls)
        driver.fill(cls.page, "#book", values={"#ref": "AB1234"})
        cls.settled = driver.submit(cls.page, "#book")

    def test_reaches_the_next_page(self):
        self.assertTrue(self.settled.navigated)
        self.assertEqual(self.settled.submits, 1)
        self.assertEqual(
            self.settled.url.split("?")[0],
            PAGE.replace("form.html", "form-next.html"),
        )
        self.assertEqual(self.settled.state["live"], ["We have your booking."])

    def test_a_submit_in_the_next_document_is_counted(self):
        driver.fill(self.page, "#more")
        self.assertEqual(driver.submit(self.page, "#more").submits, 1)


class BrowserChecks(OnThePage):
    def test_a_blocked_submit_fires_no_submit_event_and_focuses_the_first_bad_field(
        self,
    ):
        typed = driver.fill(self.page, "#native", bad=driver.ALL)
        self.assertEqual([t.planted for t in typed], ["left empty", "malformed email"])
        settled = driver.submit(self.page, "#native")
        self.assertFalse(settled.navigated)
        self.assertEqual(settled.submits, 0)
        self.assertEqual(settled.state["focus"]["key"], "#native-name")
        self.assertEqual(
            field(settled.state, "#native-email")["value"], "ada.lovelace@"
        )


class HistoryPush(OnThePage):
    def test_an_error_shown_under_a_history_push_is_not_a_new_page(self):
        driver.fill(self.page, "#pushy")
        settled = driver.submit(self.page, "#pushy")
        self.assertFalse(settled.navigated)
        self.assertTrue(settled.url.endswith("form.html?error=1"))
        self.assertEqual(settled.state["live"], ["No beds match that search"])


class After(OnThePage):
    def test_an_action_that_keeps_the_document_reads_it_settled(self):
        state = driver.after(self.page, lambda: self.page.focus("#given"))
        self.assertTrue(state["kept"])
        self.assertEqual(state["focus"]["key"], "#given")

    def test_a_reload_reads_a_new_document(self):
        self.assertFalse(driver.after(self.page, self.page.reload)["kept"])


class Enter(OnThePage):
    def test_enter_in_the_last_line_submits_a_form_with_no_button(self):
        driver.fill(self.page, "#bare")
        settled = driver.submit(self.page, "#bare", by="enter")
        self.assertTrue(settled.navigated)
        self.assertEqual(settled.submits, 1)
        self.assertIn("form-next.html?q=dorm+bed", settled.url)

    def test_a_form_with_no_button_cannot_be_clicked(self):
        with self.assertRaisesRegex(driver.FormError, "no submit button"):
            driver.submit(self.page, "#bare")


class Late(localhost.QuietFiles):
    @typing.override
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        time.sleep(2 * driver.QUIET_MS / 1000)
        body = b"Thanks, you are signed up."
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class InFlight(unittest.TestCase):
    def test_a_request_still_in_flight_is_waited_for(self):
        origin = self.enterContext(localhost.served(Late, PAGE_FILE.parent))
        page = browser().new_page()
        self.addCleanup(page.close)
        page.goto(f"{origin}/form.html")
        driver.fill(page, "#remote")
        settled = driver.submit(page, "#remote")
        self.assertIn("Thanks, you are signed up.", settled.state["live"])


class Unsettled(OnThePage):
    def test_a_page_that_never_settles_times_out(self):
        from playwright.sync_api import TimeoutError as PlaywrightTimeout

        # guess, #501
        limit = 3 * driver.QUIET_MS
        with self.assertRaisesRegex(PlaywrightTimeout, f"did not settle in {limit} ms"):
            driver.submit(self.page, "#busy", timeout=limit)


class Values(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = shared_page(cls)
        cls.good = filled(cls.page, "#values", values={"#v-nights": "1"})
        cls.page.reload()
        cls.bad = filled(cls.page, "#values", bad=driver.ALL)

    def test_a_value_the_browser_refuses_is_said(self):
        self.assertFalse(self.good["#v-nights"].valid)
        self.assertRegex(
            self.good["#v-nights"].note, "^the browser refuses this value: ."
        )

    def test_read_only_and_undrawn_fields_are_left_out(self):
        keys = [f.key for f in driver.fields(self.page, "#book")]
        self.assertNotIn("#booked", keys)
        self.assertNotIn("#later", keys)

    def test_a_token_s_field_name_comes_before_and_after_its_detail_words(self):
        self.assertEqual(self.good["#v-post"].value, "SW1A 1AA")
        self.assertEqual(
            (self.bad["#v-post"].value, self.bad["#v-post"].planted),
            ("SW1A", "malformed postal-code"),
        )
        self.assertEqual(self.good["#v-login"].value, "ada.lovelace")

    def test_a_token_with_section_and_detail_words_gives_its_field_name(self):
        self.assertEqual(self.good["#v-tel"].value, "+44 20 7946 0958")
        self.assertEqual(
            (self.bad["#v-tel"].value, self.bad["#v-tel"].planted),
            ("call me", "malformed tel"),
        )

    def test_a_type_with_its_own_syntax_outranks_the_token(self):
        self.assertEqual(self.good["#v-email"].value, "ada.lovelace@example.com")
        self.assertTrue(self.good["#v-email"].valid)
        self.assertEqual(self.good["#v-born"].value, "2030-06-15")

    def test_a_minimum_length_is_met_and_then_missed_by_one(self):
        self.assertEqual(self.good["#v-given"].value, "Adaxx")
        self.assertEqual(
            (self.bad["#v-given"].value, self.bad["#v-given"].planted),
            ("xxxx", "under its minimum length 5"),
        )
        self.assertFalse(self.bad["#v-given"].valid)

    def test_a_number_takes_its_minimum_and_breaks_its_maximum_first(self):
        self.assertEqual(self.good["#v-guests"].value, "3")
        self.assertEqual(self.bad["#v-guests"].planted, "over its maximum 8")
        self.assertEqual(self.bad["#v-guests"].value, "9")
        self.assertEqual(self.bad["#v-nights"].planted, "under its minimum 3")

    def test_a_required_field_with_nothing_else_to_break_is_left_empty(self):
        self.assertEqual(self.bad["#v-name"].planted, "left empty")
        self.assertEqual(self.bad["#v-born"].planted, "left empty")
        self.assertIsNone(self.bad["#v-extra"].value)
        self.assertIn("nothing to plant", self.bad["#v-extra"].note)

    def test_a_bad_value_its_pattern_accepts_is_not_planted(self):
        self.assertIsNone(self.bad["#v-any"].value)
        self.assertIn("its pattern .+ accepts '!!'", self.bad["#v-any"].note)

    def test_a_choice_is_left_unchosen_only_where_a_visitor_could(self):
        self.assertEqual(self.bad["#v-agree"].planted, "left unchosen")
        self.assertFalse(self.bad["#v-agree"].valid)
        self.assertIsNone(self.bad['input[name="v-meal"]'].value)
        self.assertIsNone(self.bad["#v-size"].value)
        self.assertEqual(self.good["#v-floor"].value, "1")


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
