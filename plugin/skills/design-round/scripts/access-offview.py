"""Read what lies out of view, a boxful at a time.

A reader registers its items as a list of `{el, pseudoRect?}` on `window`, walks `boxfuls` to bring
each into view and read it there, and asks `unreached` what to say about the items it never read.
"""

import collections
import os

import siblings

prelude = siblings.load(os.path.dirname(os.path.abspath(__file__)), "access-page.py")

SCROLL_SLACK = 0.5  # guess, #1061
UNREACHED = "could not be scrolled into view, so it was not read"
PARTLY_REACHED = "could not all be scrolled into view, so the rest was not read"

Boxful = collections.namedtuple("Boxful", "judge moved")

# #1061
VIEW_JS = r"""
([name, groups, read, slack]) => {
  const atRest = !window.__offView;
  const view = window.__offView ??= { tried: new Set(), was: new Map(), seenAt: new Map() };
  read.forEach((k) => view.tried.add(k));
  const within = (from, to, edge, size) => from >= edge - slack
    && (to <= edge + size + slack || (to - from > size && from < edge + size));
  const entries = window[name];
  const place = (k) => entries[k].pseudoRect?.() ?? entries[k].el.getBoundingClientRect();
  const inView = (k) => {
    const el = entries[k].el, r = place(k);
    return !underBar(el, box(r)) && scrollersOf(el).every((s) => {
      const [left, top, right, bottom] = roomIn(s, el);
      return (!scrollsX(s) || within(r.left, r.right, left, right - left))
        && (!scrollsY(s) || within(r.top, r.bottom, top, bottom - top));
    });
  };
  const toCentre = (from, length, edge, size) => from + Math.min(length, size) / 2 - edge - size / 2;
  const at = (k) => scrollersOf(entries[k].el).map((s) => [s.scrollLeft, s.scrollTop]).join();
  const untried = groups.flat().filter((k) => !view.tried.has(k));
  if (!untried.length) return null;
  const moved = new Set(), brought = new Set();
  for (const k of atRest ? [] : untried.sort((a, b) => place(a).left - place(b).left || place(a).top - place(b).top)) {
    const el = entries[k].el, boxes = scrollersOf(el);
    if (boxes.some((s) => moved.has(s))) continue;
    for (const s of boxes) {
      if (!view.was.has(s)) view.was.set(s, [s.scrollLeft, s.scrollTop]);
      const r = place(k), [left, top, right, bottom] = roomIn(s, el);
      s.scrollBy({
        left: scrollsX(s) ? toCentre(r.left, r.width, left, right - left) : 0,
        top: scrollsY(s) ? toCentre(r.top, r.height, top, bottom - top) : 0,
        behavior: 'instant',
      });
    }
    view.tried.add(k);
    if (view.seenAt.get(k)?.has(at(k))) continue;
    boxes.forEach((s) => moved.add(s));
    brought.add(k);
  }
  const judged = groups.map((indexes) => {
    const judge = indexes.filter((k) => brought.has(k) || (!view.tried.has(k) && inView(k)));
    for (const k of judge) {
      view.seenAt.set(k, (view.seenAt.get(k) ?? new Set()).add(at(k)));
      if (!scrollersOf(entries[k].el).length) view.tried.add(k);
    }
    return judge;
  });
  return { judge: judged, moved: view.was.size > 0 };
}
"""
# `shiftOf(scrollers)` gives how far the stepping has carried what those scrollers hold.
SHIFT_JS = r"""
const shiftOf = (boxes) => boxes.reduce((by, s) => {
  const from = window.__offView?.was.get(s);
  return from ? [by[0] + s.scrollLeft - from[0], by[1] + s.scrollTop - from[1]] : by;
}, [0, 0]);
"""
UNVIEW_JS = """
() => {
  for (const [s, [left, top]] of window.__offView?.was ?? []) s.scrollTo({ left, top, behavior: 'instant' });
  delete window.__offView;
}
"""


def boxfuls(page, registry, groups, read):
    """Yield a Boxful for each stop: `judge` lists, for each of `groups` (lists of indexes into
    `window[registry]`), those to read now, and `moved` says whether a scroller was stepped.
    The caller adds to `read` each index it has read. Every scroller is put back after the last."""
    while view := page.evaluate(
        prelude.labelled_js(VIEW_JS), [registry, groups, list(read), SCROLL_SLACK]
    ):
        yield Boxful(**view)
    page.evaluate(UNVIEW_JS)


def unreached(group_of, read):
    """{group: why} for each group in `group_of` ({item: group}) with an item `read` lacks."""
    reached = {group_of[item] for item in read if item in group_of}
    return {
        group: PARTLY_REACHED if group in reached else UNREACHED
        for item, group in group_of.items()
        if item not in read
    }
