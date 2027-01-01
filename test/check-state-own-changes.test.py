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
    EXPANDED_LINE,
    FIXTURES,
    HANG_TIMEOUT_S,
    LEAVE_TIMEOUT_MS,
    PARTS,
    command,
    run_line,
    state,
    table_for,
)


@contextlib.contextmanager
def written(source):
    with tempfile.TemporaryDirectory() as folder:
        page = pathlib.Path(folder, "page.html")
        page.write_text(source)
        yield page.as_uri()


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
OWN_CAP_MS = 1000  # guess, #1051


class OwnChangesRun(unittest.TestCase):
    def setUp(self):
        self.browser = self.enterContext(state.runner.chromium())
        self.runs = {}

    def judged(self, page, record, *, cap=OWN_CAP_MS):
        run = self.runs.get(page) or state.Run(
            self.browser,
            page,
            parts=PARTS,
            absent=set(),
            handover=[],
            timeout=LEAVE_TIMEOUT_MS,
        )
        self.runs[page] = run
        table = state.parse(table_for({record}))
        with mock.patch.object(state.pointer, "SETTLE_CAP_MS", cap):
            (found,) = state.gathered(table, [state.judge(run, table, *table)])
        return found

    def found(self, source, record, **how):
        with written(source) as page:
            return self.judged(page, record, **how)

    def clean_source(self, source, record):
        with written(source) as page:
            self.clean(page, record)

    def clean(self, page, record, **how):
        f = self.judged(page, record, **how)
        review = [r for r in f["review"] if not r["what"].startswith("axe ")]
        self.assertEqual(
            (f["answer"], f["misses"], f["unjudged"], review), ("pass", [], [], [])
        )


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


TICKING = """<!doctype html><title>Ticking</title>
<button type=button id=t><span>Tick</span></button>
<script>let n=0;setInterval(()=>{const s=document.createElement('span');
s.textContent='Tick '+(++n);t.replaceChildren(s)},50)</script>"""
UNDONE_BESIDE_A_CLOCK = """<!doctype html><title>Undo</title>
<button type=button id=d>Delete</button><p id=r>Saved room</p><p id=c></p>
<script>let n=0;setInterval(()=>{c.textContent='Tick '+(++n)},50);
d.onpointerdown=()=>{r.hidden=true;if(!window.u){u=document.createElement('button');
u.textContent='Undo';u.onclick=()=>{r.hidden=false};document.body.append(u)}}</script>"""


class AChangeOnThePartItself(OwnChangesRun):  # #1067
    def test_a_dead_button_whose_label_ticks_passes(self):  # #1070
        with written(TICKING) as page:
            self.clean(page, "vault.act-on-release")

    def test_an_undo_is_not_judged_on_a_page_that_never_reads_the_same(self):
        with written(UNDONE_BESIDE_A_CLOCK) as page:
            f = self.judged(page, "vault.act-on-release")
        self.assertEqual(f["misses"], [])
        self.assertEqual([u["where"] for u in f["unjudged"]], ['button#d "Delete"'])


