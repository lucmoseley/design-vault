#!/usr/bin/env python3
"""Usage: python3 plain-critic.py <mode> <round folder>

  run     one blind plain critic a candidate, a confined child given its images, the brief and the stand-in list alone,
          on the recall kit's plain prompt; into gate/plain-critic.json
  match   a fresh matcher a candidate, a confined child on another model, groups every critic's findings shuffled with
          their sources taken off; what only the plain critic found goes into gate/plain-only.json
  log     once every plain-only fault has its outcome, one row a candidate into data/plain-critic-log.jsonl; run from a
          worktree of the vault, and refused in its main checkout, which takes no commits

design-round's references/gate-check.md §3 and §4a say when each runs. All three read <round folder>/gate/plain-round.json:

  { "project": "mmm-infra", "ticket": "<owner>/<repo>#<n>", "round": 2, "asset": "web-surface",
    "model": <the critics' model id>, "brief": <what it is; who uses it and on what screen>, "stand_ins": [<line>],
    "report": <link to the critics' report in the round folder>,
    "candidates": { "v1-arches": [<image, or a slices.json for every image it shows, from the round folder>] } }

match reads gate/plain-critic.json; gate/whole-page-findings.json and gate/type-findings.json, each { "findings":
{ <candidate>: [{ "where", "fault", "severity" }] } }; every critic-*.json and settle-*.json; answered.json and
before-*.json, each `fail` there giving its `fault`; and, for vault.affordance, <candidate>/parts/parts.json.

A candidate already in run's or match's file is skipped, so a rerun resumes and a re-check never runs the plain critic
again; a second log is refused. match also reads gate/look.txt, and is refused while a gate critic has left a question on
it unanswered.
JUDGE_MODEL sets the matcher's model, claude-sonnet-5-6 by default. Children work in .claude/tmp/plain-critic/, or
$PLAIN_CRITIC_WORK, where a canary must hold first (calibration-critic.js --canary, run here when it is due).

Exits 0 done / 1 refused or a child failed, saying why / 2 bad usage.
"""

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

VAULT = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path(
    os.environ.get("PLAIN_CRITIC_WORK") or VAULT / ".claude/tmp/plain-critic"
).resolve()
os.environ["RECALL_WORK"] = str(WORK)
sys.path.insert(0, str(VAULT / "kits/recall/tools"))
import recall  # noqa: E402
import runner  # noqa: E402
import scoring  # noqa: E402

LOG = VAULT / "data/plain-critic-log.jsonl"
FIELDS = (
    "project",
    "ticket",
    "round",
    "asset",
    "model",
    "brief",
    "stand_ins",
    "report",
    "candidates",
)
SEVERITIES = ("P0", "P1", "P2", "P3")
SERIOUS = ("P0", "P1")
OUTCOMES = {"fixed": "fixed", "not-there": "not_there", "declined": "declined"}
CANDIDATE = re.compile(r"v[1-9]\d*-[\w-]+")
KINDS = {
    "web-surface": ("web page", "page"),
    "brand-art": ("piece of brand art", "picture"),
    "motion": ("animation", "animation"),
    "identity": ("style tile", "tile"),
    "print": ("print piece", "piece"),
    "social": ("social post", "post"),
}
SHOTS = (
    "- `shots/`: every image of it, numbered in order. A `<width>x<height>` in a name is the window that image shows. A"
    " sheet sets several screens, or a motion's frames in time order, side by side, each labelled."
)
PARTS_QUESTION = runner.PARTS_QUESTION
GATE_CRITICS = tuple(f"critic-{c}" for c in runner.GATE_CRITICS)
LOOK_QUESTION = re.compile(r"^\d+\. ([\w-]+\.[\w-]+):", re.MULTILINE)
SOURCE_MARKS = (
    (
        re.compile(r"(?:[\w.-]+/)*(?:\d\d-)?([\w.-]+\.(?:png|jpe?g|webp|gif|svg))\b"),
        r"\1",
    ),
    (
        re.compile(r"`?\b(?:[\w-]+\.(?:py|json|txt)|\w+-[\w-]+\.js|gate\.js)\b`?"),
        "a check",
    ),
    (
        re.compile(
            r"\b(?:(?:plain|whole[ -]page|type|gate|settle)[ -]critics?|critic-[a-e]\d?)\b",
            re.IGNORECASE,
        ),
        "critic",
    ),
    (re.compile(r"\bimpeccable(?:'s)?\b", re.IGNORECASE), "a critic"),
)


