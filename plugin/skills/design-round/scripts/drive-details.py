import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

conditions = siblings.load(HERE, "conditions.py")
overlay = siblings.load(HERE, "drive-overlay.py")
FILL_QUIET_MS = 250  # guess, #870
PASSES_SPARE = 100  # guess, #870

SHUT_JS = r"""
const summaryOf = (details) => details.querySelector(':scope > summary');
const isShut = (details) => getComputedStyle(details, '::details-content').contentVisibility === 'hidden';
const shutIn = (details, child) => details.localName === 'details' && child !== summaryOf(details) && isShut(details);
"""

HOLDS_JS = (
    SHUT_JS
    + r"""
const holds = (details, node) => details.contains(node) && !summaryOf(details)?.contains(node);
const panelOf = (details) => [...details.querySelectorAll('*')]
  .filter((c) => holds(details, c) && c.checkVisibility({ visibilityProperty: true }))
  .map((c) => c.getBoundingClientRect())
  .filter((r) => r.width > 1 && r.height > 1);
const inShut = (node) => {
  for (let n = node; n.parentElement; n = n.parentElement) if (shutIn(n.parentElement, n)) return true;
  return false;
};
"""
)

STATE_JS = (
    overlay.LIB_JS
    + HOLDS_JS
    + r"""
const boxOf = (el) => {
  while (getComputedStyle(el).display === 'contents') el = el.parentElement;
  return el;
};
const readable = (el) => !inShut(el) && boxOf(el).checkVisibility() && getComputedStyle(el).visibility === 'visible' &&
  !el.closest('[aria-hidden="true"]');
const clickable = (details) => {
  const trigger = summaryOf(details) ?? details;
  const { width, height } = boxOf(trigger).getBoundingClientRect();
  // guess, #870
  return readable(trigger) && width > 1 && height > 1;
};
const noteNew = (state) => {
  for (const d of document.querySelectorAll('details')) if (!state.before.has(d)) state.before.set(d, d.open);
};
const standing = (state) => [...state.before.keys()].filter((d) => d.isConnected);
const showing = (state) => standing(state).filter((d) => d.open && readable(d));
const putBack = (state, openFor) => {
  noteNew(state);
  const wanted = (d) => state.before.get(d) || (openFor !== null && d !== openFor && d.contains(openFor));
  const moved = standing(state).filter((d) => d.open !== wanted(d));
  for (const d of moved) if (!wanted(d)) d.open = false;
  for (const d of moved) if (wanted(d)) d.open = true;
  return moved;
};
"""
)

START_JS = (
    "() => {"
    + STATE_JS
    + r"""
  const state = { before: new Map(), done: new Set(), alone: new Set(), unread: new Map(), taken: [], replaced: 0 };
  noteNew(state);
  for (const d of showing(state)) state.done.add(d);
  return state;
}"""
)

OPEN_READY_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  noteNew(state);
  state.taken = standing(state).filter((d) =>
    !d.open && isShut(d) && !state.done.has(d) && !state.alone.has(d) && clickable(d));
  for (const d of state.taken) d.open = true;
  return state.taken;
}"""
)

PUT_BACK_FOR_NEXT_ALONE_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  state.taken = standing(state).filter((d) => state.alone.has(d) && !state.done.has(d)).slice(0, 1);
  return state.taken.length ? putBack(state, state.taken[0]) : [];
}"""
)

OPEN_ALONE_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  for (const d of state.taken) if (clickable(d)) d.open = true;
  return state.taken;
}"""
)

RECORD_OPENED_JS = (
    "([state, settled]) => {"
    + STATE_JS
    + r"""
  noteNew(state);
  const named = (d) => (summaryOf(d) ? `<details> with ${describe(summaryOf(d))}` : describe(d));
  const giveUp = (d, why) => state.done.add(d) && state.unread.set(d, `${named(d)} ${why}`);
  const lone = state.taken.some((d) => state.alone.has(d));
  let opened = settled || lone ? showing(state).filter((d) => !state.done.has(d)) : [];
  if (!lone) {
    const OVERLAP_PX = 1; // guess, #927
    const over = (a, b) => panelOf(a).some((p) => panelOf(b).some((q) =>
      Math.min(p.right, q.right) - Math.max(p.left, q.left) > OVERLAP_PX && Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top) > OVERLAP_PX));
    const crossed = opened.filter((a) => opened.some((b) => a !== b && !a.contains(b) && !b.contains(a) && over(a, b)));  // ruling:R927-2
    opened = opened.filter((d) => !crossed.includes(d));
  }
  for (const d of opened) state.done.add(d);
  for (const d of state.taken) {
    if (!d.isConnected) {
      state.replaced++;
      giveUp(d, 'was replaced by the page as it opened');
    } else if (!opened.includes(d)) {
      if (lone) giveUp(d, 'was shut or hidden by the page as it opened');
      state.alone.add(d);
    } else if (!settled) giveUp(d, 'was still changing when the wait for it ran out');
  }
  return opened;
}"""
)

UNREAD_JS = "(state) => [...state.unread.values()]"

RESTORE_JS = "(state) => {" + STATE_JS + "return putBack(state, null); }"


HAS_SHUT_JS = "() => !!document.querySelector('details:not([open])')"
SCOPE_JS = r"""
(opened) => {
  window.__scope = opened;
  if (!window.__holdsOpen) addEventListener('focusout', (e) => { if (window.__scope && !e.relatedTarget) e.stopImmediatePropagation(); }, true);
  window.__holdsOpen = true;
  return opened.length > 0;
}
"""
UNSCOPE_JS = "() => { delete window.__scope; }"


def has_shut(page):
    return page.evaluate(HAS_SHUT_JS)


def _any(handle):
    return handle.evaluate("(found) => found.length > 0")


def _open_next(page, state):
    taken = page.evaluate_handle(OPEN_READY_JS, state)
    if _any(taken):
        return taken
    moved = page.evaluate_handle(PUT_BACK_FOR_NEXT_ALONE_JS, state)
    if _any(moved):
        overlay.settle(page, moved)
    return page.evaluate_handle(OPEN_ALONE_JS, state)


def read_each_opened(page, read):
    state = page.evaluate_handle(START_JS)
    at_load = state.evaluate("(state) => state.before.size")
    tries_together = tries_alone = at_load
    readings = []
    given_up = []
    for _ in range(tries_together + tries_alone + PASSES_SPARE):
        taken = _open_next(page, state)
        if not _any(taken):
            break
        settled = overlay.settle(page, taken, FILL_QUIET_MS)
        opened = page.evaluate_handle(RECORD_OPENED_JS, [state, settled])
        conditions.refuse_failed_faces(page)
        readings.append(read(page, opened))
        if state.evaluate("(state) => state.replaced") > at_load:
            given_up = ["every <details> not named: the page replaces each as it opens"]
            break
    else:
        given_up = ["every <details> not named: the page adds more as each opens"]
    unread = page.evaluate(UNREAD_JS, state) + given_up
    moved = page.evaluate_handle(RESTORE_JS, state)
    if _any(moved):
        overlay.settle(page, moved)
    return readings, unread


def read_each_scoped(page, read):

    def scoped(page, opened):
        return read(page) if page.evaluate(SCOPE_JS, opened) else None

    readings, unread = read_each_opened(page, scoped)
    page.evaluate(UNSCOPE_JS)
    return [r for r in readings if r is not None], unread