SWAP_MS = 700  # guess, #1067
PANEL_SWAP_MS = 4000  # guess, #1070
PANEL_WATCH_MS = 6000  # guess, #1070
DRIVERS = {
    "interval": "setInterval(step,SWAP)",
    "timeout": "(function go(){setTimeout(()=>{step();go()},SWAP)})()",
    "frames": "let t=performance.now();requestAnimationFrame(function f(now)"
    "{if(now-t>=SWAP){t=now;step()}requestAnimationFrame(f)})",
    "css": "document.body.insertAdjacentHTML('beforeend','<style>@keyframes s{to{opacity:.5}}"
    '</style><i style="animation:s SWAPms infinite">.</i>\');'
    "addEventListener('animationiteration',step)",
    "web": "(function go(){document.body.animate({color:['#000','#111']},SWAP).onfinish="
    "()=>{step();go()}})()",
    "task": "(async()=>{for(;;){await scheduler.postTask(()=>{},{delay:SWAP});step()}})()",
    "frame": "addEventListener('message',step);const f=document.createElement('iframe');"
    "f.srcdoc='<scr'+'ipt>setInterval(()=>parent.postMessage(1,\"*\"),SWAP)</scr'+'ipt>';"
    "document.body.append(f)",
}
DRIVERS = {k: v.replace("SWAP", str(SWAP_MS)) for k, v in DRIVERS.items()}
JUDGED = ("interval", "timeout", "frames", "css", "web")
WORKER = (
    "new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(1),%d)'])))"
    ".onmessage=step" % SWAP_MS
)
QUOTE = """<!doctype html><title>Quote</title>
<button type=button id=b>Next quote</button><p id=q>Quote 0</p>
<script>let k=0;const step=()=>{q.textContent='Quote '+ ++k};%s;%s</script>"""
FAULTS = {
    "vault.key-shortcuts": "addEventListener('keydown',e=>{if(e.key==='n')step()})",
    "vault.act-on-release": "b.onpointerdown=step",
}
LATE_MS = 60  # guess, #1069
POLL_MS = 20  # guess, #1070
LEAVE_AFTER_MS = 1000  # guess, #1070
FAST_PANEL_MS = 900  # measured: a 900 ms timer shuts it before the 1046 ms read, #1071
LATER = {
    "next frame": "b.onpointerdown=()=>requestAnimationFrame(step)",
    "60 ms later": "b.onpointerdown=()=>setTimeout(step,%d)" % LATE_MS,
}
ON_CLICK = "b.onclick=step"
# #1088
ON_WATCH = (
    "const onWatch=f=>Object.defineProperty(window,'%s',"
    "{get:()=>true,set:()=>{setTimeout(f)}});" % state.WATCHED
)
PANEL = """<!doctype html><title>Panel</title>
<button type=button id=b>Guides</button><div id=p hidden>Every guide</div>
<script>const step=()=>{p.hidden=!p.hidden};%s;b.onclick=step</script>"""
THROUGH_A_LOOP = """<!doctype html><title>Loop</title>
<button type=button id=b>Save</button><p id=s>Unsaved</p><p id=q>Quote 0</p>
<script>let k=0,f=0;setInterval(()=>{q.textContent='Quote '+ ++k},%d);
b.onpointerdown=()=>{f=1};setInterval(()=>{if(f){f=0;s.textContent='Saved'}},%d)</script>""" % (
    SWAP_MS,
    POLL_MS,
)


def per_driver(cls):
    for name in JUDGED:
        for record, fault in FAULTS.items():
            check = record.removeprefix("vault.").replace("-", "_")

            def fails(self, name=name, record=record, fault=fault):
                f = self.found(QUOTE % (DRIVERS[name], fault), record)
                self.assertEqual(f["answer"], "fail", f)

            def passes(self, name=name, record=record):
                with written(QUOTE % (DRIVERS[name], ON_CLICK)) as page:
                    self.clean(page, record)

            setattr(cls, f"test_{check}_fails_beside_{name}", fails)
            setattr(cls, f"test_{check}_passes_on_click_beside_{name}", passes)
    return cls


