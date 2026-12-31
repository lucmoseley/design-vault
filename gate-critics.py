#!/usr/bin/env python3
"""Usage: python3 gate-critics.py <round folder> [--pass <n>]
       python3 gate-critics.py <round folder> --recheck <n> --fault <candidate>:<id>... [--note <file>] [--again]
       python3 gate-critics.py <round folder> --named <n>

Runs a design round's gate critics, each a confined child that has only its own folder and the tools that read it.
design-round's references/gate-check.md §3, §5 and §5a say when.

The first form asks one critic the questions of gate/look.txt, or gate/look-<n>.txt.

Before any child starts, it puts in the folder what the pass's questions need, and refuses the run where one is missing:
gate_needs.py's NEEDS gives each question's, and a project's own question needs its rules. It makes the markup facts
and state shots itself (critic-facts.py), and copies the rest from <candidate>/: the images gate/plain-round.json lists bar slices-reduced/'s,
parts/key*, look/*/, exempt.txt and hidden-text.txt, and sheet/ where a project's own question is asked or there is
no other image.

It reads gate/plain-round.json (plain-critic.py) and gate/gate-round.json, whose paths are from the round folder:

  { "brief": <file>, "brief_delta": <file or null>, "motion_kinds": <file or null>,
    "copy_bans": <file or null>, "project_rules": [<file>],
    "examples": <critic-examples.js's output, or null>,
    "pages": { <candidate>: <its page: a path, or a url> },
    "not_made": { <candidate>: { <question id>: <why the candidate has nothing for it> } },
    "by_hand": [<question id>],
    "date": <the day the round shows its pages on, YYYY-MM-DD, or null> }

Three kinds of question stay with subagents, listed in gate/hand[-<n>].txt, and the confined critic is not asked them:
one BY_HAND_WHERE_COUNTED names, where critic-facts.py counts that part on a candidate's page; one "by_hand" names, for
what the page builds by script or shows only while it plays; and a vault question NEEDS does not name.

It writes gate/critic-a[-<n>].json for gate.js tally.

--recheck asks three critics whether each fault is gone and whether the change left the rest of the look questions no
worse. Each gets every fixed candidate's renders from <candidate>/before-<n>/ and from <candidate>/ as they are now, the
questions of every gate/look[-<n>].txt, and --note's file, which a vault.affordance fault needs. A fault gate/answered.json
holds is asked only where it says it cannot be measured. A fault on a gate/hand[-<n>].txt needs the page driven, so is
written to gate/hand-recheck-<n>.txt for subagents and not asked. It writes gate/recheck-<n>[-again]-a.json, -b and -c
for gate.js recheck.

--named asks a blind reader whether each fault the founder named is gone, on the same confined children. It reads
gate/plain-round.json and gate/named.json:

  { "faults": [{ "candidate": <name>, "id": <one line>, "fault": <one line>, "where": <one line>,
    "before": <folder from the round folder with the renders of the page he named it on, laid out as the candidate's>,
    "opposite": <for a spacing fault, the opposite fault in one line; else null> }] }

Two readers see the two versions as one and two, in both orders. A fault is confirmed gone where both say only the old
version has it, unless both also say only the new one has its opposite. It writes gate/named-<n>.json, <n> from 1 to 3, the
first check and two re-checks.

No form runs a critic whose file is there, save --named where gate/named.json's faults have changed since it was written. PLAIN_CRITIC_WORK moves the children's folders from .claude/tmp/plain-critic.

Exits 0 done / 1 refused or a child failed, saying why / 2 bad usage.
"""

import argparse
import functools
import json
import pathlib
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

from critic_round import (
    KINDS,
    VAULT,
    RefusedError,
    child_folder,
    ensure_canary,
    images_of,
    owe_round,
    check_project,
    read,
    read_round,
    recall,
    runner,
    tokens_of,
)

from gate_inputs import make_facts
from gate_needs import (
    BY_HAND_WHERE_COUNTED,
    FACTS,
    IMAGES,
    MOTION,
    RULES,
    needs_of,
)

