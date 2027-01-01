import contextlib
import json
import os
import sys
import typing

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

conditions = siblings.load(HERE, "conditions.py")
page_reading = siblings.load(HERE, "page-reading.py")
details = siblings.load(HERE, "drive-details.py")

# guess, #929: a section up to half a screen tall is wholly in view at one stop
STOP_SHARE = 0.5
PANEL_SCREENS_MOST = 20  # guess, #929
WAIT_MOST_MS = 1000  # guess, #929
HIDDEN_WAIT_MOST_MS = 3000  # guess, #929
POLL_MOST_MS = 100  # guess, #929
MOVING_MOST_MS = 2000  # guess, #929
STILL_FRAMES = 6  # guess, #929
LOOP_FRAMES = 2  # guess, #929
TIMER_LATE_MS = 10  # guess, #929

SEEN_ONCE = (
    "drawn as the page was scrolled through but not once it was read, so not judged"
)
STILL_HIDDEN = "still hidden after the page was scrolled through, so not judged"
STILL_MOVING = "still moving after the page was scrolled through, so not judged"

NATIVE_ROLES = {
    "button": "button, summary, input:is([type=button], [type=submit], [type=reset], [type=image])",
    "heading": "h1, h2, h3, h4, h5, h6",
    "link": "a[href], area[href]",
}

DRAWN_JS = (
    page_reading.CLIP_JS
    + r"""
const placedTest = () => {
  const { clippedAway } = clipTests({ flatHides: true });
  return (el) => {
    const r = el.getBoundingClientRect();
    if (r.right + scrollX <= 0 || r.bottom + scrollY <= 0) return false;
    return !clippedAway(el);
  };
};
const visible = (el) => el.checkVisibility({ opacityProperty: true, visibilityProperty: true });
const drawnTest = () => {
  const placed = placedTest();
  return (el) => visible(el) && placed(el);
};
"""
)

WAITING_JS = (
    DRAWN_JS
    + conditions.EVERY_JS
    + r"""
const holdsText = (el) => /\S/.test(el.textContent);
const upFrom = function* (el) { for (let at = el; at; at = at.assignedSlot ?? at.parentElement ?? at.getRootNode().host) yield at; };
const inFlow = (el) => ![...upFrom(el)].some((at) => /absolute|fixed/.test(getComputedStyle(at).position));
const neverDrawn = (shown = window.__vaultScroll.shown) => {
  const placed = placedTest();
  return every(document.body ?? document).filter((el) => !shown.has(el) && holdsText(el) && !visible(el) && el.checkVisibility() && placed(el));
};
"""
)

