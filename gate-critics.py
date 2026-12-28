#!/usr/bin/env python3
"""Usage: python3 gate-critics.py <round folder> [--pass <n>]

Runs a design round's three gate critics on gate/look.txt, or gate/look-<n>.txt, each a confined child that has only its
own folder and the tools that read it. design-round's references/gate-check.md §3 says when.

Before any child starts, it puts in the folder what the pass's questions need, and refuses the run where one is missing:
each question's needs are in NEEDS, a question not there needs the candidate's images alone. It makes the markup facts
and state shots itself (critic-facts.py), and copies the rest from <candidate>/: the images gate/plain-round.json lists,
parts/key*, sheet/, look/*/, exempt.txt and hidden-text.txt.

It reads gate/plain-round.json (plain-critic.py) and gate/gate-round.json, whose paths are from the round folder:

  { "brief": <file>, "brief_delta": <file or null>, "copy_bans": <file or null>, "project_rules": [<file>],
    "examples": <critic-examples.js's output, or null>,
    "pages": { <candidate>: <its page: a path, or a url> },
    "not_made": { <candidate>: { <question id>: <why the candidate has nothing for it> } } }

A question of BY_HAND, on a round where a candidate's page has that part, needs the page driven, so it stays with
subagents: those go to gate/hand[-<n>].txt with their prompt, and the confined critics are not asked them.

It writes gate/critic-a[-<n>].json, -b and -c, for gate.js tally. A critic already written is skipped, so a rerun
resumes.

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
    "copy_bans": "copy-bans.md",
}
RULES = "project-rules.md"
FIELDS = (*SHARED, "project_rules", "examples", "pages", "not_made")
IMAGES = "shots/*"
MARKUP = "facts/markup.txt"
STATES = "facts/states-*.png"
MOTION = "motion/sheet-*.png"
NEEDS = {
    "vault.affordance": ("parts/key.txt", "parts/key-*.png"),
    "vault.alignment-lines-look": (MARKUP,),
    "vault.chart-carried": ("exempt.txt",),
    "vault.choice-control": (MARKUP,),
    "vault.contacts-look": ("look/contacts*/sheet-*.png",),
    "vault.curves-look": ("look/b*/sheet-*.png",),
    "vault.disabled-legibility": (MARKUP,),
    "vault.disabled-look": (MARKUP, STATES),
    "vault.drafts-kept": ("look/settled/*.png",),
    "vault.drag-alternative": (MARKUP,),
    "vault.end-frame": ("look/settled/end-*.png", "look/settled/asset-*.png"),
    "vault.exit-warning-look": (MARKUP,),
    "vault.focus-colour": (STATES,),
    "vault.generated-content-look": (MARKUP,),
    "vault.kept-breaks": (MARKUP,),
    "vault.lang-parts-look": (MARKUP,),
    "vault.motion-frequency-look": (MOTION,),
    "vault.motion-purpose": (MOTION,),
    "vault.shadow-meaning": (MARKUP,),
    "vault.table-markup-look": (MARKUP,),
    "vault.text-spacing-reveal": ("hidden-text.txt",),
    "vault.text-style-count": (MARKUP, RULES),
    "vault.whole-target-look": (STATES,),
}
# each by the facts.json count that says the page has the part
BY_HAND = {
    "vault.auth-paste-look": "passwords",
    "vault.dialog-default-look": "dialogs",
    "vault.form-help": "forms",
    "vault.keep-answers": "forms",
    "vault.once-only-back": "forms",
    "vault.one-thing-per-page": "forms",
    "vault.redundant-entry": "forms",
    "vault.sign-in": "passwords",
    "vault.time-limit-look": "limits",
}
QUESTION = re.compile(r"^\d+\. ([\w-]+\.[\w-]+)(?: \([^)]*\))?:")
EXAMPLES = re.compile(r"^## Critic (\w)\n(.*?)(?=^## Critic |\Z)", re.M | re.S)
GROUP = runner.GATE_GROUP
SHEETS = runner.SHEETS_PER_DISPATCH


def entries_of(text):
    """The list's questions, each id with its lines."""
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


def make_facts(folder, name, page):
    out = folder / name / "facts"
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
    made = {folder / name / d for d in ("sheet", "look", "parts", "facts")}
    return not made & set(image.parents)


def by_hand(questions, counts):
    return [
        q
        for q in questions
        if q in BY_HAND and any(c.get(BY_HAND[q]) for c in counts.values())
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


def fill_candidate(folder, name, listed, out, *, needs, reasons):
    (out / "shots").mkdir(parents=True)
    images = [i for i in images_of(folder, name, listed) if is_shot(folder, name, i)]
    for n, image in enumerate(images, 1):
        shutil.copy(image, out / "shots" / f"{n:02d}-{image.name}")
    source = folder / name
    copy_globs(source, out, [n for n in needs if n not in (IMAGES, MOTION)])
    if MOTION in needs:
        for f in sorted(source.glob("sheet/sheet-*.png")):
            (out / "motion").mkdir(exist_ok=True)
            shutil.copy(f, out / "motion" / f.name)
    if reasons:
        text = "".join(f"- {q}: {why}\n" for q, why in reasons.items())
        (out / "not-made.txt").write_text(text)


def missing_inputs(work, questions, reasons):
    """Each question's input that is not in the child's folder, by candidate."""
    return [
        f"{name}: {q} needs {need}"
        for name, given in reasons.items()
        for q in questions
        if q not in given
        for need in (IMAGES, *NEEDS.get(q, ()))
        if not any((work if need == RULES else work / name).glob(need))
    ]


def fill(folder, told, given, work, *, group, asked, letter):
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
            needs={
                n for q in asked if q not in reasons[name] for n in NEEDS.get(q, ())
            },
            reasons=reasons[name],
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


def unanswered(reply, asked, parts):
    """The reply's faults; `parts` is each candidate's part ids."""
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
    if not isinstance(reply.get("clashes"), list):
        out.append("clashes is not a list")
    return out


def lowered(reply):
    for given in reply["answers"].values():
        for a in given.values():
            for one in a.get("parts", {}).values() if "parts" in a else [a]:
                one["answer"] = one["answer"].lower()
            if "parts" in a:
                a.setdefault("unlisted", [])
    return reply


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
        reply = lowered(recall.load_json(work / "result.json")["parsed"])
        whole["answers"].update(reply["answers"])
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
    given = read_inputs(folder, told)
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
        counts = {c: make_facts(folder, c, given["pages"][c]) for c in names}
    left = by_hand(entries, counts)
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
            fill(folder, told, given, work, group=group, asked=asked, letter=letter)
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