PROMPT = VAULT / "plugin/skills/design-round/references/gate-critic-prompt.md"
RECHECK_PROMPT = PROMPT.with_name("recheck-critic-prompt.md")
RECHECKERS = "abc"  # #193
NAMED_PROMPT = PROMPT.with_name("named-reader-prompt.md")
# measured: 15 of 24 known fixes read gone, 0 of 23 colour-only copies, #999
NAMED_ORDERS = (("before", "after"), ("after", "before"))  # ruling:R1013-1
NAMED_READER = "claude-sonnet-5-6"
# guess, #91: the first check and two re-checks
NAMED_TRIES = 3
NAMED_VOTES = {
    "{old}_only": "gone",
    "{new}_only": "added",
    "both_{old}_worse": "eased",
    "both_{new}_worse": "worse",
    "both_equal": "same",
    "neither": "neither",
}
OTHERS = "others"
CANNOT_MEASURE = "cannot measure"
REPLY = "\nReply with only that JSON object in a ```json fence, and nothing after it.\n"
SHARED = {
    "brief": "brief.md",
    "brief_delta": "brief-delta.md",
    "motion_kinds": "motion-kinds.md",
    "copy_bans": "copy-bans.md",
}
FIELDS = (
    *SHARED,
    "project_rules",
    "examples",
    "pages",
    "not_made",
    "by_hand",
    "date",
)
QUESTION = re.compile(r"^\d+\. ([\w-]+\.[\w-]+)(?: \([^)]*\))?:")
# https://github.com/lucmoseley/design-vault/blob/main/plugin/skills/design-round/scripts/gate.js
CLASH_QUOTES = 2
CRITIC = "a"  # ruling:R963-1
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
    inputs = read(folder / "gate/gate-round.json")
    missing = [f for f in FIELDS if f not in inputs]
    if missing:
        raise RefusedError(f"gate/gate-round.json has no {', '.join(missing)}")
    if not inputs["brief"]:
        raise RefusedError("gate/gate-round.json gives no brief")
    named = [inputs[f] for f in (*SHARED, "examples") if inputs[f]]
    gone = [f for f in (*named, *inputs["project_rules"]) if not (folder / f).is_file()]
    if gone:
        raise RefusedError(f"gate/gate-round.json: {folder / gone[0]} is missing")
    unnamed = [c for c in told["candidates"] if c not in inputs["pages"]]
    if told["asset"] == "web-surface" and unnamed:
        raise RefusedError(f"gate/gate-round.json gives no page for {unnamed[0]}")
    return inputs


def is_shot(folder, name, image):
    top = (
        image.relative_to(folder / name).parts[0]
        if image.is_relative_to(folder / name)
        else ""
    )
    return top not in (
        "sheet",
        "look",
        "parts",
        "slices-reduced",
    ) and not top.startswith("facts")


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


def sheets_of(folder, name, listed, needs=()):
    count = 0
    for entry in listed:
        path = folder / entry
        if is_shot(folder, name, path):
            if path.name == "slices.json":
                count += sum(d["sheets"] for d in read(path)["devices"])
            else:
                count += 1
    if "parts/key-*.png" in needs:
        count += sum(1 for _ in (folder / name / "parts").glob("key-*-opened-*.png"))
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


def fill_candidate(folder, name, listed, out, *, needs, reasons, ends, motion=False):
    (out / "shots").mkdir(parents=True)
    images = [i for i in images_of(folder, name, listed) if is_shot(folder, name, i)]
    for n, image in enumerate(images, 1):
        shutil.copy(image, out / "shots" / f"{n:02d}-{image.name}")
    source = folder / name
    copy_globs(source, out, [n for n in needs if not n.startswith(FACTS)])
    for need in needs:
        if need.startswith(FACTS):
            for end in ends:
                copy_globs(
                    source / f"facts{end}", out / "facts", [need.removeprefix(FACTS)]
                )
    project_asked = RULES in needs
    if motion or project_asked or not images:
        for f in sorted(source.glob("sheet/sheet-*.png")):
            (out / "motion").mkdir(exist_ok=True)
            shutil.copy(f, out / "motion" / f.name)
    if reasons:
        text = "".join(f"- {q}: {why}\n" for q, why in reasons.items())
        (out / "not-made.txt").write_text(text)


def missing_inputs(work, questions, reasons, shared=None):
    return [
        f"{name}: {q} needs {need}"
        for name, not_made in reasons.items()
        for q in questions
        if q not in not_made
        for need in needs_of(q)
        if not any((shared or work if need == RULES else work / name).glob(need))
    ] + [
        f"{name} has no image"
        for name in reasons
        if not any(any((work / name).glob(g)) for g in (IMAGES, MOTION))
    ]


