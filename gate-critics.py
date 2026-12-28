#!/usr/bin/env python3
"""Usage: python3 gate-critics.py <round folder> [--pass <n>]

Runs a design round's three gate critics on gate/look.txt, or gate/look-<n>.txt, each a confined child that has only its
own folder and the tools that read it. design-round's references/gate-check.md §3 says when.

Before any child starts, it puts in the folder what the pass's questions need, and refuses the run where one is missing:
NEEDS gives each question's, and a project's own question needs its rules. It makes the markup facts
and state shots itself (critic-facts.py), and copies the rest from <candidate>/: the images gate/plain-round.json lists,
parts/key*, sheet/, look/*/, exempt.txt and hidden-text.txt.

It reads gate/plain-round.json (plain-critic.py) and gate/gate-round.json, whose paths are from the round folder:

  { "brief": <file>, "brief_delta": <file or null>, "motion_kinds": <file or null>,
    "copy_bans": <file or null>, "project_rules": [<file>],
    "examples": <critic-examples.js's output, or null>,
    "pages": { <candidate>: <its page: a path, or a url> },
    "not_made": { <candidate>: { <question id>: <why the candidate has nothing for it> } },
    "by_hand": [<question id>] }

Three kinds of question stay with subagents, listed in gate/hand[-<n>].txt, and the confined critics are not asked them:
one BY_HAND_WHERE_COUNTED names, where critic-facts.py counts that part on a candidate's page; one "by_hand" names, for
what the page builds by script or shows only while it plays; and one neither NEEDS nor IMAGES_ALONE names.

It writes gate/critic-a[-<n>].json, -b and -c, for gate.js tally. A critic already written is skipped, so a rerun
resumes. PLAIN_CRITIC_WORK moves the children's folders from .claude/tmp/plain-critic.

Exits 0 done / 1 refused or a child failed, saying why / 2 bad usage.
"""

import argparse
import pathlib
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from critic_round import (
    VAULT,
    RefusedError,
    child_folder,
    ensure_canary,
    images_of,
    read,
    read_round,
    recall,
    runner,
    tokens_of,
)

SCRIPTS = VAULT / "plugin/skills/design-round/scripts"
PROMPT = VAULT / "plugin/skills/design-round/references/gate-critic-prompt.md"
REPLY = "\nReply with only that JSON object in a ```json fence, and nothing after it.\n"
SHARED = {
    "brief": "brief.md",
    "brief_delta": "brief-delta.md",
    "motion_kinds": "motion-kinds.md",
    "copy_bans": "copy-bans.md",
}
RULES = "project-rules.md"
FIELDS = (*SHARED, "project_rules", "examples", "pages", "not_made", "by_hand")
IMAGES = "shots/*"
FACTS = "facts/"
MARKUP = "facts/markup.txt"
STATES = "facts/states-*.png"
MOTION = "motion/sheet-*.png"
NEEDS = {
    "vault.affordance": ("parts/key.txt", "parts/key-*.png"),
    "vault.alignment-lines-look": (MARKUP,),
    "vault.auth-paste-look": (MARKUP,),
    "vault.chart-carried": ("exempt.txt",),
    "vault.choice-control": (MARKUP,),
    "vault.contacts-look": ("look/contacts*/sheet-*.png",),
    "vault.curves-look": ("look/b*/sheet-*.png",),
    "vault.dialog-default-look": (MARKUP,),
    "vault.disabled-legibility": (MARKUP,),
    "vault.disabled-look": (MARKUP, STATES),
    "vault.drafts-kept": ("look/settled/*.png",),
    "vault.drag-alternative": (MARKUP,),
    "vault.end-frame": ("look/settled/end-*.png", "look/settled/asset-*.png"),
    "vault.exit-warning-look": (MARKUP,),
    "vault.flow-look": (MOTION,),
    "vault.focus-colour": (STATES,),
    "vault.form-help": (MARKUP,),
    "vault.generated-content-look": (MARKUP,),
    "vault.help-button-target": (MARKUP,),
    "vault.icon-use": (MARKUP,),
    "vault.keep-answers": (MARKUP,),
    "vault.kept-breaks": (MARKUP,),
    "vault.lang-parts-look": (MARKUP,),
    "vault.motion-frequency-look": (MOTION,),
    "vault.motion-input": (MARKUP,),
    "vault.motion-purpose": (MOTION,),
    "vault.once-only-back": (MARKUP,),
    "vault.one-thing-per-page": (MARKUP,),
    "vault.redundant-entry": (MARKUP,),
    "vault.shadow-meaning": (MARKUP,),
    "vault.sheet-grabber": (MARKUP,),
    "vault.sign-in": (MARKUP,),
    "vault.table-markup-look": (MARKUP,),
    "vault.text-spacing-reveal": ("hidden-text.txt",),
    "vault.text-style-count": (MARKUP, RULES),
    "vault.time-limit-look": (MARKUP,),
    "vault.whole-target-look": (STATES,),
}
IMAGES_ALONE = frozenset(
    f"vault.{name}"
    for name in (
        "alignment-break",
        "badge-kind",
        "baked-ui-look",
        "bar-overflow",
        "borrowing",
        "button-icon",
        "button-place",
        "card-image-tint",
        "card-type",
        "carousel-use",
        "colour-look",
        "component-swap",
        "count-badge",
        "destructive-action",
        "filter-bar",
        "filter-drawer",
        "filter-panel",
        "glass-dimming",
        "gradient-function",
        "grid-ornament",
        "headline-plain-look",
        "high-stakes",
        "icon-fill",
        "illustration-detail",
        "image-earns",
        "imagery-colour",
        "inverse-surface-look",
        "map-list",
        "offer-deadline",
        "optical-icon",
        "pane-split",
        "pixel-image-kind",
        "primary-action",
        "region-ground",
        "render-palette-look",
        "rtl-icons",
        "sibling-emphasis",
        "stack-order",
        "surface-layers",
        "table-narrow-form",
        "text-case",
        "type-width",
        "vibrating-edge",
        "zebra-rows",
    )
)
BY_HAND_WHERE_COUNTED = {
    "vault.auth-paste-look": "passwords",
    "vault.dialog-default-look": "dialogs",
    "vault.form-help": "forms",
    "vault.keep-answers": "forms",
    "vault.motion-input": "motion_input",
    "vault.once-only-back": "forms",
    "vault.one-thing-per-page": "forms",
    "vault.redundant-entry": "forms",
    "vault.sign-in": "passwords",
    "vault.time-limit-look": "limits",
}
QUESTION = re.compile(r"^\d+\. ([\w-]+\.[\w-]+)(?: \([^)]*\))?:")
EXAMPLES = re.compile(r"^## Critic (\w)\n(.*?)(?=^## Critic |\Z)", re.M | re.S)
# https://github.com/lucmoseley/design-vault/blob/main/plugin/skills/design-round/scripts/gate.js
CLASH_QUOTES = 2
GROUP = runner.GATE_GROUP
SHEETS = runner.SHEETS_PER_DISPATCH