class RefusedError(Exception):
    pass


def read(path):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        raise RefusedError(f"{path} is missing") from None
    except json.JSONDecodeError as e:
        raise RefusedError(f"{path} is not JSON: {e}") from None


def read_round(folder):
    told = read(folder / "gate/plain-round.json")
    missing = [f for f in FIELDS if f not in told]
    if missing:
        raise RefusedError(f"gate/plain-round.json has no {', '.join(missing)}")
    if told["asset"] not in KINDS:
        raise RefusedError(f"asset {told['asset']!r} is not one of {', '.join(KINDS)}")
    if not told["candidates"]:
        raise RefusedError("gate/plain-round.json names no candidate")
    for name in told["candidates"]:
        if not CANDIDATE.fullmatch(name):
            raise RefusedError(f"candidate {name!r} is not v<n>-<short-name>")
    return told


def images_of(folder, name, listed):
    out = []
    for entry in listed:
        path = folder / entry
        if path.name == "slices.json":
            out += [path.parent / f for d in read(path)["devices"] for f in d["show"]]
        else:
            out.append(path)
    gone = [str(p) for p in out if not p.is_file()]
    if gone or not out:
        raise RefusedError(f"{name} has no image {', '.join(gone)}".rstrip())
    return out


def child_folder(told, name, step):
    whose = f"{told['ticket']} r{told['round']} {name} {step}"
    return WORK / "runs" / hashlib.sha256(whose.encode()).hexdigest()[:16]


def ensure_canary(model):
    if runner.canary_gap():
        cmd = ["node", VAULT / "calibration-critic.js", "--canary"]
        cmd += ["--model", model, "--out", WORK / "canary.json"]
        subprocess.run(cmd, check=False)
    runner.require_canary(model=model)


def tokens_of(folder):
    got = recall.load_json(folder / "result.json")
    return sum(got["usage"].get(k) or 0 for k in recall.USAGE)


def bad_findings(findings):
    return [
        f"finding {i}"
        for i, f in enumerate(findings, 1)
        if not isinstance(f, dict)
        or f.get("severity") not in SEVERITIES
        or not str(f.get("fault") or "").strip()
    ]


def run_plain(folder, told, name):
    images = images_of(folder, name, told["candidates"][name])
    work = child_folder(told, name, "plain")
    shutil.rmtree(work, ignore_errors=True)
    (work / "shots").mkdir(parents=True)
    for n, image in enumerate(images, 1):
        shutil.copy(image, work / "shots" / f"{n:02d}-{image.name}")
    kind, it = KINDS[told["asset"]]
    brief = f"# The {it}\n\n{told['brief']}\n"
    if told["stand_ins"]:
        brief += "\nStand-ins, judged only for the craft done to them, never for what they show:\n\n"
        brief += "".join(f"- {line}\n" for line in told["stand_ins"])
    (work / "brief.md").write_text(brief)
    ok = recall.child(
        work,
        recall.plain_prompt(SHOTS, kind, it),
        "findings",
        model=told["model"],
        valid=lambda parsed: bad_findings(parsed["findings"]),
    )
    if not ok:
        return None
    kept = ("where", "fault", "severity")
    said = recall.load_json(work / "result.json")["parsed"]["findings"]
    return {
        "findings": [{k: f.get(k, "") for k in kept} for f in said],
        "tokens": tokens_of(work),
    }


def scrub(text, questions):
    for q in questions:
        text = re.sub(rf"\s*[(\[]?`?\b{re.escape(q)}(?![\w-])`?[)\]]?", "", text)
    for mark, plain in SOURCE_MARKS:
        text = mark.sub(plain, text)
    return text


def row(src, where, fault):
    return {"src": src, "fault": scoring.one_line(where, fault)}


def critic_rows(gate, critic, name):
    file = f"{critic}-findings.json"
    found = read(gate / file).get("findings", {}).get(name)
    if not isinstance(found, list) or bad_findings(found):
        raise RefusedError(f"gate/{file} gives {name} no list of whole findings")
    return [
        row(f"{critic}:{i}", f.get("where", ""), f["fault"])
        for i, f in enumerate(found)
    ]


def said_of(answer):
    return str(scoring.word(answer, "answer")).strip().lower()