WATCH_JS = r"""
(([waitMost, hiddenWaitMost, pollMost, loopFrames]) => {
  const held = window.__vaultScroll = {
    watched: false, passing: false, outlasting: false, due: 0, dwell: 0, asking: 0, framesAsked: 0, targets: new Set(), firstRuns: [],
  };
  const { observe } = IntersectionObserver.prototype;
  IntersectionObserver.prototype.observe = function (target) {
    held.watched = true;
    held.targets.add(target);
    return observe.call(this, target);
  };
  const listen = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (kind, ...given) {
    if (kind === 'scroll' || kind === 'scrollend') held.watched = true;
    return listen.call(this, kind, ...given);
  };
  const handler = Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'onscroll');
  Object.defineProperty(HTMLElement.prototype, 'onscroll', { ...handler, set(run) { held.watched = true; handler.set.call(this, run); } });

  const { setTimeout: once, setInterval: repeat, requestAnimationFrame: next, fetch: ask } = window;
  held.wait = (ms) => new Promise((done) => once(done, ms));
  held.frame = () => new Promise((done) => next(done));
  const clockNow = performance.now.bind(performance);
  let turn = null;
  const ofTheScroll = () => held.passing && !turn?.idle;
  const readsPlace = () => { if (turn) turn.read = true; };
  for (const [on, name] of [[window, 'scrollY'], [window, 'pageYOffset'], [window, 'scrollX'], [window, 'pageXOffset'], [Element.prototype, 'scrollTop'], [Element.prototype, 'scrollLeft']]) {
    const was = Object.getOwnPropertyDescriptor(on, name);
    Object.defineProperty(on, name, { ...was, get() { readsPlace(); return was.get.call(this); } });
  }
  const { getBoundingClientRect } = Element.prototype;
  Element.prototype.getBoundingClientRect = function () { readsPlace(); return getBoundingClientRect.call(this); };
  const dueIn = (ms) => {
    if (ms <= hiddenWaitMost) held.due = Math.max(held.due, clockNow() + ms);
    else held.outlasting = true;
  };
  const polls = (period) => {
    if (period > waitMost) return;
    held.watched = true;
    if (period <= pollMost) held.dwell = Math.max(held.dwell, period);
    else held.outlasting = true;
  };
  const timed = (run, period, isPoll) => {
    const first = { due: clockNow() + period, ran: false };
    if (!held.passing) held.firstRuns.push(first);
    if (typeof run !== 'function') return run;
    const idle = !ofTheScroll();
    return function (...given) {
      first.ran = true;
      const own = turn = { idle, read: false, setAgain: false };
      try { return run.apply(this, given); } finally {
        turn = null;
        if (own.read && isPoll(own)) polls(period);
      }
    };
  };
  window.setTimeout = function (run, ms, ...given) {
    const wait = Number(ms) || 0;
    if (turn) turn.setAgain = true;
    if (ofTheScroll()) dueIn(wait);
    return once.call(this, timed(run, wait, (own) => own.setAgain), ms, ...given);
  };
  window.setInterval = function (run, ms, ...given) {
    const period = Number(ms) || 0;
    if (ofTheScroll() && period <= pollMost) held.dwell = Math.max(held.dwell, period);
    return repeat.call(this, timed(run, period, () => true), ms, ...given);
  };
  let depth = 0;
  window.requestAnimationFrame = (run) => {
    const at = depth + 1;
    held.framesAsked++;
    if (at > loopFrames) held.watched = true;
    return next((now) => {
      depth = at;
      try { run(now); } finally { depth = 0; }
    });
  };
  const asked = () => {
    if (!ofTheScroll()) return () => {};
    held.asking++;
    return () => { held.asking--; dueIn(pollMost); };
  };
  window.fetch = (...given) => {
    const answered = asked();
    const answer = ask(...given);
    answer.then(answered, answered);
    return answer;
  };
  const { send } = XMLHttpRequest.prototype;
  XMLHttpRequest.prototype.send = function (...given) {
    listen.call(this, 'loadend', asked(), { once: true });
    return send.apply(this, given);
  };
})(%s);
""" % json.dumps([WAIT_MOST_MS, HIDDEN_WAIT_MOST_MS, POLL_MOST_MS, LOOP_FRAMES])

WATCHED_JS = (
    "async ([pollMost, waitMost, timerLate]) => {"
    + WAITING_JS
    + r"""
  const held = window.__vaultScroll;
  if (!held) return null;
  held.watched ||= !!window.onscroll || !!document.onscroll || !!document.querySelector('[onscroll]')
    || document.getAnimations().some((a) => a.timeline !== document.timeline);
  if (held.watched) return true;
  const now = performance.now();
  const last = now + (neverDrawn(new Set()).some(inFlow) ? waitMost : pollMost);
  let asked = 0;
  while (!held.watched) {
    const pending = held.firstRuns.slice(asked).filter(({ due, ran }) => !ran && due <= last).map(({ due }) => due);
    if (!pending.length) break;
    asked = held.firstRuns.length;
    const from = performance.now();
    await held.wait(Math.max(from, ...pending) - from + timerLate);
  }
  return held.watched;
}
"""
)