def entries_of(text):
    out, at = {}, None
    for line in text.splitlines():
        asked = QUESTION.match(line)
        if asked:
            at = out[asked[1]] = [line]
        elif at is not None and line.startswith("   "):
            at.append(line)
        else:
            at = None
    return {q: "\n".join(lines) for q, lines in out.items()}


def read_inputs(folder, told):
    given = read(folder / "gate/gate-round.json")
    missing = [f for f in FIELDS if f not in given]
    if missing:
        raise RefusedError(f"gate/gate-round.json has no {', '.join(missing)}")
    if not given["brief"]:
        raise RefusedError("gate/gate-round.json gives no brief")
    named = [given[f] for f in (*SHARED, "examples") if given[f]]
    gone = [f for f in (*named, *given["project_rules"]) if not (folder / f).is_file()]
    if gone:
        raise RefusedError(f"gate/gate-round.json: {folder / gone[0]} is missing")
    unnamed = [c for c in told["candidates"] if c not in given["pages"]]
    if told["asset"] == "web-surface" and unnamed:
        raise RefusedError(f"gate/gate-round.json gives no page for {unnamed[0]}")
    return given


def needs_of(q):
    if q in NEEDS:
        return NEEDS[q]
    if q in IMAGES_ALONE:
        return ()
    return None if q.startswith("vault.") else (RULES,)


def make_facts(folder, name, page, end):
    out = folder / name / f"facts{end}"
    shutil.rmtree(out, ignore_errors=True)
    at = page if "://" in page else str(folder / page)
    cmd = [sys.executable, SCRIPTS / "critic-facts.py", at, "--out", out]
    made = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if made.returncode:
        raise RefusedError(
            f"{name}: critic-facts.py exited {made.returncode}: {(made.stderr or made.stdout).strip()}"
        )
    return read(out / "facts.json")["counts"]


def is_shot(folder, name, image):
    top = (
        image.relative_to(folder / name).parts[0]
        if image.is_relative_to(folder / name)
        else ""
    )
    return top not in ("sheet", "look", "parts") and not top.startswith("facts")


def by_hand(questions, counts, named):
    return [
        q
        for q in questions
        if q in named
        or needs_of(q) is None
        or any(
            c[BY_HAND_WHERE_COUNTED[q]]
            for c in counts.values()
            if q in BY_HAND_WHERE_COUNTED
        )
    ]


