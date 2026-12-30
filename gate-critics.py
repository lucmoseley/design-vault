#!/usr/bin/env python3
"""Usage: python3 gate-critics.py <round folder> [--pass <n>]
       python3 gate-critics.py <round folder> --recheck <n> --fault <candidate>:<id>... [--note <file>] [--again]

Runs a design round's gate critics, each a confined child that has only its own folder and the tools that read it.
design-round's references/gate-check.md §3 and §5 say when.

The first form asks one critic the questions of gate/look.txt, or gate/look-<n>.txt.

Before any child starts, it puts in the folder what the pass's questions need, and refuses the run where one is missing:
gate_needs.py's NEEDS gives each question's, and a project's own question needs its rules. It makes the markup facts
and state shots itself (critic-facts.py), and copies the rest from <candidate>/: the images gate/plain-round.json lists,
parts/key*, sheet/, look/*/, exempt.txt and hidden-text.txt.

It reads gate/plain-round.json (plain-critic.py) and gate/gate-round.json, whose paths are from the round folder:

  { "brief": <file>, "brief_delta": <file or null>, "motion_kinds": <file or null>,
    "copy_bans": <file or null>, "project_rules": [<file>],
    "examples": <critic-examples.js's output, or null>,
    "pages": { <candidate>: <its page: a path, or a url> },
    "not_made": { <candidate>: { <question id>: <why the candidate has nothing for it> } },
    "by_hand": [<question id>],
    "direction_cards": { <candidate>: <its direction card, where it has one> } }

Three kinds of question stay with subagents, listed in gate/hand[-<n>].txt, and the confined critic is not asked them:
one BY_HAND_WHERE_COUNTED names, where critic-facts.py counts that part on a candidate's page; one "by_hand" names, for
what the page builds by script or shows only while it plays; and one neither NEEDS nor IMAGES_ALONE names.

It writes gate/critic-a[-<n>].json for gate.js tally.

--recheck asks three critics whether each fault is gone and whether the change left the rest of the look questions no
worse. Each gets every fixed candidate's renders from <candidate>/before-<n>/ and from <candidate>/ as they are now, the
questions of every gate/look[-<n>].txt, and --note's file, which a vault.affordance fault needs. A fault gate/answered.json
holds is asked only where it says it cannot be measured. A fault on a gate/hand[-<n>].txt needs the page driven, so is
written to gate/hand-recheck-<n>.txt for subagents and not asked. It writes gate/recheck-<n>[-again]-a.json, -b and -c
for gate.js recheck.

Neither form runs a critic whose file is there. PLAIN_CRITIC_WORK moves the children's folders from .claude/tmp/plain-critic.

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
    CARD_SETS,
    FACTS,
    IMAGES,
    MOTION,
    RULES,
    needs_of,
)

PROMPT = VAULT / "plugin/skills/design-round/references/gate-critic-prompt.md"
RECHECK_PROMPT = PROMPT.with_name("recheck-critic-prompt.md")
RECHECKERS = "abc"  # #193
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
    "direction_cards",
)
QUESTION = re.compile(r"^\d+\. ([\w-]+\.[\w-]+)(?: \([^)]*\))?:")
EXAMPLES = re.compile(r"^## Critic (\w)\n(.*?)(?=^## Critic |\Z)", re.M | re.S)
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
    gone = [
        f
        for f in (*named, *inputs["project_rules"], *inputs["direction_cards"].values())
        if not (folder / f).is_file()
    ]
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


def fill_candidate(folder, name, listed, out, *, needs, reasons, ends):
    (out / "shots").mkdir(parents=True)
    images = [i for i in images_of(folder, name, listed) if is_shot(folder, name, i)]
    for n, image in enumerate(images, 1):
        shutil.copy(image, out / "shots" / f"{n:02d}-{image.name}")
    source = folder / name
    copy_globs(source, out, [n for n in needs if not n.startswith((MOTION, FACTS))])
    for need in needs:
        if need.startswith(FACTS):
            for end in ends:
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


def missing_inputs(work, questions, reasons, shared=None):
    return [
        f"{name}: {q} needs {need.replace('motion/', 'sheet/')}"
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


def add_card(folder, inputs, name, out, *, asked):
    if name in inputs["direction_cards"] and CARD_SETS & asked.keys():
        card = folder / inputs["direction_cards"][name]
        shutil.copy(card, out / "direction-card.md")


def fill(folder, told, inputs, work, *, group, asked, end):
    fill_round(folder, told, inputs, work, asked=asked)
    if inputs["examples"]:
        dealt = dict(EXAMPLES.findall((folder / inputs["examples"]).read_text()))
        if CRITIC in dealt:
            (work / "examples.md").write_text(dealt[CRITIC])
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
        add_card(folder, inputs, name, work / name, asked=asked)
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


def before_listing(folder, listed, name, n):
    outside = [e for e in listed if not e.startswith(f"{name}/")]
    if outside:
        raise RefusedError(f"{outside[0]} is not in {name}/, so has no before render")
    every = [f"before-{n}/{e.removeprefix(f'{name}/')}" for e in listed]
    kept = [e for e in every if (folder / name / e).is_file()]
    if not kept:
        raise RefusedError(f"{name} has no image in before-{n}/")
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
                images, dropped = before_listing(folder, listed, name, n)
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
        add_card(folder, inputs, name, work / "after" / name, asked=asked)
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
    sheets = {
        name: sheets_of(folder, name, told["candidates"][name])
        + sheets_of(
            folder / name,
            f"before-{n}",
            before_listing(folder, told["candidates"][name], name, n)[0],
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
        counts = {c: make_facts(folder, c, inputs["pages"][c], end) for c in names}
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
    ap.add_argument("--fault", action="append", default=[], help="<candidate>:<id>")
    ap.add_argument("--note", type=pathlib.Path, help="what the dispatch adds")
    ap.add_argument("--again", action="store_true", help="the by-eye edit's repeat")
    args = ap.parse_args(argv)
    if args.recheck is None and (args.fault or args.note or args.again):
        ap.error("--fault, --note and --again go with --recheck")
    if args.recheck is not None and args.n is not None:
        ap.error("--pass and --recheck are two forms")
    try:
        if args.recheck is None:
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
