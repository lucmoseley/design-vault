import contextlib
import os
import sys
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import child
from check_state import (
    DRIVERS,
    FAULTS,
    LEAVE_TIMEOUT_MS,
    ON_WATCH,
    OwnChangesRun,
    PARTS,
    QUOTE,
    SWAP_MS,
    state,
    written,
)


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


PANEL_SWAP_MS = 4000  # guess, #1070


PANEL_WATCH_MS = 6000  # guess, #1070


JUDGED = ("interval", "timeout", "frames", "css", "web")


WORKER = (
    "new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(1),%d)'])))"
    ".onmessage=step" % SWAP_MS
)


LATE_MS = 60  # guess, #1069


POLL_MS = 20  # guess, #1070


LEAVE_AFTER_MS = 1000  # guess, #1070


FAST_PANEL_MS = 900  # measured: a 900 ms timer shuts it before the 1046 ms read, #1071


LATER = {
    "next frame": "b.onpointerdown=()=>requestAnimationFrame(step)",
    "60 ms later": "b.onpointerdown=()=>setTimeout(step,%d)" % LATE_MS,
}


ON_CLICK = "b.onclick=step"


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


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