def part_rows(src, answer, actable):
    for part, said in (answer.get("parts") or {}).items():
        looks = {"yes": True, "no": False}.get(said_of(said))
        if looks is not None and looks != actable.get(part, looks):
            yield row(f"{src}:{part}", "", said["evidence"])
    unlisted = answer.get("unlisted") or []
    if isinstance(unlisted, dict):
        unlisted = [unlisted["evidence"]] if said_of(unlisted) == "yes" else []
    for i, line in enumerate(unlisted):
        yield row(f"{src}:unlisted:{i}", line, "looks as if a visitor can act on it")


def look_questions(gate):
    listed = gate / "look.txt"
    if not listed.is_file():
        raise RefusedError(f"{listed} is missing")
    return LOOK_QUESTION.findall(listed.read_text())


def gate_rows(folder, name):
    out, answered = [], {c: set() for c in GATE_CRITICS}
    files = sorted((folder / "gate").glob("critic-*.json"))
    files += sorted((folder / "gate").glob("settle-*.json"))
    for file in files:
        given = read(file).get("answers", {}).get(name)
        if given is None:
            continue
        for c in GATE_CRITICS:
            if file.stem.startswith(c):
                answered[c] |= given.keys()
        for q, said in given.items():
            src = f"{file.stem}:{q}"
            if q == PARTS_QUESTION:
                parts = read(folder / name / "parts/parts.json")["parts"]
                actable = {p["id"]: p["actable"] for p in parts}
                out += part_rows(src, said, actable)
            elif said_of(said) == "no":
                out.append(row(src, "", said["evidence"]))
    for c, given in answered.items():
        owed = [q for q in look_questions(folder / "gate") if q not in given]
        if owed:
            raise RefusedError(f"{c} has not answered {', '.join(owed)} for {name}")
    return out


def asked(file, name):
    return read(file).get("answers", {}).get(name, {})


def script_rows(gate, name):
    out = {}
    for file in [gate / "answered.json", *sorted(gate.glob("before-*.json"))]:
        for q, said in asked(file, name).items():
            if said_of(said) != "fail" or q in out:
                continue
            if not str(said.get("fault") or "").strip():
                raise RefusedError(
                    f"gate/{file.name} fails {q} for {name} with no `fault`"
                )
            out[q] = row(f"script:{q}", "", said["fault"])
    return list(out.values())


def findings_of(folder, name, plain):
    gate = folder / "gate"
    rows = [
        *(row(f"plain:{i}", f["where"], f["fault"]) for i, f in enumerate(plain)),
        *critic_rows(gate, "whole-page", name),
        *critic_rows(gate, "type", name),
        *gate_rows(folder, name),
        *script_rows(gate, name),
    ]
    questions = {*look_questions(gate), *asked(gate / "answered.json", name)}
    return [r | {"fault": scrub(r["fault"], questions)} for r in rows]


def is_plain(src):
    return src.startswith("plain:")


def group_blind(work, rows, model, seed):
    shutil.rmtree(work, ignore_errors=True)
    (work.parent / f"{work.name}.ids.json").unlink(missing_ok=True)
    ids = recall.blind(work, "findings", rows, seed=seed)
    ok = recall.child(
        work,
        recall.GROUP_PROMPT,
        "groups",
        model=model,
        valid=lambda parsed: scoring.ungrouped(parsed, ids),
    )
    if not ok:
        return None
    groups = recall.load_json(work / "result.json")["parsed"]["groups"]
    return [sorted(ids[f] for f in g["findings"]) for g in groups]


def plain_only(groups):
    return [srcs for srcs in groups if srcs and all(is_plain(s) for s in srcs)]


def run_match(folder, told, name):
    plain = read(folder / "gate/plain-critic.json").get(name)
    if plain is None:
        raise RefusedError(f"no plain critic has run on {name}: run it first")
    found = plain["findings"]
    faults, tokens = [], 0
    if found:
        rows = findings_of(folder, name, found)
        work = child_folder(told, name, "match")
        groups = group_blind(
            work, rows, recall.JUDGE_MODEL, f"{told['ticket']} r{told['round']} {name}"
        )
        if groups is None:
            return None
        tokens = tokens_of(work)
        for srcs in plain_only(groups):
            same = [found[int(s.partition(":")[2])] for s in srcs]
            worst = min(same, key=lambda f: f["severity"])
            faults.append({**worst, "outcome": None})
    return {"faults": faults, "tokens": tokens}