def fill_round(folder, told, inputs, work, *, asked):
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    (work / "look.txt").write_text("\n".join(asked.values()) + "\n")
    for field, name in SHARED.items():
        if inputs[field]:
            shutil.copy(folder / inputs[field], work / name)
    if inputs["project_rules"]:
        rules = [(folder / f).read_text() for f in inputs["project_rules"]]
        (work / RULES).write_text("\n\n".join(rules))
    stand_ins = "".join(f"- {line}\n" for line in told["stand_ins"]) or "none\n"
    (work / "stand-ins.md").write_text(stand_ins)


def unmade_of(inputs, name, asked):
    reasons = inputs["not_made"].get(name, {})
    return {q: why for q, why in reasons.items() if q in asked}


def needed(asked, reasons):
    return {n for q in asked if q not in reasons for n in needs_of(q) or ()}


def fill(folder, told, inputs, work, *, group, asked, end):
    fill_round(folder, told, inputs, work, asked=asked)
    if inputs["examples"]:
        dealt = (folder / inputs["examples"]).read_text()
        if dealt:
            (work / "examples.md").write_text(dealt)
    reasons = {name: unmade_of(inputs, name, asked) for name in group}
    for name in group:
        fill_candidate(
            folder,
            name,
            told["candidates"][name],
            work / name,
            needs=needed(asked, reasons[name]),
            reasons=reasons[name],
            ends=(end,),
        )
    missing = missing_inputs(work, asked, reasons)
    if missing:
        raise RefusedError("no critic was run: " + "; ".join(missing))


def parts_of(folder, name):
    return [p["id"] for p in read(folder / name / "parts/parts.json")["parts"]]


def is_line(text):
    return isinstance(text, str) and bool(text.strip()) and "\n" not in text.strip()


def is_answer(a):
    return (
        isinstance(a, dict)
        and str(a.get("answer", "")).lower() in runner.LOOKED
        and is_line(a.get("evidence"))
    )


def is_clash(c, parts):
    quotes = c.get("quotes") if isinstance(c, dict) else None
    return (
        isinstance(quotes, list)
        and len(quotes) == CLASH_QUOTES
        and all(isinstance(q, str) and q.strip() for q in quotes)
        and "candidate" in c
        and (c["candidate"] is None or c["candidate"] in parts)
    )


def unanswered(reply, asked, parts):
    answers = reply.get("answers")
    if not isinstance(answers, dict):
        return ["answers is not an object of candidates"]
    out = [f"{name}: not in the round" for name in answers if name not in parts]
    for name, ids in parts.items():
        mine = answers.get(name) if isinstance(answers.get(name), dict) else {}
        out += [f"{name} {q}: not asked" for q in mine if q not in asked]
        for q in asked:
            a = mine.get(q)
            if q == runner.PARTS_QUESTION:
                rows = a.get("parts") if isinstance(a, dict) else None
                rows = rows if isinstance(rows, dict) else {}
                out += [f"{name} {q} {p}" for p in ids if not is_answer(rows.get(p))]
                out += [f"{name} {q} {p}: not on the key" for p in rows if p not in ids]
                extra = a.get("unlisted", []) if isinstance(a, dict) else []
                if not isinstance(extra, list) or not all(map(is_line, extra)):
                    out.append(f"{name} {q}: unlisted is not a list of lines")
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


def reply_of(work, prompt, *, model, valid):
    if not recall.child(work, prompt, "answers", model=model, valid=valid):
        return None
    return recall.load_json(work / "result.json")["parsed"]


def lowered_answers(reply):
    return {
        name: {q: lowered(a) for q, a in answers.items()}
        for name, answers in reply["answers"].items()
    }


def run_critic(works, *, model, asked, parts):
    whole, tokens = {"answers": {}, "clashes": []}, 0
    for group, work in works:
        mine = {name: parts[name] for name in group}
        reply = reply_of(
            work,
            PROMPT.read_text() + REPLY,
            model=model,
            valid=lambda reply, mine=mine: unanswered(reply, asked, mine),
        )
        if reply is None:
            return None
        whole["answers"] |= lowered_answers(reply)
        whole["clashes"] += reply["clashes"]
        tokens += tokens_of(work)
    return whole, tokens