THROUGH_JS = (
    "async ([share, screensMost, panelScreensMost, waitMost, hiddenWaitMost, pollMost, movingMost, stillFrames]) => {"
    + WAITING_JS
    + r"""
  const held = window.__vaultScroll;
  const { frame, targets } = held;
  const root = document.scrollingElement ?? document.documentElement;
  const everyBox = () => every(document.body ?? document);

  const endless = (a) => a.effect?.getComputedTiming().endTime === Infinity;
  const observed = () => new Promise((done) => {
    const last = new IntersectionObserver(() => { last.disconnect(); done(); });
    last.observe(document.documentElement);
  });
  const markDrawn = () => {
    const drawn = drawnTest();
    for (const el of every(document)) if (!held.shown.has(el) && drawn(el)) held.shown.add(el);
  };
  const look = async () => {
    await observed();
    if (held.dwell) await held.wait(held.dwell);
    await frame();
    for (const a of document.getAnimations()) if (a.timeline === document.timeline && a.playbackRate && !endless(a)) a.finish();
    markDrawn();
  };
  const lateWork = async () => {
    const until = performance.now() + (neverDrawn().some(inFlow) ? hiddenWaitMost : waitMost);
    while (performance.now() <= until && (held.asking || (held.due <= until && performance.now() <= held.due))) await frame();
    if (held.asking || held.due > until) held.outlasting = true;
    await held.wait(0);
    await look();
  };
  const framesDrawAll = async () => {
    const until = performance.now() + waitMost;
    while (performance.now() <= until && neverDrawn().some(inFlow)) {
      const before = held.framesAsked;
      await look();
      if (held.framesAsked === before) return;
    }
  };

  const places = () => new Map(everyBox().map((el) => {
    const { x, y, width, height } = el.getBoundingClientRect();
    const { opacity, color } = getComputedStyle(el);
    return [el, [x + scrollX, y + scrollY, width, height, opacity, color].join()];
  }));
  const movedSince = (was, is) => [...is].filter(([el, at]) => was.has(el) && was.get(el) !== at).map(([el]) => el);
  const restlessNow = async () => {
    const was = places();
    await held.wait(pollMost);
    await frame();
    return new Set(movedSince(was, places()));
  };
  const holdStill = async (restless) => {
    const until = performance.now() + movingMost;
    const looping = document.getAnimations().filter(endless).map((a) => a.effect.target).filter(Boolean);
    let was = places();
    for (let still = 0; still < stillFrames; ) {
      await frame();
      const is = places();
      const moved = movedSince(was, is).filter((el) => !restless.has(el) && !looping.some((at) => at.contains(el)));
      if (moved.length && performance.now() > until) return new Set(moved);
      still = moved.length ? 0 : still + 1;
      was = is;
    }
    return new Set();
  };

  const SIDES = [['top', 'scrollTop', 'scrollHeight', 'clientHeight', 'overflowY'], ['left', 'scrollLeft', 'scrollWidth', 'clientWidth', 'overflowX']];
  const moves = (el, [side, at]) => {
    const was = el[at];
    for (const by of [1, -1]) {
      el.scrollTo({ [side]: was + by, behavior: 'instant' });
      const moved = el[at] !== was;
      el.scrollTo({ [side]: was, behavior: 'instant' });
      if (moved) return true;
    }
    return false;
  };
  const along = async (el, [side, , whole, inView]) => {
    const way = side === 'left' && getComputedStyle(el).direction === 'rtl' ? -1 : 1;
    const first = el[whole];
    for (let to = 0; ; ) {
      if (el === root && el[whole] - first > screensMost * el[inView]) return true;
      if (el !== root && to > panelScreensMost * el[inView]) return held.cut.add(el) && false;
      el.scrollTo({ [side]: way * to, behavior: 'instant' });
      await look();
      if (to >= el[whole] - el[inView]) await lateWork();
      const end = el[whole] - el[inView];
      if (to >= end) return false;
      to = Math.min(end, to + Math.max(1, el[inView] * share));
    }
  };

  const removed = [];
  const shells = new Map([[document, document.implementation.createHTMLDocument('')]]);
  shells.get(document).documentElement.remove();
  const formerParent = new Map();
  const shellOf = (el) => {
    if (!shells.has(el)) {
      const shell = shells.get(document).importNode(el, false);
      shells.set(el, shell);
      const up = el.parentNode ?? formerParent.get(el);
      if (up) shellOf(up).append(shell);
    }
    return shells.get(el);
  };
  const within = (nodes) => [...nodes].filter((node) => node.nodeType === Node.ELEMENT_NODE).flatMap((node) => [node, ...node.querySelectorAll('*')]);
  const kindOf = (el) => [el.localName, el.id, el.getAttribute('class')].join('\n');
  const keepRemoved = (records) => {
    for (const { target, removedNodes } of records) for (const node of removedNodes) formerParent.set(node, target);
    for (const { target, removedNodes, addedNodes } of records) {
      const redrawn = new Set(within(addedNodes).map(kindOf));
      for (const node of removedNodes) {
        if (node.nodeType !== Node.ELEMENT_NODE || node.isConnected) continue;
        const those = [node, ...node.querySelectorAll('*')];
        if (!those.some((el) => held.shown.has(el) && holdsText(el))) continue;
        const copy = shells.get(document).importNode(node, true);
        shellOf(target).append(copy);
        const copies = [copy, ...copy.querySelectorAll('*')];
        those.forEach((el, n) => { if (held.shown.has(el) && holdsText(el) && !redrawn.has(kindOf(el))) removed.push([el, copies[n]]); });
      }
    }
  };
  const keyOf = (el) => [el.localName, el.id, el.textContent.trim()].join('\n');
  const lostOf = () => {
    if (!removed.length) return [];
    const drawn = drawnTest();
    const drawnNow = new Set(everyBox().filter((el) => holdsText(el) && drawn(el)).map(keyOf));
    return removed.filter(([el]) => !el.isConnected && !drawnNow.has(keyOf(el))).map(([, copy]) => copy);
  };

  held.shown = new Set();
  held.cut = new Set();
  for (const a of document.getAnimations()) if (a.timeline !== document.timeline && a.effect?.target) targets.add(a.effect.target);
  markDrawn();
  const hiddenAtFirst = neverDrawn().filter(inFlow);
  const restless = await restlessNow();
  const scrolledTo = new Map(every(document).map((el) => [el, [el.scrollLeft, el.scrollTop]]));
  const removals = new MutationObserver(keepRemoved);
  removals.observe(document, { childList: true, subtree: true });
  held.passing = true;

  if (await along(root, SIDES[0])) return false;
  if (moves(root, SIDES[1]) && (await along(root, SIDES[1]))) return false;
  const drawn = drawnTest();
  for (const el of every(document).filter((el) => el !== root && drawn(el))) {
    for (const side of SIDES) {
      const [, , whole, inView, overflow] = side;
      if (el[whole] <= el[inView] + 1 || !/auto|scroll/.test(getComputedStyle(el)[overflow]) || !moves(el, side)) continue;
      el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
      await along(el, side);
    }
  }
  for (const el of neverDrawn().filter((el) => targets.has(el))) {
    el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
    await look();
  }
  await framesDrawAll();

  for (const el of every(document)) {
    const [left, top] = scrolledTo.get(el) ?? [0, 0];
    if (el !== root && (el.scrollLeft !== left || el.scrollTop !== top)) el.scrollTo({ left, top, behavior: 'instant' });
  }
  root.scrollTo({ top: 0, left: 0, behavior: 'instant' });
  await look();
  await lateWork();
  held.moving = await holdStill(restless);
  held.passing = false;
  keepRemoved(removals.takeRecords());
  removals.disconnect();
  held.lost = lostOf();
  held.reveals = hiddenAtFirst.some((el) => held.shown.has(el));
  return true;
}
"""
)

