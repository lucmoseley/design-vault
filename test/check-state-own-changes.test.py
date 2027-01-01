import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import child
import localhost
from check_state import (
    CLI_TIMEOUT_S,
    DRIVERS,
    EXPANDED_LINE,
    FAULTS,
    FIXTURES,
    HANG_TIMEOUT_S,
    ON_WATCH,
    OwnChangesRun,
    QUOTE,
    SWAP_MS,
    command,
    run_line,
    state,
    table_for,
    written,
)


OWN_CHANGES = FIXTURES / "own-changes.html"


OWN_FAULTS = FIXTURES / "own-changes-fault.html"


OWN_RECORDS = (
    "vault.hover-reveal",
    "vault.hover-content",
    "vault.act-on-release",
    "vault.key-shortcuts",
    "vault.expanded-state",
)


LIVE_RECORDS = ("vault.inverse-surface", "vault.status-no-focus")


def per_record(records, verb):
    def add(cls):
        for record in records:
            check = record.removeprefix("vault.").replace("-", "_")

            def case(self, record=record):
                self.held(record)

            setattr(cls, f"test_{check}_{verb}", case)
        return cls

    return add


@per_record(OWN_RECORDS, "passes")
class CorrectControlsBesideALateNotice(OwnChangesRun):  # #1067
    def held(self, record):
        self.clean(f"{OWN_CHANGES.as_uri()}#late", record)


@per_record(OWN_RECORDS, "passes")
class CorrectControlsBesideASwappingQuote(OwnChangesRun):  # #1067
    def held(self, record):
        self.clean(f"{OWN_CHANGES.as_uri()}#swap", record)

    def test_space_plays(self):
        self.clean(
            f"{OWN_CHANGES.as_uri()}#swap",
            "vault.space-plays",
            cap=state.pointer.SETTLE_CAP_MS,
        )


@per_record((*OWN_RECORDS, "vault.space-plays"), "still_fails")
class FaultyControlsBesideASwappingQuote(OwnChangesRun):  # #1067
    def held(self, record):
        f = self.judged(f"{OWN_FAULTS.as_uri()}#swap", record)
        self.assertEqual(f["answer"], "fail", f)


BANNER = """<!doctype html><title>Banner</title>
<div><button type=button id=n>Delete list</button><p id=o>My list</p></div>
<script>n.onpointerdown=()=>{o.textContent='Gone'};
addEventListener('keydown',e=>{if(e.key==='z')o.textContent+='!'});
setTimeout(()=>document.body.prepend(document.createElement('div')),2500)</script>"""


RIPPLE = """<!doctype html><title>Ripple</title>
<button type=button id=n>Save</button><section id=c><p>Quote</p></section>
<script>let k=0;setInterval(()=>{const p=document.createElement('p');p.textContent='Quote '+k++;
c.replaceChildren(p)},700);n.onpointerdown=()=>{const s=document.createElement('span');n.append(s);
setTimeout(()=>s.remove(),600)}</script>"""


LIVE_PANEL = """<!doctype html><title>Basket</title>
<button type=button id=b>Basket</button><div id=p hidden><div aria-live=polite>Empty</div></div>
<script>b.onclick=()=>{p.hidden=!p.hidden}</script>"""


WRAPPED = """<!doctype html><title>Wrapped</title>
<button type=button id=b>Guides</button>
<div><div id=p hidden>Every guide</div><p id=s role=status></p></div>
<script>b.onclick=()=>{p.hidden=!p.hidden;s.textContent=p.hidden?'Closed':''}</script>"""


LEAVES_ON_SECOND = """<!doctype html><title>Leaves</title>
<button type=button id=go>Go</button><div id=g hidden>Open</div>
<button type=button id=b>Guides</button><div id=p hidden>Every guide</div>
<script>go.onclick=()=>{if(!g.hidden)location.reload();g.hidden=false};
b.onclick=()=>{p.hidden=!p.hidden}</script>"""