def write_by_hand(gate, end, entries, left):
    out = gate / f"hand{end}.txt"
    out.unlink(missing_ok=True)
    if left:
        out.write_text("\n".join(entries[q] for q in left) + "\n")
        print(
            f"{len(left)} question(s) need the page driven, so stay with a subagent: {', '.join(left)}. Dispatch one on"
            f" {out}, its answers in gate/critic-{CRITIC}{end}-hand.json (gate-check.md §3)"
        )


def faults_of(values, names):
    fixed = {}
    for value in values:
        name, _, q = value.partition(":")
        if name not in names or not q:
            raise RefusedError(f"--fault {value} is not <candidate>:<id> of this round")
        fixed.setdefault(name, []).append(q)
    return fixed


def listed_in(gate, stem):
    out = {}
    for path in sorted(gate.glob(f"{stem}*.txt")):
        if re.fullmatch(rf"{stem}(-\d+)?\.txt", path.name):
            out |= entries_of(path.read_text())
    return out


def owed_of(folder, fixed, entries, driven):
    answered = read(folder / "gate/answered.json").get("answers")
    if answered is None:
        raise RefusedError("gate/answered.json has no answers object")
    owed, hand = {}, {}
    for name, ids in fixed.items():
        given = answered.get(name, {})
        unknown = [q for q in ids if q not in entries and q not in given]
        if unknown:
            raise RefusedError(
                f"--fault {name}:{unknown[0]} is on no list of the round"
            )
        asked = [
            q
            for q in ids
            if q not in given
            or str(given[q].get("answer")).strip().lower() == CANNOT_MEASURE
        ]
        hand[name] = [q for q in asked if q in driven]
        owed[name] = [q for q in asked if q not in driven] + [OTHERS]
    return owed, {name: ids for name, ids in hand.items() if ids}


def before_listing(folder, listed, name, source):
    outside = [e for e in listed if not e.startswith(f"{name}/")]
    if outside:
        raise RefusedError(f"{outside[0]} is not in {name}/, so has no before render")
    every = [f"{source}/{e.removeprefix(f'{name}/')}" for e in listed]
    kept = [e for e in every if (folder / e).is_file()]
    if not kept:
        raise RefusedError(f"{name} has no image in {source}/")
    return kept, [f"{name}: no {e}" for e in every if e not in kept]


def facts_ends(source):
    return [d.name.removeprefix("facts") for d in sorted(source.glob("facts*"))]


def fill_recheck(folder, told, inputs, work, *, group, asked, driven, owed, n, note):
    fill_round(folder, told, inputs, work, asked=asked)
    reasons = {name: unmade_of(inputs, name, asked) for name in group}
    checked = {q: text for q, text in asked.items() if q not in driven}
    lines, gaps = [], []
    for name in group:
        listed = told["candidates"][name]
        sides = (
            ("before", folder / name, f"before-{n}"),
            ("after", folder, name),
        )
        for side, root, source in sides:
            images = listed
            if side == "before":
                images, dropped = before_listing(root, listed, name, source)
                gaps += dropped
            out = work / side / name
            fill_candidate(
                root,
                source,
                images,
                out,
                needs=needed(checked, reasons[name]),
                reasons=reasons[name],
                ends=facts_ends(root / source),
            )
            copy_globs(root / source, out, ["exempt.txt"])
        lines += [f"- {name} {asked.get(q, q)}" for q in owed[name] if q != OTHERS]
    (work / "faults.txt").write_text("".join(f"{line}\n" for line in lines))
    if note:
        shutil.copy(note, work / "note.md")
    known = [q for q in checked if needs_of(q) is not None]
    missing = missing_inputs(work / "after", known, reasons, shared=work)
    if missing:
        raise RefusedError("no critic was run: " + "; ".join(missing))
    gaps += missing_inputs(work / "before", known, reasons, shared=work)
    if gaps:
        (work / "before-gaps.txt").write_text("".join(f"- {gap}\n" for gap in gaps))
    return gaps


def unanswered_recheck(reply, owed):
    answers = reply.get("answers")
    if not isinstance(answers, dict):
        return ["answers is not an object of candidates"]
    out = [f"{name}: not asked" for name in answers if name not in owed]
    for name, ids in owed.items():
        mine = answers.get(name) if isinstance(answers.get(name), dict) else {}
        out += [f"{name} {q}: not asked" for q in mine if q not in ids]
        out += [f"{name} {q}" for q in ids if not is_answer(mine.get(q))]
    return out