UNREAD_JS = (
    "([seenOnce, stillHidden, stillMoving]) => {"
    + WAITING_JS
    + r"""
  const { shown, cut, targets, moving, outlasting, reveals } = window.__vaultScroll;
  const drawn = drawnTest();
  const unread = window.__vaultUnread = new Map();
  for (const el of every(document.body ?? document)) {
    if (!holdsText(el)) continue;
    if (!drawn(el)) { if (shown.has(el)) unread.set(el, seenOnce); }
    else if (moving.has(el)) unread.set(el, stillMoving);
  }
  for (const el of neverDrawn()) {
    const up = [...upFrom(el)];
    if (up.some((at) => targets.has(at) && !visible(at)) || ((outlasting || reveals || up.some((at) => cut.has(at))) && inFlow(el))) unread.set(el, stillHidden);
  }
}
"""
)

OWNS_TEXT_JS = r"""
const ownsText = (el) => [...el.childNodes].some((n) => n.nodeType === Node.TEXT_NODE && /\S/.test(n.data));
"""

LOST_JS = (
    "([selector, why]) => {"
    + page_reading.LABEL_JS
    + OWNS_TEXT_JS
    + r"""
  const lost = (window.__vaultScroll?.lost ?? []).filter((el) => selector === null ? ownsText(el) : el.matches(selector));
  return lost.length ? [[label(lost[0]) + (lost.length > 1 ? ` and ${lost.length - 1} more` : ''), why]] : [];
}
"""
)

