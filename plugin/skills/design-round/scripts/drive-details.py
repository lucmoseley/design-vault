import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

overlay = siblings.load(HERE, "drive-overlay.py")
runner = siblings.load(HERE, "runner.py")

FILL_QUIET_MS = 250  # guess, #870
TRIES_EACH = 2
PASSES_SPARE = 20  # guess, #870

SHUT_JS = r"""
const shutIn = (details, child) => details.localName === 'details' && child !== details.querySelector(':scope > summary') &&
  getComputedStyle(details, '::details-content').contentVisibility === 'hidden';
"""

HOLDS_JS = (
    SHUT_JS
    + r"""
const holds = (details, node) => details.contains(node) && !details.querySelector(':scope > summary')?.contains(node);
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
const boxed = (el) => !inShut(el) && boxOf(el).checkVisibility();
const clickable = (details) => {
  const trigger = details.querySelector(':scope > summary') ?? details;
  const { width, height } = boxOf(trigger).getBoundingClientRect();
  return boxed(trigger) && getComputedStyle(trigger).visibility === 'visible' && width > 1 && height > 1;
};
const noteNew = (state) => {
  for (const d of document.querySelectorAll('details')) if (!state.before.has(d)) state.before.set(d, d.open);
};
const standing = (state) => [...state.before.keys()].filter((d) => d.isConnected);
const showing = (state) => standing(state).filter((d) => d.open && boxed(d));
"""
)

START_JS = (
    "() => {"
    + STATE_JS
    + r"""
  const state = { before: new Map(), done: new Set(), alone: new Set(), unread: new Map(), taken: [] };
  noteNew(state);
  for (const d of showing(state)) state.done.add(d);
  return state;
}"""
)

OPEN_ONE_OF_EACH_GROUP_DEEPEST_FIRST_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  noteNew(state);
  const all = standing(state);
  const ready = all.filter((d) => !d.open && shutIn(d, d) && !state.done.has(d) && clickable(d));
  const depth = (d) => all.filter((o) => o !== d && o.contains(d)).length;
  const deepest = Math.max(...ready.map(depth));
  const groups = new Map();
  for (const d of ready.filter((d) => depth(d) === deepest)) {
    const group = state.alone.has(d) ? null : d.name || d;
    if (!groups.has(group)) groups.set(group, d);
  }
  state.taken = [...groups.values()];
  for (const d of state.taken) d.open = true;
  return state.taken;
}"""
)

OPENED_JS = (
    "([state, settled]) => {"
    + STATE_JS
    + r"""
  noteNew(state);
  const opened = showing(state).filter((d) => !state.done.has(d));
  for (const d of opened) {
    state.done.add(d);
    if (!settled) state.unread.set(d, 'was still changing when the wait for it ran out');
  }
  for (const d of state.taken.filter((d) => !opened.includes(d))) {
    d.open = false;
    if (state.alone.has(d)) state.done.add(d);
    state.alone.add(d);
    state.unread.set(d, 'was shut or hidden by the page as it opened');
  }
  for (const d of opened) if (settled) state.unread.delete(d);
  return opened;
}"""
)

UNREAD_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  const named = (d) => {
    const text = (d.querySelector(':scope > summary')?.textContent ?? '').trim().replace(/\s+/g, ' ');
    return `details${d.id ? '#' + d.id : ''} "${text.slice(0, 40)}"`;
  };
  return [...state.unread].filter(([d]) => d.isConnected).map(([d, why]) => `${named(d)} ${why}`);
}"""
)

RESTORE_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  noteNew(state);
  const moved = standing(state).filter((d) => d.open !== state.before.get(d));
  for (const d of moved) if (!state.before.get(d)) d.open = false;
  for (const d of moved) if (state.before.get(d)) d.open = true;
  return moved;
}"""
)


def read_each_opened(page, read):
    state = page.evaluate_handle(START_JS)
    at_load = state.evaluate("(state) => state.before.size")
    readings = []
    for _ in range(TRIES_EACH * at_load + PASSES_SPARE):
        taken = page.evaluate_handle(OPEN_ONE_OF_EACH_GROUP_DEEPEST_FIRST_JS, state)
        if not taken.evaluate("(taken) => taken.length"):
            break
        settled = overlay.settle(page, taken, FILL_QUIET_MS)
        readings.append(read(page, page.evaluate_handle(OPENED_JS, [state, settled])))
    else:
        raise runner.UnmeasurableError(
            ["it adds a new <details> each time one opens, so they are never all read"]
        )
    unread = page.evaluate(UNREAD_JS, state)
    moved = page.evaluate_handle(RESTORE_JS, state)
    if moved.evaluate("(moved) => moved.length"):
        overlay.settle(page, moved)
    return readings, unread
