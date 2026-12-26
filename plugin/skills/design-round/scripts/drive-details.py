import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

overlay = siblings.load(HERE, "drive-overlay.py")

HOLDS_JS = r"""
const summaryOf = (details) => details.querySelector(':scope > summary');
const holds = (details, node) => details.contains(node) && !summaryOf(details)?.contains(node);
const isShut = (details) => getComputedStyle(details, '::details-content').contentVisibility === 'hidden';
"""

STATE_JS = (
    overlay.LIB_JS
    + HOLDS_JS
    + r"""
const clickable = (details) => {
  const trigger = summaryOf(details) ?? details;
  return trigger.checkVisibility({ visibilityProperty: true }) && onPage(trigger);
};
const every = (state) => {
  const all = [...document.querySelectorAll('details')];
  for (const d of all) if (!state.before.has(d)) state.before.set(d, d.open);
  return all;
};
const showing = (state) => every(state).filter((d) => d.open && (d.checkVisibility() || clickable(d)));
"""
)

START_JS = (
    "() => {"
    + STATE_JS
    + r"""
  const state = { before: new Map(), done: new Set(), alone: new Set(), taken: [] };
  for (const d of showing(state)) state.done.add(d);
  return state;
}"""
)

OPEN_ONE_OF_EACH_GROUP_DEEPEST_FIRST_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  const all = every(state);
  const ready = all.filter((d) => !d.open && isShut(d) && !state.done.has(d) && clickable(d));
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
    "(state) => {"
    + STATE_JS
    + r"""
  const opened = new Set([...state.taken.filter((d) => d.open), ...showing(state).filter((d) => !state.done.has(d))]);
  for (const d of opened) state.done.add(d);
  for (const d of state.taken) if (!d.open) (state.alone.has(d) ? state.done : state.alone).add(d);
  return [...opened];
}"""
)

RESTORE_JS = (
    "(state) => {"
    + STATE_JS
    + r"""
  every(state);
  const moved = [...state.before].filter(([d, open]) => d.isConnected && d.open !== open);
  for (const [d, open] of moved) if (!open) d.open = false;
  for (const [d, open] of moved) if (open) d.open = true;
  return moved.map(([d]) => d);
}"""
)


def read_each_opened(page, read):
    state = page.evaluate_handle(START_JS)
    readings = []
    while True:
        taken = page.evaluate_handle(OPEN_ONE_OF_EACH_GROUP_DEEPEST_FIRST_JS, state)
        if not taken.evaluate("(taken) => taken.length"):
            break
        overlay.settle(page, taken)
        readings.append(read(page, page.evaluate_handle(OPENED_JS, state)))
    moved = page.evaluate_handle(RESTORE_JS, state)
    if moved.evaluate("(moved) => moved.length"):
        overlay.settle(page, moved)
    return readings