def each_candidate(folder, told, out, work):
    done = recall.load_json(out, {})
    owed = [name for name in told["candidates"] if name not in done]
    failed = []
    with ThreadPoolExecutor(recall.JOBS) as pool:
        jobs = {name: pool.submit(work, folder, told, name) for name in owed}
    for name, job in jobs.items():
        why = job.exception()
        if why and not isinstance(why, RefusedError):
            raise why
        if why or job.result() is None:
            failed.append(f"{name}: {why or 'its child failed: run it again'}")
            continue
        done[name] = job.result()
        recall.dump(out, done)
    if failed:
        raise RefusedError("; ".join(failed))
    return done


def do_run(folder, told, _log):
    ensure_canary(told["model"])
    out = folder / "gate/plain-critic.json"
    for name, got in each_candidate(folder, told, out, run_plain).items():
        print(f"{name}: {len(got['findings'])} finding(s), {got['tokens']} tokens")


def do_match(folder, told, _log):
    if recall.JUDGE_MODEL == told["model"]:
        raise RefusedError(
            f"the matcher would be the critics' own model, {told['model']}: set JUDGE_MODEL to another version"
        )
    ensure_canary(told["model"])
    out = folder / "gate/plain-only.json"
    for name, got in each_candidate(folder, told, out, run_match).items():
        print(f"{name}: {len(got['faults'])} plain-only, {got['tokens']} tokens")
        for f in got["faults"]:
            print(f"  {f['severity']} {scoring.one_line(f['where'], f['fault'])}")


def log_row(told, name, faults):
    count = {s: sum(f["severity"] == s for f in faults) for s in SEVERITIES}
    ends = {k: sum(f["outcome"] == o for f in faults) for o, k in OUTCOMES.items()}
    return {
        "date": datetime.datetime.now().astimezone().date().isoformat(),
        **{k: told[k] for k in ("project", "ticket", "round")},
        "candidate": name,
        "model": told["model"],
        "plain_only": count,
        **ends,
        "report": told["report"],
    }


def do_log(folder, told, log):
    vault = log.resolve().parent.parent
    if (vault / ".git").is_dir():
        raise RefusedError(
            f"{vault} is the vault's main checkout, which takes no commits: run log from a worktree of it"
        )
    matched = read(folder / "gate/plain-only.json")
    for name in told["candidates"]:
        if name not in matched:
            raise RefusedError(f"{name} is not matched: run match first")
        for f in matched[name]["faults"]:
            if f["outcome"] not in OUTCOMES:
                raise RefusedError(
                    f"{name}: {f['fault']!r} has the outcome {f['outcome']!r}, not one of {', '.join(OUTCOMES)}"
                )
    before = log.read_text() if log.exists() else ""
    rows = [log_row(told, n, matched[n]["faults"]) for n in told["candidates"]]
    draft = WORK / f"log-{os.getpid()}.jsonl"
    draft.parent.mkdir(parents=True, exist_ok=True)
    draft.write_text(before + "".join(json.dumps(r) + "\n" for r in rows))
    try:
        cmd = ["node", VAULT / "plain-critic-log.mts", "--log", draft]
        checked = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if checked.returncode:
            raise RefusedError(checked.stderr.strip())
        with log.open("a") as out:
            out.write(draft.read_text()[len(before) :])
    finally:
        draft.unlink()
    print(f"{len(rows)} row(s) added to {log}: commit it there. In the round record:")
    names = ", ".join(told["candidates"])
    print(f"<!-- round-record: {told['ticket']} r{told['round']}: {names} -->")
    for name in told["candidates"]:
        for f in matched[name]["faults"]:
            if f["severity"] in SERIOUS and f["outcome"] != "not-there":
                said = scoring.one_line(f["where"], f["fault"])
                print(f"VAULT FAILURE {name} {f['severity']}: {said}")


MODES = {"run": do_run, "match": do_match, "log": do_log}


def main(argv):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("mode", choices=list(MODES))
    ap.add_argument("folder", type=pathlib.Path)
    ap.add_argument("--log", type=pathlib.Path, default=LOG, help="another log file")
    args = ap.parse_args(argv)
    try:
        MODES[args.mode](args.folder, read_round(args.folder), args.log)
    except RefusedError as e:
        print(f"plain-critic.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