def sheets_of(folder, name, listed):
    count = 0
    for entry in listed:
        path = folder / entry
        if path.name == "slices.json":
            count += sum(d["sheets"] for d in read(path)["devices"])
        elif is_shot(folder, name, path):
            count += 1
    return count + sum(1 for d in ("sheet", "look") for _ in _pngs(folder / name / d))


def _pngs(folder):
    return folder.rglob("sheet-*.png") if folder.is_dir() else ()


def groups_of(sheets):
    out = []
    for name, count in sheets.items():
        last = out[-1] if out else None
        if (
            last
            and len(last) < GROUP
            and sum(sheets[n] for n in last) + count <= SHEETS
        ):
            last.append(name)
        else:
            out.append([name])
    return out


def copy_globs(source, out, globs):
    for g in globs:
        for f in sorted(source.glob(g)):
            to = out / f.relative_to(source)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, to)


def fill_candidate(folder, name, listed, out, *, needs, reasons, end):
    (out / "shots").mkdir(parents=True)
    images = [i for i in images_of(folder, name, listed) if is_shot(folder, name, i)]
    for n, image in enumerate(images, 1):
        shutil.copy(image, out / "shots" / f"{n:02d}-{image.name}")
    source = folder / name
    copy_globs(source, out, [n for n in needs if not n.startswith((MOTION, FACTS))])
    for need in needs:
        if need.startswith(FACTS):
            copy_globs(
                source / f"facts{end}", out / "facts", [need.removeprefix(FACTS)]
            )
    if MOTION in needs or not images:
        for f in sorted(source.glob("sheet/sheet-*.png")):
            (out / "motion").mkdir(exist_ok=True)
            shutil.copy(f, out / "motion" / f.name)
    if reasons:
        text = "".join(f"- {q}: {why}\n" for q, why in reasons.items())
        (out / "not-made.txt").write_text(text)


def missing_inputs(work, questions, reasons):
    return [
        f"{name}: {q} needs {need}"
        for name, given in reasons.items()
        for q in questions
        if q not in given
        for need in needs_of(q)
        if not any((work if need == RULES else work / name).glob(need))
    ] + [
        f"{name} has no image"
        for name in reasons
        if not any(any((work / name).glob(g)) for g in (IMAGES, MOTION))
    ]


def fill(folder, told, given, work, *, group, asked, letter, end):
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    (work / "look.txt").write_text("\n".join(asked.values()) + "\n")
    for field, name in SHARED.items():
        if given[field]:
            shutil.copy(folder / given[field], work / name)
    if given["project_rules"]:
        rules = [(folder / f).read_text() for f in given["project_rules"]]
        (work / RULES).write_text("\n\n".join(rules))
    stand_ins = "".join(f"- {line}\n" for line in told["stand_ins"]) or "none\n"
    (work / "stand-ins.md").write_text(stand_ins)
    if given["examples"]:
        dealt = dict(EXAMPLES.findall((folder / given["examples"]).read_text()))
        if letter in dealt:
            (work / "examples.md").write_text(dealt[letter])
    reasons = {
        name: {q: w for q, w in given["not_made"].get(name, {}).items() if q in asked}
        for name in group
    }
    for name in group:
        fill_candidate(
            folder,
            name,
            told["candidates"][name],
            work / name,
            needs={n for q in asked if q not in reasons[name] for n in needs_of(q)},
            reasons=reasons[name],
            end=end,
        )
    missing = missing_inputs(work, asked, reasons)
    if missing:
        raise RefusedError("no critic was run: " + "; ".join(missing))


def parts_of(folder, name):
    return [p["id"] for p in read(folder / name / "parts/parts.json")["parts"]]


def is_answer(a):
    return (
        isinstance(a, dict)
        and str(a.get("answer", "")).lower() in runner.LOOKED
        and bool(str(a.get("evidence") or "").strip())
    )


def is_clash(c, parts):
    quotes = c.get("quotes") if isinstance(c, dict) else None
    return (
        isinstance(quotes, list)
        and len(quotes) == CLASH_QUOTES
        and all(isinstance(q, str) and q.strip() for q in quotes)
        and (c.get("candidate") is None or c["candidate"] in parts)
    )