def recheck_shape(owed):
    blank = {"answer": "Yes|No|Unsure", "evidence": "..."}
    return {"answers": {name: dict.fromkeys(ids, blank) for name, ids in owed.items()}}


def recheck_critic(works, *, model, owed):
    whole, tokens = {"answers": {}}, 0
    for group, work in works:
        mine = {name: owed[name] for name in group}
        shape = json.dumps(recheck_shape(mine))
        reply = reply_of(
            work,
            f"{RECHECK_PROMPT.read_text()}\nThe JSON object, one entry for each id to answer:\n{shape}\n{REPLY}",
            model=model,
            valid=functools.partial(unanswered_recheck, owed=mine),
        )
        if reply is None:
            return None
        whole["answers"] |= lowered_answers(reply)
        tokens += tokens_of(work)
    return whole, tokens


def write_hand_recheck(gate, stem, hand, driven):
    out = gate / f"hand-{stem}.txt"
    out.unlink(missing_ok=True)
    if hand:
        lines = [f"{name} {driven[q]}\n" for name, ids in hand.items() for q in ids]
        out.write_text("".join(lines))
        print(
            f"{len(lines)} fault(s) need the page driven, so stay with subagents: dispatch them on {out}"
            " (gate-check.md §5)"
        )


def recheck(folder, n, values, *, note, again):
    told = read_round(folder)
    check_project(folder.resolve())
    inputs = read_inputs(folder, told)
    entries = listed_in(folder / "gate", "look")
    driven = listed_in(folder / "gate", "hand")
    if not entries:
        raise RefusedError(f"{folder / 'gate'} has no look question listed")
    if note and not note.is_file():
        raise RefusedError(f"--note {note} is missing")
    fixed = faults_of(values, told["candidates"])
    if not fixed:
        raise RefusedError("--recheck needs a --fault")
    if not note and any(runner.PARTS_QUESTION in ids for ids in fixed.values()):
        raise RefusedError(f"a {runner.PARTS_QUESTION} fault needs --note")
    owed, hand = owed_of(folder, fixed, entries, driven)
    stem = f"recheck-{n}{'-again' if again else ''}"
    write_hand_recheck(folder / "gate", stem, hand, driven)
    wanted = {c: folder / f"gate/{stem}-{c}.json" for c in RECHECKERS}
    wanted = {c: out for c, out in wanted.items() if not out.exists()}
    if not wanted:
        return
    needs = {name: needed(owed[name], {}) for name in fixed}
    sheets = {
        name: sheets_of(folder, name, told["candidates"][name], needs[name])
        + sheets_of(
            folder / name,
            f"before-{n}",
            before_listing(
                folder / name, told["candidates"][name], name, f"before-{n}"
            )[0],
            needs[name],
        )
        for name in fixed
    }
    works = {c: [] for c in wanted}
    gaps = {}
    for group in groups_of(sheets):
        for c in wanted:
            work = child_folder(told, "-".join(group), f"{stem} {c}")
            found = fill_recheck(
                folder,
                told,
                inputs,
                work,
                group=group,
                asked=entries,
                driven=driven,
                owed=owed,
                n=n,
                note=note,
            )
            gaps |= dict.fromkeys(found)
            works[c].append((group, work))
    for gap in gaps:
        print(f"before the fix, not there, so the critics are told: {gap}")
    owe_round(folder.resolve(), told)
    ensure_canary(told["model"])
    ask = functools.partial(recheck_critic, model=told["model"], owed=owed)
    with ThreadPoolExecutor(len(wanted)) as pool:
        done = dict(zip(wanted, pool.map(ask, works.values()), strict=True))
    for c, got in done.items():
        if got:
            recall.dump(wanted[c], got[0])
            print(f"{wanted[c]}: {len(fixed)} candidate(s), {got[1]} tokens")
    failed = [c for c, got in done.items() if not got]
    if failed:
        raise RefusedError(f"re-check critic {', '.join(failed)} failed: run it again")