@per_driver
class AnInputOnAPartThePageAlsoChanges(OwnChangesRun):  # #1070
    def test_a_delayed_fault_fails(self):
        for name, fault in LATER.items():
            with self.subTest(name):
                f = self.found(
                    QUOTE % (DRIVERS["interval"], fault), "vault.act-on-release"
                )
                self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_the_page_also_shows_and_hides_fails(self):
        with mock.patch.object(state, "WATCH_MS", PANEL_WATCH_MS):
            f = self.found(
                PANEL % f"setInterval(step,{PANEL_SWAP_MS})", "vault.expanded-state"
            )
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_a_fast_timer_also_shows_and_hides_fails_1071(self):
        f = self.found(
            PANEL % f"setInterval(step,{FAST_PANEL_MS})", "vault.expanded-state"
        )
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_standing_open_as_the_page_is_held_fails_1071(self):
        clock = (
            "const t=document.createElement('p');document.body.append(t);"
            f"setInterval(()=>t.textContent+='.',{SWAP_MS})"
        )
        source = (PANEL % clock).replace("<div id=p hidden>", "<div id=p>")
        f = self.found(source, "vault.expanded-state")
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_standing_open_on_a_still_page_fails_1071(self):
        source = (PANEL % "").replace("<div id=p hidden>", "<div id=p>")
        f = self.found(source, "vault.expanded-state")
        self.assertEqual(f["answer"], "fail", f)

    def test_a_status_line_does_not_stop_the_second_press_1071(self):
        source = (PANEL % "").replace("<div id=p hidden>", "<div id=p>")
        source = source.replace(
            "b.onclick=step",
            "const o=document.createElement('p');o.role='status';document.body.append(o);"
            "b.onclick=()=>{step();o.textContent=p.hidden?'Guides hidden':'Guides shown'}",
        )
        f = self.found(source, "vault.expanded-state")
        self.assertEqual(f["answer"], "fail", f)

    def test_a_panel_whose_press_starts_its_timer_again_is_not_judged_1071(self):
        restart = (
            "let h=setInterval(step,%d);addEventListener('click',()=>"
            "{clearInterval(h);step();h=setInterval(step,%d)})" % (SWAP_MS, SWAP_MS)
        )
        source = (PANEL % restart).replace(";b.onclick=step", "")
        f = self.found(source, "vault.expanded-state")
        self.assertEqual([u["where"] for u in f["unjudged"]], ['button#b "Guides"'], f)

    def test_a_silent_button_beside_a_worker_is_judged_by_what_may_hide_1071(self):
        marking = QUOTE.replace(
            "q.textContent='Quote '+ ++k", "q.classList.toggle('on')"
        )
        for name, source, unjudged in (
            ("text", QUOTE % (WORKER, ""), []),
            ("attribute", marking % (WORKER, ""), ['button#b "Next quote"']),
        ):
            with self.subTest(name):
                f = self.found(source, "vault.expanded-state")
                self.assertEqual([u["where"] for u in f["unjudged"]], unjudged, f)

    def test_a_worker_s_changes_leave_it_not_judged(self):
        for record, fault in FAULTS.items():
            with self.subTest(record):
                f = self.found(QUOTE % (WORKER, fault), record)
                self.assertEqual(
                    (f["answer"] == "fail", bool(f["unjudged"])), (False, True), f
                )

    def test_a_loop_the_press_starts_again_is_not_judged(self):
        restart = (
            "let h=setInterval(step,%d);b.onpointerdown=()=>{clearInterval(h);"
            "h=setInterval(step,%d)}" % (SWAP_MS, SWAP_MS)
        )
        f = self.found(QUOTE % (restart, ON_CLICK), "vault.act-on-release")
        self.assertEqual((f["misses"], bool(f["unjudged"])), ([], True), f)

    def test_a_press_that_saves_once_and_reverts_fails(self):
        fault = ON_WATCH + (
            "let back;b.onpointerdown=()=>{q.textContent='Saved';"
            "onWatch(()=>{back||=(console.log('reverted'),q.textContent='Quote '+k)})}"
        )
        opened, said = state.conditions.open_page, []

        @contextlib.contextmanager
        def heard(*args, **kwargs):
            with opened(*args, **kwargs) as page:
                page.on("console", lambda message: said.append(message.text))
                yield page

        with mock.patch.object(state.conditions, "open_page", heard):
            f = self.found(QUOTE % (DRIVERS["interval"], fault), "vault.act-on-release")
        self.assertEqual(f["answer"], "fail", f)
        self.assertIn("reverted", said)

    def test_a_page_that_leaves_while_watched_is_still_judged(self):
        fault = (
            "addEventListener('keydown',e=>{if(e.key==='n'){step();"
            "setTimeout(()=>{location.reload()},%d)}})" % LEAVE_AFTER_MS
        )
        f = self.found(QUOTE % (DRIVERS["interval"], fault), "vault.key-shortcuts")
        self.assertNotIn("stopped", str(f), f)

    def test_a_frame_that_goes_while_held_is_passed_over(self):
        from playwright.sync_api import Error as PlaywrightError

        gone, stays = mock.Mock(), mock.Mock()
        gone.evaluate.side_effect = PlaywrightError("Frame was detached")
        gone.is_detached.return_value = True
        state.pointer.hold(mock.Mock(frames=[gone, stays]))
        stays.evaluate.assert_called_once()

    def test_an_input_that_acts_through_the_page_s_loop_still_fails(self):
        f = self.found(THROUGH_A_LOOP, "vault.act-on-release")
        self.assertTrue(f["misses"], f)

    def run_on(self, page):
        return state.Run(
            self.browser,
            page,
            parts=PARTS,
            absent=set(),
            handover=[],
            timeout=LEAVE_TIMEOUT_MS,
        )

    def test_a_held_page_stops_changing(self):
        for name, driver in DRIVERS.items():
            with self.subTest(name), written(QUOTE % (driver, "")) as page:
                self.assertEqual(self.run_on(page).own(hold=True), frozenset())

    def test_a_held_page_stays_held_after_a_reload(self):
        with written(QUOTE % (DRIVERS["interval"], "")) as page:
            run = self.run_on(page)
            with run.page(hold=True) as held:
                state.reload(run, held)
                before = held.inner_text("body")
                held.wait_for_timeout(state.WATCH_MS)
                self.assertEqual(held.inner_text("body"), before)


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