def unanswered(reply, asked, parts):
    given = reply.get("answers")
    if not isinstance(given, dict):
        return ["answers is not an object of candidates"]
    out = [f"{name}: not in the round" for name in given if name not in parts]
    for name, ids in parts.items():
        mine = given.get(name) if isinstance(given.get(name), dict) else {}
        out += [f"{name} {q}: not asked" for q in mine if q not in asked]
        for q in asked:
            a = mine.get(q)
            if q == runner.PARTS_QUESTION:
                rows = a.get("parts") if isinstance(a, dict) else None
                rows = rows if isinstance(rows, dict) else {}
                out += [f"{name} {q} {p}" for p in ids if not is_answer(rows.get(p))]
                out += [f"{name} {q} {p}: not on the key" for p in rows if p not in ids]
            elif not is_answer(a):
                out.append(f"{name} {q}")
    clashes = reply.get("clashes")
    if not isinstance(clashes, list):
        return [*out, "clashes is not a list"]
    return out + [
        f"clash {n}" for n, c in enumerate(clashes, 1) if not is_clash(c, parts)
    ]


def lowered(answer):
    if "parts" not in answer:
        return answer | {"answer": answer["answer"].lower()}
    parts = {p: lowered(a) for p, a in answer["parts"].items()}
    return {"unlisted": [], **answer, "parts": parts}


def run_critic(works, *, model, asked, parts):
    whole, tokens = {"answers": {}, "clashes": []}, 0
    for group, work in works:
        mine = {name: parts[name] for name in group}
        ok = recall.child(
            work,
            PROMPT.read_text() + REPLY,
            "answers",
            model=model,
            valid=lambda reply, mine=mine: unanswered(reply, asked, mine),
        )
        if not ok:
            return None
        reply = recall.load_json(work / "result.json")["parsed"]
        for name, answers in reply["answers"].items():
            whole["answers"][name] = {q: lowered(a) for q, a in answers.items()}
        whole["clashes"] += reply["clashes"]
        tokens += tokens_of(work)
    return whole, tokens


def write_by_hand(gate, end, entries, left):
    out = gate / f"hand{end}.txt"
    out.unlink(missing_ok=True)
    if left:
        out.write_text("\n".join(entries[q] for q in left) + "\n")
        print(
            f"{len(left)} question(s) need the page driven, so stay with subagents: {', '.join(left)}. Dispatch three on"
            f" {out}, their answers in gate/critic-a{end}-hand.json, -b and -c (gate-check.md §3)"
        )


def run(folder, n):
    told = read_round(folder)
    inputs = read_inputs(folder, told)
    end = f"-{n}" if n else ""
    listed = folder / f"gate/look{end}.txt"
    if not listed.is_file():
        raise RefusedError(f"{listed} is missing")
    entries = entries_of(listed.read_text())
    if not entries:
        raise RefusedError(f"{listed} lists no question")
    names = list(told["candidates"])
    counts = {}
    if told["asset"] == "web-surface":
        counts = {c: make_facts(folder, c, inputs["pages"][c], end) for c in names}
    left = by_hand(entries, counts, inputs["by_hand"])
    asked = {q: text for q, text in entries.items() if q not in left}
    gate = folder / "gate"
    write_by_hand(gate, end, entries, left)
    if not asked:
        return
    affords = runner.PARTS_QUESTION in asked
    owed = {
        c: gate / f"critic-{c}{end}.json"
        for c in runner.GATE_CRITICS
        if not (gate / f"critic-{c}{end}.json").exists()
    }
    groups = groups_of(
        {c: sheets_of(folder, c, listed) for c, listed in told["candidates"].items()}
    )
    works = {c: [] for c in owed}
    for letter in owed:
        for group in groups:
            work = child_folder(told, "-".join(group), f"gate{end} {letter}")
            fill(
                folder,
                told,
                inputs,
                work,
                group=group,
                asked=asked,
                letter=letter,
                end=end,
            )
            works[letter].append((group, work))
    parts = {c: parts_of(folder, c) if affords else [] for c in names}
    ensure_canary(told["model"])
    with ThreadPoolExecutor(recall.JOBS) as pool:
        jobs = {
            c: pool.submit(
                run_critic, works[c], model=told["model"], asked=asked, parts=parts
            )
            for c in owed
        }
    failed = [c for c, job in jobs.items() if job.result() is None]
    for c, job in jobs.items():
        if c not in failed:
            whole, tokens = job.result()
            recall.dump(owed[c], whole)
            print(f"{owed[c]}: {len(asked)} question(s), {tokens} tokens")
    if failed:
        raise RefusedError(f"critic {', '.join(failed)} failed: run it again")


def main(argv):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("folder", type=pathlib.Path)
    ap.add_argument("--pass", dest="n", type=int, help="gate/look-<n>.txt's pass")
    args = ap.parse_args(argv)
    try:
        run(args.folder.resolve(), args.n)
    except RefusedError as e:
        print(f"gate-critics.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