def named_faults(folder, told):
    faults = read(folder / "gate/named.json").get("faults")
    if not isinstance(faults, list) or not faults:
        raise RefusedError("gate/named.json lists no fault")
    seen = set()
    for f in faults:
        if not isinstance(f, dict):
            raise RefusedError("gate/named.json: a fault is not an object")
        for key in ("candidate", "id", "fault", "where", "before"):
            if not is_line(f.get(key)):
                raise RefusedError(f"gate/named.json: a fault has no {key} line")
        if "opposite" not in f or not (f["opposite"] is None or is_line(f["opposite"])):
            raise RefusedError(
                f"gate/named.json: {f['id']} needs opposite, the opposite fault for a spacing one, else null"
            )
        name = f["candidate"]
        if name not in told["candidates"]:
            raise RefusedError(f"gate/named.json: no candidate {name} in this round")
        if (name, f["id"]) in seen:
            raise RefusedError(f"gate/named.json names {name} {f['id']} twice")
        seen.add((name, f["id"]))
        if (folder / f["before"]).resolve() == folder / name:
            raise RefusedError(
                f"gate/named.json: {f['id']}'s before is {name}'s own folder"
            )
    return faults


def page_before(folder, told, name, before):
    old = (folder / before).resolve()
    images, gaps = before_listing(old.parent, told["candidates"][name], name, old.name)
    return (old.parent, old.name, images), gaps


def fill_named(folder, told, work, *, name, before, order):
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    (work / "brief.md").write_text(f"{told['brief']}\n")
    old, gaps = page_before(folder, told, name, before)
    versions = {"before": old, "after": (folder, name, told["candidates"][name])}
    for label, side in zip(("one", "two"), order, strict=True):
        fill_candidate(
            *versions[side],
            work / label,
            needs=(),
            reasons={},
            ends=(),
            motion=True,
        )
    return gaps


def unanswered_named(reply, ids):
    answers = reply.get("answers")
    if not isinstance(answers, dict):
        return ["answers is not an object of faults"]
    out = [f"{i}: not asked" for i in answers if i not in ids]
    return out + [
        i
        for i in ids
        if not isinstance(answers.get(i), dict)
        or answers[i].get("answer") not in votes_of(NAMED_ORDERS[0])
    ]


def votes_of(order):
    old, new = ("one", "two") if order[0] == "before" else ("two", "one")
    return {k.format(old=old, new=new): v for k, v in NAMED_VOTES.items()}


def named_reply_shape(ids):
    blank = {
        "one": "what you see there that bears on it",
        "two": "...",
        "answer": "...",
    }
    return json.dumps({"answers": dict.fromkeys(ids, blank)})


def read_pair(folder, told, faults, *, name, before, step):
    asked = {}
    for f in faults:
        for kind in ("fault", "opposite"):
            if f[kind]:
                asked[f"F{len(asked) + 1}"] = (f, kind)
    lines = "\n".join(
        f"- {i}: {f[kind]} Where: {f['where']}." for i, (f, kind) in asked.items()
    )
    prompt = (
        f"{NAMED_PROMPT.read_text().replace('{KIND}', KINDS[told['asset']][0]).replace('{IT}', KINDS[told['asset']][1]).replace('{FAULTS}', lines)}"
        f"\nThe JSON object, one entry for each fault:\n{named_reply_shape(asked)}\n{REPLY}"
    )
    votes = {i: [] for i in asked}
    tokens = 0
    for k, order in enumerate(NAMED_ORDERS):
        work = child_folder(told, name, f"{step} {before} {k}")
        for gap in fill_named(
            folder, told, work, name=name, before=before, order=order
        ):
            print(f"before the fix, not there: {gap}")
        reply = reply_of(
            work,
            prompt,
            model=NAMED_READER,
            valid=functools.partial(unanswered_named, ids=list(asked)),
        )
        if reply is None:
            raise RefusedError(f"a reader of {name} failed: run it again")
        for i in asked:
            votes[i].append(votes_of(order)[reply["answers"][i]["answer"]])
        tokens += tokens_of(work)
    out = {f["id"]: {"votes": [], "opposite_votes": []} for f in faults}
    for i, (f, kind) in asked.items():
        out[f["id"]]["votes" if kind == "fault" else "opposite_votes"] = votes[i]
    for verdict in out.values():
        gone = all(v == "gone" for v in verdict["votes"])  # ruling:R1013-1
        swung = verdict["opposite_votes"]
        verdict["opposite_new"] = bool(swung) and all(  # ruling:R1013-1
            v == "added" for v in swung
        )
        verdict["confirmed"] = gone and not verdict["opposite_new"]
    return out, tokens


