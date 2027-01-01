import functools
import json
import os
import sys
import re

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

answering = siblings.load(HERE, "access-answers.py")
conditions = siblings.load(HERE, "conditions.py")
details = siblings.load(HERE, "drive-details.py")
prelude = siblings.load(HERE, "access-page.py")
rule_table = siblings.load(HERE, "rule-table.py")
sheets = siblings.load(HERE, "sheets.py")
reveal = siblings.load(HERE, "scroll-reveal.py")

TABLE = os.path.join(HERE, "check-access-pointer.table")
SEP = " | "
FLOOR = re.compile(r"(\d+(?:\.\d+)?)px")
QUESTION = (
    "vault.coarse-target",
    "targets sized for the pointer (WCAG 2.5.5, web.dev)",
)


TableError = rule_table.TableError


def parse_table(text, least):
    found = None
    for n, line in rule_table.lines(text):
        fields = [f.strip() for f in line.split(SEP)]
        if len(fields) != 3 or fields[:2] != [QUESTION[0], "coarse"]:
            raise TableError(
                f"line {n}: want {QUESTION[0]} | coarse | <n>px, got {line!r}"
            )
        m = FLOOR.fullmatch(fields[2])
        if not m:
            raise TableError(
                f"line {n}: coarse wants a value like 44px, got {fields[2]!r}"
            )
        if found is not None:
            raise TableError(f"line {n}: a second coarse line")
        floor = float(m.group(1))
        if floor < least:
            raise TableError(
                f"line {n}: coarse may not be under vault.target-size's {least:g}px, got {fields[2]!r}"
            )
        found = floor
    if found is None:
        raise TableError("no coarse line")
    return found


TARGETS_JS = r"""
const resting = restingStops();
const targets = () => pointerTargets((el) => !inScope(el) || resting.some((r) => r.contains(el)));
const tapBox = (el) => {
  const wrap = [...(el.labels || [])].find((l) => l.contains(el));
  return (wrap || el).getBoundingClientRect();
};
const sized = (r) => `${Math.round(r.width)}x${Math.round(r.height)}`;
"""

COARSE_JS = (
    TARGETS_JS
    + r"""
return targets().filter((el) => !inText(el)).flatMap((el) => {
  const r = tapBox(el);
  return r.width < FLOOR - PX_SLACK || r.height < FLOOR - PX_SLACK
    ? [{ subject: label(el), detail: `is ${sized(r)} px under a coarse pointer; ${FLOOR}x${FLOOR} px needed` }] : [];
});
"""
)

FINE_JS = (
    TARGETS_JS
    + sheets.HOLD_CSS_JS
    + r"""
const POINTER_MEDIA = /\b(any-)?(pointer|hover)\b/;
const els = targets();
const before = els.map(tapBox);
holdCss('*, *::before, *::after { transition: none !important }');
const unread = [];
const turned = [];
const off = (media) => {
  if (!media || !POINTER_MEDIA.test(media.mediaText)) return;
  turned.push([media, media.mediaText]);
  media.mediaText = 'not all';
};
const walkRules = (rules) => {
  for (const rule of rules) {
    if (rule instanceof CSSImportRule) {
      off(rule.media);
      if (rule.styleSheet) walkSheet(rule.styleSheet);
      continue;
    }
    if (rule instanceof CSSMediaRule) off(rule.media);
    if (rule.cssRules) walkRules(rule.cssRules);
  }
};
const walkSheet = (sheet) => {
  off(sheet.media);
  let rules;
  try { rules = sheet.cssRules; } catch (e) { unread.push(sheet.href); return; }
  walkRules(rules);
};
for (const sheet of [...document.styleSheets, ...document.adoptedStyleSheets]) walkSheet(sheet);
const faults = [];
els.forEach((el, i) => {
  const was = before[i], now = tapBox(el);
  if (was.width < now.width - PX_SLACK || was.height < now.height - PX_SLACK) {
    faults.push({ subject: label(el), detail: `is ${sized(was)} px under a fine pointer, smaller than the ${sized(now)} px it is given with its pointer and hover media rules off` });
  }
});
for (const [media, text] of turned) media.mediaText = text;
return { faults, unread };
"""
)


def judged(page, pointer, script):
    if pointer == "coarse":
        return answering.Judged(page.evaluate(script(COARSE_JS)), [], [], [])
    got = page.evaluate(script(FINE_JS))
    notes = [
        f"the style sheet {href} cannot be read, as another site's cannot without CORS, so its pointer and hover rules were left on"
        for href in got["unread"]
    ]
    return answering.Judged(got["faults"], [], [], notes)


def run(browser, at):
    consts = f"const FLOOR = {json.dumps(at.pointer_floor)};\n"

    def script(body):
        return prelude.labelled_js(consts + f"() => {{\n{body}\n}}")

    found, looping = [], 0
    for name, width, _ in conditions.VIEWPORTS:
        mine = answering.unjudged()
        for pointer in conditions.POINTERS:
            with conditions.open_page(
                browser,
                at.url,
                pointer=pointer,
                width=width,
                timeout=at.timeout,
                init_scripts=(reveal.WATCH_JS,),
            ) as page:
                looping = max(looping, reveal.settle_revealed(page))
                mine.unmeasured.extend(reveal.unread_reasons(page))
                states = [judged(page, pointer, script)]
                late = []
                panel = functools.partial(judged, pointer=pointer, script=script)
                opened, unread = details.read_each_scoped(
                    page, reveal.revealing(panel, late)
                )
                states += [*opened, answering.Judged([], unread + late, [], [])]
                for state in states:
                    for into, got in zip(mine, state, strict=True):
                        into.extend(got)
        found.append((name, {QUESTION[0]: mine}))
    return found, looping