UNREAD_TEXTS_JS = (
    "() => {"
    + page_reading.LABEL_JS
    + OWNS_TEXT_JS
    + r"""
  return [...(window.__vaultUnread ?? [])].filter(([el]) => ownsText(el)).map(([el, why]) => [label(el), why]);
}
"""
)


UNREAD_OF_JS = "const unreadOf = (el) => window.__vaultUnread?.get(el);"


class UnwatchedError(Exception):
    def __init__(self, url):
        super().__init__(f"{url} was opened without scroll-reveal.py's WATCH_JS")
        self.url = url


class Revealed(typing.NamedTuple):
    looping: int
    unread: list

    @property
    def reasons(self):
        return _reasons(self.unread)


def _reasons(unread):
    return [f"{label}: {why}" for label, why in unread]


def tally(unread, found, width):
    for one in found:
        unread.setdefault(tuple(one), set()).add(width)


def _scroll(page):  # ruling:R929-1
    watched = page.evaluate(WATCHED_JS, [POLL_MOST_MS, WAIT_MOST_MS, TIMER_LATE_MS])
    if watched is None:
        raise UnwatchedError(page.url)
    if not watched:
        return 0
    if not page.evaluate(
        THROUGH_JS,
        [
            STOP_SHARE,
            conditions.SCREENS_MOST,
            PANEL_SCREENS_MOST,
            WAIT_MOST_MS,
            HIDDEN_WAIT_MOST_MS,
            POLL_MOST_MS,
            MOVING_MOST_MS,
            STILL_FRAMES,
        ],
    ):
        raise conditions.endless()
    looping = conditions.settle(page)
    page.evaluate(UNREAD_JS, [SEEN_ONCE, STILL_HIDDEN, STILL_MOVING])
    return looping


def any_unread(page):
    return page.evaluate("() => !!window.__vaultUnread?.size")


def lost(page, selector):
    return page.evaluate(LOST_JS, [selector, SEEN_ONCE])


def lost_with_role(page, role):
    native = NATIVE_ROLES.get(role)
    return lost(page, f'[role="{role}"]' + (f", {native}" if native else ""))


def through(page, looping=0):
    looping = max(looping, _scroll(page))
    return Revealed(looping, page.evaluate(UNREAD_TEXTS_JS) + lost(page, None))


def load_revealed(page, url, width, heights, **view):
    return through(page, conditions.load_drawn(page, url, width, heights, **view))


def open_watched(browser, url, *, init_scripts=(), **options):
    return conditions.open_page(
        browser, url, init_scripts=(WATCH_JS, *init_scripts), **options
    )


@contextlib.contextmanager
def open_revealed(browser, url, *, wait=None, **options):  # ruling:R1068-1
    with open_watched(browser, url, **options) as page:
        if wait:
            page.wait_for_selector(wait)
        yield page, through(page, conditions.settle_drawn(page))


def held_back(verdict, unread, held="not judged"):  # ruling:R1068-1
    return held if unread and verdict == "pass" else verdict


def _read_each_through(walk, page, read):
    late = []

    def scrolled(page, *opened):
        late.extend(u for u in through(page).unread if u not in late)
        return read(page, *opened)

    readings, unopened = walk(page, scrolled)
    return readings, unopened, late


def _each_held_open(page, read):
    def held(page, opened):
        page.evaluate(details.SCOPE_JS, opened)
        reading = read(page, opened)
        page.evaluate(details.UNSCOPE_JS)
        return reading

    return details.read_each_opened(page, held)


def read_each_opened(page, read):
    return _read_each_through(_each_held_open, page, read)


def read_each_scoped(page, read):
    def settled(page):
        conditions.settle(page)
        return read(page)

    readings, unopened, late = _read_each_through(
        details.read_each_scoped, page, settled
    )
    return readings, unopened + _reasons(late)


def listed(unread, names=("subject", "why")):
    return [
        {**dict(zip(names, key, strict=True)), "widths": sorted(widths)}
        for key, widths in sorted(unread.items())
    ]


def listed_lines(unread):
    lines = ["text not judged:"] if unread else []
    for u in unread:
        load = u.get("load", "page")
        where = "" if load == "page" else f" ({load})"
        widths = ", ".join(map(str, u["widths"]))
        lines.append(f"  {u['subject']}{where}: {u['why']} (at {widths} px)")
    return lines