def say_named(verdicts, n):
    after = (
        "fix it again and run --named " + str(n + 1)
        if n < NAMED_TRIES
        else "the re-checks are spent: show him the page with this fault named as not confirmed gone"
    )
    for name, faults in verdicts.items():
        for i, v in faults.items():
            why = ", the opposite is new" if v["opposite_new"] else ""
            found = (
                "confirmed gone"
                if v["confirmed"]
                else f"not confirmed gone{why}; {after}"
            )
            print(f"{name} {i}: {found}")


def check_named(folder, n):
    if not 1 <= n <= NAMED_TRIES:
        raise RefusedError(f"--named takes 1 to {NAMED_TRIES}")
    told = read_round(folder)
    check_project(folder.resolve())
    listed = named_faults(folder, told)
    out = folder / f"gate/named-{n}.json"
    if out.exists():
        written = read(out)
        if written["asked"] == listed:
            say_named(written["faults"], n)
            return
    pairs = {}
    for f in listed:
        pairs.setdefault((f["candidate"], f["before"]), []).append(f)
    for name, before in pairs:
        (root, old, images), _ = page_before(folder, told, name, before)
        images_of(root, old, images)
        images_of(folder, name, told["candidates"][name])
    owe_round(folder.resolve(), told)
    ensure_canary(NAMED_READER)
    verdicts, tokens = {}, 0
    for (name, before), faults in pairs.items():
        found, spent = read_pair(
            folder, told, faults, name=name, before=before, step=f"named-{n}"
        )
        verdicts.setdefault(name, {}).update(found)
        tokens += spent
    recall.dump(out, {"asked": listed, "faults": verdicts})
    print(f"{out}: {tokens} tokens")
    say_named(verdicts, n)


def run(folder, n):
    told = read_round(folder)
    check_project(folder.resolve())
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
        counts = {
            c: make_facts(folder, c, inputs["pages"][c], end, date=inputs["date"])
            for c in names
        }
    left = by_hand(entries, counts, inputs["by_hand"])
    asked = {q: text for q, text in entries.items() if q not in left}
    gate = folder / "gate"
    write_by_hand(gate, end, entries, left)
    if not asked:
        return
    affords = runner.PARTS_QUESTION in asked
    out = gate / f"critic-{CRITIC}{end}.json"
    if out.exists():
        return
    groups = groups_of(
        {c: sheets_of(folder, c, listed) for c, listed in told["candidates"].items()}
    )
    works = []
    for group in groups:
        work = child_folder(told, "-".join(group), f"gate{end} {CRITIC}")
        fill(folder, told, inputs, work, group=group, asked=asked, end=end)
        works.append((group, work))
    parts = {c: parts_of(folder, c) if affords else [] for c in names}
    owe_round(folder.resolve(), told)
    ensure_canary(told["model"])
    done = run_critic(works, model=told["model"], asked=asked, parts=parts)
    if done is None:
        raise RefusedError(f"critic {CRITIC} failed: run it again")
    whole, tokens = done
    recall.dump(out, whole)
    print(f"{out}: {len(asked)} question(s), {tokens} tokens")


def main(argv):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("folder", type=pathlib.Path)
    ap.add_argument("--pass", dest="n", type=int, help="gate/look-<n>.txt's pass")
    ap.add_argument("--recheck", type=int, help="the re-check's count, <n>")
    ap.add_argument("--named", type=int, help="the named-fault check's count, <n>")
    ap.add_argument("--fault", action="append", default=[], help="<candidate>:<id>")
    ap.add_argument("--note", type=pathlib.Path, help="what the dispatch adds")
    ap.add_argument("--again", action="store_true", help="the by-eye edit's repeat")
    args = ap.parse_args(argv)
    if args.recheck is None and (args.fault or args.note or args.again):
        ap.error("--fault, --note and --again go with --recheck")
    if args.recheck is not None and args.n is not None:
        ap.error("--pass and --recheck are two forms")
    if args.named is not None and (args.recheck, args.n) != (None, None):
        ap.error("--named is a form of its own")
    try:
        if args.named is not None:
            check_named(args.folder.resolve(), args.named)
        elif args.recheck is None:
            run(args.folder.resolve(), args.n)
        else:
            recheck(
                args.folder.resolve(),
                args.recheck,
                args.fault,
                note=args.note and args.note.resolve(),
                again=args.again,
            )
    except RefusedError as e:
        print(f"gate-critics.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