BESIDE_A_QUOTE = (
    """<!doctype html><title>Saved</title>
<style>body{background:#fff;color:#000}#s{background:#111;color:#fff}</style>
<button type=button id=b>Save</button><p role=status id=s></p>
<div aria-live=polite id=q><p>Quote 0</p></div>
<script>let k=0;b.onclick=()=>{s.textContent='Saved'};
setInterval(()=>{q.innerHTML='%%s'.replace('N',++k)},%d)</script>"""
    % SWAP_MS
)


QUOTED = "<p>Quote N</p>"


LINKED = "<p><a href=#q>Quote N</a></p>"


TIPPED = (
    """<!doctype html><title>Tip</title>
<style>body{background:#fff;color:#000}</style>
<button type=button id=b aria-describedby=t>Fees</button>
<div aria-live=polite id=q><p role=tooltip id=t>Quote 0</p></div>
<script>let k=0;b.onmouseenter=()=>{};
setInterval(()=>{q.innerHTML='<p role=tooltip id=t>Quote '+ ++k+'</p>'},%d)</script>"""
    % SWAP_MS
)


def offering_undo(after=""):
    return (BESIDE_A_QUOTE % QUOTED).replace(
        "s.textContent='Saved'}",
        "s.innerHTML='Saved <a href=#u>Undo</a>';%s}" % after,
    ) + "<a href=#u>Undo</a>"


GOES_MS = 4000  # guess, #1073


UNDO_GOES = "setTimeout(()=>{s.hidden=true},%d)" % GOES_MS


LIGHT_TIP = (
    "<style>#h{display:none;background:#fff;color:#000}#a:hover+#h{display:block}"
    "</style><button type=button id=a>Rooms</button><p role=tooltip id=h>Six beds</p>"
)


class APageWithAnUnloadedLazyFrame(unittest.TestCase):  # #1109
    def test_a_self_swapping_page_is_still_judged(self):
        far = "<iframe loading=lazy src=far.html style=position:absolute;top:30000px></iframe>"
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "far.html").write_text("<p>Far</p>")
            pathlib.Path(folder, "page.html").write_text(
                QUOTE % (DRIVERS["interval"], FAULTS["vault.act-on-release"]) + far
            )
            with localhost.served(directory=folder) as site:
                code, printed, err = run_line(
                    f"{site}/page.html",
                    table_for({"vault.act-on-release"}).strip(),
                    timeout=HANG_TIMEOUT_S,
                )
        self.assertEqual(code, 1, printed + err)
        self.assertIn("vault.act-on-release: fail", printed)


class AToastBesideASwappingQuote(OwnChangesRun):
    def test_the_swap_is_no_toast_of_the_pages_own_lightness(self):
        self.clean_source(BESIDE_A_QUOTE % QUOTED, "vault.inverse-surface")

    def test_the_swap_is_no_tooltip(self):
        self.clean_source(TIPPED, "vault.inverse-surface")

    def test_a_swapped_link_is_no_toast_that_goes(self):
        self.clean_source(BESIDE_A_QUOTE % LINKED, "vault.status-no-focus")

    def test_a_swap_no_hold_stops_is_left_not_judged(self):
        source = (
            (BESIDE_A_QUOTE % LINKED)
            .replace("setInterval(()=>{", "const step=()=>{")
            .replace(
                "},%d)</script>" % SWAP_MS,
                "};%sconst w=new Worker(URL.createObjectURL(new Blob("
                "['onmessage=()=>postMessage(1)'])));w.onmessage=step;"
                "onWatch(()=>w.postMessage(1));b.addEventListener('click',step)</script>"
                % ON_WATCH,
            )
        )
        with written(source) as page:
            for record in LIVE_RECORDS:
                with self.subTest(record):
                    f = self.judged(page, record)
                    self.assertEqual(f["misses"], [])
                    self.assertEqual({u["what"] for u in f["unjudged"]}, {state.OWN})

    def test_a_lasting_undo_toast_passes_beside_a_swap(self):
        self.clean_source(offering_undo(), "vault.status-no-focus")

    def test_an_undo_toast_that_goes_still_fails_beside_a_swap(self):
        f = self.found(offering_undo(UNDO_GOES), "vault.status-no-focus")
        self.assertEqual({m["where"].split()[0] for m in f["misses"]}, {"p#s"}, f)

    def test_a_light_tooltip_still_fails_beside_a_swapping_one(self):
        f = self.found(TIPPED + LIGHT_TIP, "vault.inverse-surface")
        self.assertEqual({m["where"].split()[0] for m in f["misses"]}, {"p#h"}, f)

    def test_a_toast_a_swap_took_away_is_not_read(self):
        with self.browser.new_page() as page:
            page.add_init_script(state.TAP_JS)
            page.goto(OWN_CHANGES.as_uri())
            button = page.query_selector("button")
            gone = page.evaluate_handle(
                "() => { const p = document.createElement('p'); p.className = 'toast';"
                " p.textContent = 'Quote'; return p; }"
            ).as_element()
            self.assertEqual(state._wrong_colours(page, [gone], 0.5, "toast")[0], {})
            got = state._toast_faults(page, button, [gone], sel=".toast", ms=0)
        self.assertEqual(got, ({}, 0))

    def test_the_fixtures_pass_still_late_and_swapping(self):
        for fragment in ("", "#late", "#swap"):
            for record in LIVE_RECORDS:
                with self.subTest(record, page=fragment):
                    self.clean(f"{OWN_CHANGES.as_uri()}{fragment}", record)

    def test_a_toast_of_the_pages_own_lightness_still_fails(self):
        f = self.judged(f"{OWN_FAULTS.as_uri()}#swap", "vault.inverse-surface")
        self.assertEqual({m["where"].split()[0] for m in f["misses"]}, {"p#saved"}, f)


class AChangeBesideALateBanner(OwnChangesRun):  # #1067
    def test_a_press_that_acts_is_still_missed(self):
        self.assertTrue(self.found(BANNER, "vault.act-on-release")["misses"])

    def test_a_key_that_acts_is_still_missed(self):
        self.assertTrue(self.found(BANNER, "vault.key-shortcuts")["misses"])

    def test_a_ripple_beside_a_swap_is_no_press_that_acts(self):
        self.assertEqual(self.found(RIPPLE, "vault.act-on-release")["misses"], [])

    def test_a_panel_holding_only_a_live_region_is_still_judged(self):
        self.assertTrue(self.found(LIVE_PANEL, "vault.expanded-state")["misses"])


class AnUndisclosedPanel(unittest.TestCase):  # #1067
    def missed_on(self, source):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text(source)
            table = pathlib.Path(folder, "one.table")
            table.write_text(EXPANDED_LINE + "\n")
            done = child.run(
                command(page, folder, "--table", table), timeout=CLI_TIMEOUT_S
            )
            written = json.loads(pathlib.Path(folder, "state.json").read_text())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        (found,) = written["findings"]
        return [m["where"] for m in found["misses"]]

    def test_a_status_line_beside_the_panel_does_not_hide_that_it_shuts(self):
        self.assertEqual(self.missed_on(WRAPPED), ['button#b "Guides"'])

    def test_a_button_whose_second_click_leaves_does_not_stop_the_next_one(self):
        self.assertEqual(self.missed_on(LEAVES_ON_SECOND), ['button#b "Guides"'])


class OneCheckStopping(unittest.TestCase):
    def test_a_check_that_stops_is_said_as_not_judged_and_printed(self):
        from playwright.sync_api import Error as PlaywrightError

        table = state.parse("vault.a | reveal\n")
        run = types.SimpleNamespace()
        gone = state.overlay.OverlayError(
            types.SimpleNamespace(name="Target"), "closed"
        )
        for error, name in (
            (PlaywrightError("Target closed"), "Error"),
            (gone, "OverlayError"),
        ):
            with self.subTest(name):
                err = io.StringIO()
                stops = mock.Mock(side_effect=error)
                with (
                    mock.patch.dict(state.RUNS, {"reveal": stops}),
                    contextlib.redirect_stderr(err),
                ):
                    (found,) = state.gathered(table, [state.judge(run, table, *table)])
                self.assertIn("the check stopped: Target closed", json.dumps(found))
                self.assertEqual(
                    err.getvalue(),
                    f"fail-open: reveal is said as not judged: {name}: Target closed\n",
                )


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
