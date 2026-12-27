#!/usr/bin/env python3
"""Usage: python3 kits/recall/tools/recall.py <mode> [--pages p01,...] [--critics P=4,W,T,G] [--jobs 3]

  private   fetch the private half (health pages and their faults) into private/recall/
  packets   make each page's packet: its shots, brief and parts map
  confirm   a second reader on each known fault: does the page have it?
  critics   run each critic the times --critics gives: P plain, W whole-page, T type, G gate (one child a pass),
            A to F variants of W (README.md)
  match     three text-only scorers a page: which findings name each known fault
  group     one text-only scorer a page: which findings name the same fault
  real      two readers a page, a third on their splits: is each grouped fault there?
  tally     recall, real faults found and cost, for each critic and side [--out <file>]

Run them in that order with one --critics throughout. A finished child is skipped, so a rerun resumes; a usage limit
stops the run. Every mode but private writes to $RECALL_WORK or .claude/tmp/recall/, and none that starts a child does so
until canary.json there holds (calibration-critic.js --canary). HEALTH_REPO names the private pages' clone,
~/health-and-fitness by default, and RECALL_SET and RECALL_PRIVATE a set's public and private halves.
"""

import argparse
import collections
import io
import json
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple

HERE = pathlib.Path(__file__).resolve().parent
VAULT = HERE.parents[2]
SET = pathlib.Path(os.environ.get("RECALL_SET") or HERE.parent)
KIT = VAULT / "kits/planted-faults"
SCRIPTS = VAULT / "plugin/skills/design-round/scripts"
PRIVATE = pathlib.Path(os.environ.get("RECALL_PRIVATE") or VAULT / "private/recall")
WORK = pathlib.Path(
    os.environ.get("RECALL_WORK") or VAULT / ".claude/tmp/recall"
).resolve()
os.environ["KIT_WORK"] = str(WORK)
sys.path[:0] = [str(HERE), str(KIT / "tools"), str(SCRIPTS)]
import runner  # noqa: E402
import scoring  # noqa: E402
import siblings  # noqa: E402

CRITIC_MODEL = os.environ.get("CRITIC_MODEL", "claude-opus-5-6")
JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "claude-sonnet-5-6")
STORE = {"W": "whole-page", "T": "type"}
WHOLE_FILES = ("house-principles.md", "first-visit-trust.md", "tone.md")
RECORD_FILES = ("records.md", "sections.md")
LENSES = "lenses.md"


class Variant(NamedTuple):
    cuts: tuple[str, ...] = ()
    rules: tuple[str, ...] = (*RECORD_FILES, *WHOLE_FILES, LENSES)
    task: str | None = None


# W with parts of its prompt and rules taken out, #829
VARIANTS = {
    "A": Variant(("records",), (*WHOLE_FILES, LENSES)),
    "B": Variant(("records", "scripts"), (*WHOLE_FILES, LENSES)),
    "C": Variant(("scripts",), (LENSES,), "lenses-task.md"),
    "D": Variant(("restraint",)),
    "E": Variant(("scripts", "restraint"), (LENSES,), "lenses-task.md"),
}
LOOK_FIRST = "F"
CUTS = {
    "records": (
        r" `rules/records\.md` lists the house records.*?answers the type records apart\.",
        r" The (?:`\w+`(?: and )?)+ records\.",
    ),
    "scripts": (
        r"- `parts\.txt`: [^\n]*\n",
        r", `parts\.txt`(?= and every file)",
        r", with `parts\.txt` for what acts",
        r"Out of scope: [^\n]*\n\n",
    ),
    "restraint": (r"\*\*No change for the sake of change\.\*\* [^\n]*\n\n",),
}
SOURCES = ("luc", "luc-unreviewed", "hcb", "plain13")
MATCHERS = (1, 2, 3)  # guess, #828
CRITICS = "P=4,W,T,G"  # guess, #828
JOBS = 3  # guess, #828
SETTLE_MS = 2500  # guess, #828
USAGE = (
    "input_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
    "output_tokens",
)
MODES = ("private", "packets", "confirm", "critics", "match", "group", "real", "tally")
CHILD_MODES = MODES[2:-1]

SCROLLED = "A pane scrolls inside the page: after the full page, the last shots show the screen with that pane scrolled down."
PANES = """() => [...document.querySelectorAll("body *")]
  .filter((e) => /auto|scroll/.test(getComputedStyle(e).overflowY) && e.clientHeight)
  .map((e, i) => { e.dataset.pane = i; return e; })
  .filter((e) => e.scrollHeight > e.clientHeight)
  .map((e) => [e.dataset.pane, Math.ceil(e.scrollHeight / e.clientHeight) - 1])"""
SCROLL_PANE = """(e) => { e.scrollIntoView({ behavior: "instant", block: "nearest" });
  e.scrollBy({ top: e.clientHeight, behavior: "instant" }); }"""

SHOTS_LINE = re.compile(r"^- `shots/`: .*$", re.MULTILINE)
SHOTS = (
    "- `shots/`: the page rendered after its scripts ran, as `shot-NN` slices from top to bottom (`shot-01` is the first"
    " screen), each one screen of the size `brief.md` gives."
)
GATE_SHOTS = "one page: `brief.md`, `shots/` (`shot-NN`, one screen each, top to bottom) and `look.txt`, the questions."

PLAIN_PROMPT = """You are a fresh design critic, judging one web page. You see it for the first time.

Your working folder holds:
- `brief.md`: what the page is, who uses it and on what screen.
{SHOTS}

Read `brief.md` and every image before you judge. Then list every design fault you see on the page, over its full height: anything a good designer would want fixed for the people who use it.
"""

GATE_PROMPT = """You are a fresh design critic. Your working folder holds {GATE_SHOTS} Read every image before you judge.

Answer every question in `look.txt` for the page: yes, no or unsure, each with one line of evidence saying what you saw and where. Yes passes, and so does a question the page has nothing for. Answer unsure where the shots cannot settle it; never guess. Answer only these questions.

Reply with only one JSON object in a ```json fence: {"answers": {"<question id>": {"answer": "yes | no | unsure", "evidence": "one line"}}}, every question id present."""

MATCH_PROMPT = """You are scoring a test of design critics. Several critics judged one web page that has some known faults. Your working folder holds `faults.json` (the known faults, each with an id) and `findings.json` (every finding the critics made, each with an id, shuffled).

For each known fault, list the findings that name it, each at one level:
- "full": the finding names the same deficiency in the same part. A designer who fixed what the finding says would have fixed the known fault.
- "part": the finding is about the same part, or the same deficiency, but only partly the known fault: wider, narrower, or a neighbouring problem.
Leave out a finding that is neither. A finding may match more than one fault. Judge only what the words say.

Reply with only one JSON object in a ```json fence: {"matches": {"<fault id>": {"<finding id>": "full | part"}}}, every fault id present, an empty object where no finding names it."""

GROUP_PROMPT = """Your working folder holds `findings.json`: design faults several critics reported on one web page, each with an id, shuffled. Group the findings that name the same fault: the same deficiency in the same part. A finding that names two distinct faults goes with the one it leads with. Do not merge two faults because they share a part or a theme.

Reply with only one JSON object in a ```json fence: {"groups": [{"fault": "the shared fault in one line, with where it sits", "findings": ["f1", "f7"]}]}, every finding id in exactly one group."""

REAL_PROMPT = """You are a senior designer checking a list of reported design faults against one web page. Your working folder holds `brief.md` (what the page is, who uses it and on what screen), `shots/` (the page in `shot-NN` slices, one screen each, top to bottom) and `faults.json` (the reported faults, each with an id). Read `brief.md` and every image first.

Give each fault a verdict:
- "fix": the shots show it, and it makes the page worse enough for the people who use it that a good designer would fix it.
- "minor": the shots show it and it is a fault, but a small one.
- "absent": the shots do not show it, or what they show is no fault.
- "unsure": still shots cannot settle it.
Judge each on its own. The list may hold many real faults or few.

Reply with only one JSON object in a ```json fence: {"verdicts": {"<fault id>": {"verdict": "fix | minor | absent | unsure", "why": "a few words"}}}, every fault id present."""


def load_json(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def pages():
    return {
        p["id"]: p
        for p in load_json(SET / "pages.json")["pages"]
        + load_json(PRIVATE / "pages.json", [])
    }


def all_known():
    return load_json(SET / "key.json") + load_json(PRIVATE / "key.json", [])


def known_on(chosen):
    return [r for r in all_known() if r["page"] in chosen]


def key(chosen):
    said = confirm_verdicts(chosen)
    return [
        r
        for r in known_on(chosen)
        if r["source"] != "plain13" or said[r["id"]] in scoring.REAL
    ]


def fetch_private():
    where = load_json(SET / "pages.json")["private"]
    half = {"pages": [], "key": []}
    for comment in where["comments"]:
        body = subprocess.run(
            [
                os.environ.get("WFC_GH") or "gh",
                "api",
                f"repos/{where['repo']}/issues/comments/{comment}",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        got = scoring.private_half(json.loads(body)["body"])
        half = {k: half[k] + got[k] for k in half}
    dump(PRIVATE / "pages.json", half["pages"])
    dump(PRIVATE / "key.json", half["key"])
    print(f"{PRIVATE}: {len(half['pages'])} pages, {len(half['key'])} faults")


def private_source(page):
    out = WORK / "sources" / page["id"]
    if not out.exists():
        repo = os.environ.get("HEALTH_REPO") or pathlib.Path.home() / page["repo"]
        folder = os.path.dirname(page["path"])
        tar = subprocess.run(
            ["git", "-C", str(repo), "archive", page["sha"], folder],
            capture_output=True,
            check=True,
        ).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(out, filter="data")
    return out / page["path"]


def slices(image, height):
    for n, top in enumerate(range(0, image.height, height), 1):
        yield n, image.crop((0, top, image.width, min(image.height, top + height)))


def shoot(page, html, out):
    from PIL import Image
    from playwright.sync_api import sync_playwright

    width, height = page["viewport"]
    page_shot = siblings.load(str(SCRIPTS), "page-shot.py")
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--allow-file-access-from-files"])
        tab = browser.new_page(viewport={"width": width, "height": height})
        if page.get("clock"):
            tab.clock.set_fixed_time(page["clock"])
        tab.goto(html.resolve().as_uri(), wait_until="load")
        tab.wait_for_timeout(SETTLE_MS)
        full = out / "full.png"
        page_shot.save(tab, str(full))
        scrolled = []
        for pane, screens in tab.evaluate(PANES):
            for _ in range(screens):
                tab.eval_on_selector(f'[data-pane="{pane}"]', SCROLL_PANE)
                scrolled.append(tab.screenshot())
        browser.close()
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(full) as image:
        for n, cut in slices(image.convert("RGB"), height):
            cut.save(out / f"shot-{n:02d}.png")
    full.unlink()
    for m, shot in enumerate(scrolled, n + 1):
        (out / f"shot-{m:02d}.png").write_bytes(shot)
    return bool(scrolled)


def make_packet(page):
    packet = WORK / "packets" / page["id"]
    if (packet / "parts.txt").exists():
        return
    packet.mkdir(parents=True, exist_ok=True)
    brief = page["brief"]
    if page.get("sha"):
        html = private_source(page)
        scrolled = shoot(page, html, packet / "shots")
        if scrolled:
            brief = f"{brief} {SCROLLED}"
    else:
        html = SET / "hcb" / page["id"] / "page.html"
        shutil.copytree(html.parent / "shots", packet / "shots", dirs_exist_ok=True)
    width, height = page["viewport"]
    (packet / "brief.md").write_text(
        f"# The page\n\n{brief}\n\nScreen: {width} × {height} px, the size each shot shows.\n"
    )
    runner.parts_of(html, packet)
    runner.log("packet", page["id"], len(list((packet / "shots").iterdir())), "shots")


def rules_folder(critic):
    out = WORK / "rules" / critic
    if not (out / "sections.md").exists():
        subprocess.run(
            [
                sys.executable,
                str(KIT / "tools/store-refs.py"),
                str(VAULT / "plugin/skills"),
                STORE[critic],
                str(out),
            ],
            check=True,
            capture_output=True,
            cwd=VAULT,
        )
        if critic == "W":
            for f in WHOLE_FILES:
                shutil.copy(
                    VAULT / "plugin/skills/design-critique/references" / f, out / f
                )
            shutil.copy(KIT / "prompts/refs/lenses.md", out / "lenses.md")
    return out


def look_lists():
    out = WORK / "rules/G"
    if not out.exists():
        cmd = [
            "node",
            str(SCRIPTS / "gate.js"),
            "list",
            "--asset",
            "web-surface",
            "--fact",
            "has-cta",
            "--look",
        ]
        store = str(VAULT / "plugin/skills/design-critique/rules")

        def cut(*more):
            return subprocess.run(
                [*cmd, *more, store], capture_output=True, text=True, check=True
            ).stdout

        whole = cut()
        passes = scoring.pass_count(
            whole, len(runner.QUESTION.findall(whole)), runner.LOOK_LIMIT
        )
        texts = (
            [cut("--pass", str(n)) for n in range(1, passes + 1)]
            if passes > 1
            else [whole]
        )
        out.mkdir(parents=True)
        for n, text in enumerate(texts, 1):
            (out / f"look-{n}.txt").write_text(text)
    return sorted(out.glob("look-*.txt"))


def questions(look):
    return {
        q: words
        for q, words in runner.QUESTION.findall(look.read_text())
        if q != runner.PARTS_QUESTION
    }


def vault_prompt(critic):
    head = (KIT / "prompts/common-head.md").read_text().replace("{EXTRA_FILES}\n", "")
    head, swapped = SHOTS_LINE.subn(SHOTS, head)
    if swapped != 1:
        raise ValueError("common-head.md names shots/ on no one line")
    task = (KIT / "prompts" / {"W": "WM.md", "T": "TT1.md"}[critic]).read_text()
    return head + task


def variant_prompt(critic):
    if critic == LOOK_FIRST:
        return (HERE.parent / "prompts/look-first.md").read_text()
    variant = VARIANTS[critic]
    text = vault_prompt("W")
    for pattern in (p for name in variant.cuts for p in CUTS[name]):
        text, n = re.subn(pattern, "", text, flags=re.DOTALL)
        if not n:
            raise ValueError(f"the whole-page prompt no longer holds {pattern}")
    if variant.task:
        head = text[: text.index("\n**Your task:")]
        text = head + (HERE.parent / "prompts" / variant.task).read_text()
    return text


class Job(NamedTuple):
    run: int
    critic: str
    page: str
    n: int | None = None
    look: pathlib.Path | None = None

    @property
    def folder(self):
        return WORK / f"runs/r{self.run}/{self.critic}{self.n or ''}/{self.page}"


def fill(folder, page, *files):
    packet = WORK / "packets" / page
    folder.mkdir(parents=True, exist_ok=True)
    for f in ("brief.md", *files):
        shutil.copy(packet / f, folder / f)
    shutil.copytree(packet / "shots", folder / "shots", dirs_exist_ok=True)


def child(folder, prompt, expect, *, model, valid=None):
    ok = runner.run_child(
        folder, prompt, runner.READ_ONLY, expect, valid=valid, model=model
    )
    runner.log("done" if ok else "FAILED", folder.relative_to(WORK))
    return ok


def critic_jobs(run, critic, page):
    if critic == "G":
        for n, look in enumerate(look_lists(), 1):
            yield Job(run, critic, page, n, look)
    else:
        yield Job(run, critic, page)


def run_critic(job):
    critic, page, folder = job.critic, job.page, job.folder
    if (folder / "result.json").exists():
        return True
    tail = (KIT / "prompts/common-tail.md").read_text()
    if critic == "P":
        fill(folder, page)
        prompt = PLAIN_PROMPT.replace("{SHOTS}", SHOTS) + tail
        return child(folder, prompt, "findings", model=CRITIC_MODEL)
    if critic == "G":
        fill(folder, page)
        shutil.copy(job.look, folder / "look.txt")
        asked = list(questions(job.look))
        return child(
            folder,
            GATE_PROMPT.replace("{GATE_SHOTS}", GATE_SHOTS),
            "answers",
            model=CRITIC_MODEL,
            valid=lambda parsed: scoring.unanswered(parsed, asked, runner.LOOKED),
        )
    if critic in STORE:
        prompt, rules = vault_prompt(critic), None
    else:
        prompt = variant_prompt(critic).replace("{SHOTS}", SHOTS)
        rules = VARIANTS.get(critic, Variant()).rules
    fill(folder, page, *(["parts.txt"] if "parts.txt" in prompt else []))
    source = rules_folder(critic if critic in STORE else "W")
    (folder / "rules").mkdir(exist_ok=True)
    for f in source.iterdir():
        if rules is None or f.name in rules:
            shutil.copy(f, folder / "rules" / f.name)
    return child(folder, prompt + tail, "findings", model=CRITIC_MODEL)


def findings(run, critic, page):
    out = []
    for job in critic_jobs(run, critic, page):
        got = load_json(job.folder / "result.json")
        if got is None:
            raise SystemExit(f"no {critic} r{run} on {page}: run critics first")
        if critic == "G":
            asked = questions(job.look)
            said = [
                (q, "", a["evidence"])
                for q, a in got["parsed"]["answers"].items()
                if q in asked and a["answer"].lower() == "no"
            ]
        else:
            said = [
                (i, f.get("where", ""), f.get("fault", ""))
                for i, f in enumerate(got["parsed"]["findings"])
            ]
        out += [
            {"src": f"r{run}:{critic}:{i}", "fault": scoring.one_line(where, fault)}
            for i, where, fault in said
        ]
    return out


def asked_runs(runs, critics=None):
    return [
        (run, critic)
        for critic, n in runs.items()
        for run in range(1, n + 1)
        if critics is None or critic in critics
    ]


def pooled(page, runs):
    return [f for run, critic in asked_runs(runs) for f in findings(run, critic, page)]


def score_folder(kind, page, reader=1):
    return WORK / f"runs/score/{kind}/{page}-{reader}"


def blind(folder, name, rows, *, seed):
    ids = folder.parent / f"{folder.name}.ids.json"
    order = list(rows)
    random.Random(seed).shuffle(order)
    mapping = {f"{name[0]}{i}": r["src"] for i, r in enumerate(order, 1)}
    if ids.exists():
        if set(load_json(ids).values()) != set(mapping.values()):
            raise SystemExit(
                f"{folder} scored other {name}: give this test its own RECALL_WORK"
            )
        return load_json(ids)
    folder.mkdir(parents=True, exist_ok=True)
    dump(ids, mapping)
    shown = [
        {"id": f"{name[0]}{i}", **{k: v for k, v in r.items() if k != "src"}}
        for i, r in enumerate(order, 1)
    ]
    dump(folder / f"{name}.json", shown)
    return mapping


def fault_rows(page, rows):
    return [
        {"src": r["id"], "fault": r["what"], "where": r.get("where", "")}
        for r in rows
        if r["page"] == page
    ]


def run_match(job):
    page, reader, runs = job
    folder = score_folder("match", page, reader)
    known = fault_rows(page, key([page]))
    fids = blind(folder, "findings", pooled(page, runs), seed=f"m{page}{reader}")
    kfolder = folder.parent / f"{folder.name}-known"
    kids = blind(kfolder, "known", known, seed=f"k{page}{reader}")
    shown = load_json(kfolder / "known.json")
    dump(folder / "faults.json", shown)
    return child(
        folder,
        MATCH_PROMPT,
        "matches",
        model=JUDGE_MODEL,
        valid=lambda p: scoring.unmatched(p, kids, fids),
    )


def run_group(job):
    page, runs = job
    folder = score_folder("group", page)
    ids = blind(folder, "findings", pooled(page, runs), seed=f"g{page}")
    return child(
        folder,
        GROUP_PROMPT,
        "groups",
        model=JUDGE_MODEL,
        valid=lambda p: scoring.ungrouped(p, ids),
    )


def groups(page):
    folder = score_folder("group", page)
    ids = load_json(folder.parent / f"{folder.name}.ids.json")
    got = load_json(folder / "result.json")["parsed"]["groups"]
    return [
        {
            "src": f"{page}.g{i}",
            "fault": g["fault"],
            "found_by": sorted(ids[f] for f in g["findings"]),
        }
        for i, g in enumerate(got, 1)
    ]


def verdicts(folder):
    ids = load_json(folder.parent / f"{folder.name}.ids.json")
    got = load_json(folder / "result.json")
    if ids is None or got is None:
        return {}
    return {
        ids[k]: v["verdict"] for k, v in got["parsed"]["verdicts"].items() if k in ids
    }


def run_reader(folder, page, rows, seed):
    if not rows:
        return True
    ids = blind(folder, "faults", rows, seed=seed)
    fill(folder, page)
    return child(
        folder,
        REAL_PROMPT,
        "verdicts",
        model=JUDGE_MODEL,
        valid=lambda p: scoring.unjudged(p, ids),
    )


def group_rows(page, only=None):
    return [
        {"src": g["src"], "fault": g["fault"]}
        for g in groups(page)
        if only is None or g["src"] in only
    ]


def split_of(page):
    a, b = (verdicts(score_folder("real", page, r)) for r in (1, 2))
    return {g for g in a if (a[g] in scoring.REAL) != (b.get(g) in scoring.REAL)}


def run_real(job):
    page, reader = job
    only = split_of(page) if reader == 3 else None
    return run_reader(
        score_folder("real", page, reader),
        page,
        group_rows(page, only),
        f"r{page}{reader}",
    )


def real_verdicts(page):
    readers = [verdicts(score_folder("real", page, r)) for r in (1, 2, 3)]
    return {g: scoring.settled([r[g] for r in readers if g in r]) for g in readers[0]}


def run_confirm(page):
    return run_reader(
        score_folder("confirm", page),
        page,
        fault_rows(page, all_known()),
        f"c{page}",
    )


def confirm_verdicts(chosen):
    out = {}
    for page in sorted({r["page"] for r in known_on(chosen)}):
        got = verdicts(score_folder("confirm", page))
        if not got:
            raise SystemExit(f"no second reader on {page}: run confirm first")
        out.update(got)
    return out


def fault_levels(page):
    votes = collections.defaultdict(list)
    out = {}
    for reader in MATCHERS:
        folder = score_folder("match", page, reader)
        fids = load_json(folder.parent / f"{folder.name}.ids.json")
        kids = load_json(folder.parent / f"{folder.name}-known.ids.json")
        out |= {fault: {} for fault in kids.values()}
        for k, found in load_json(folder / "result.json")["parsed"]["matches"].items():
            for f, level in found.items():
                votes[kids[k], fids[f]].append(scoring.LEVELS[level])
    for (fault, src), levels in votes.items():
        agreed = scoring.agreed_level(levels)
        if agreed:
            out[fault][src] = agreed
    return out


def cost_of(run, critic, page):
    tokens = dollars = 0
    for job in critic_jobs(run, critic, page):
        got = load_json(job.folder / "result.json")
        tokens += sum(got["usage"].get(k) or 0 for k in USAGE)
        dollars += got["cost"] or 0
    return tokens, dollars


def side_cost(side, chosen, runs):
    critic, k = scoring.times(side)
    critics = scoring.members(critic, runs)
    tokens = dollars = 0
    for run, c in asked_runs(runs, critics):
        for page in chosen:
            t, d = cost_of(run, c, page)
            tokens += t / runs[c] / len(chosen)
            dollars += d / runs[c] / len(chosen)
    return tokens * k, dollars * k


def recall_table(rows, levels, runs, subject):
    named = [levels[r["id"]] for r in rows]
    items = [(subject[r["page"]], levels[r["id"]]) for r in rows]
    alone = collections.defaultdict(list)
    for r in rows:
        alone[scoring.only_critic(levels[r["id"]], runs, 2)].append(r["id"])
    return {
        "faults": len(rows),
        "page versions": len({r["page"] for r in rows}),
        "pages": len({page for page, _ in items}),
        **{s: scoring.both_levels(named, s, runs) for s in scoring.sides(runs)},
        **{
            f"{side} against {rival}": {
                name: scoring.versus(items, (side, rival), runs, n)
                for name, n in scoring.MATCHED
            }
            for side, rival in scoring.rivals(runs)
        },
        "full match by one critic alone": {c: alone[c] for c in runs},
        "full match by no critic": [
            r["id"]
            for r in rows
            if not any(scoring.runs_naming(levels[r["id"]], c, 2) for c in runs)
        ],
    }


def found_table(judged, side, chosen, runs):
    count = collections.Counter()
    for _, by, verdict in judged:
        count[verdict] += float(scoring.rate(side, by, runs)) / len(chosen)
    tokens, dollars = side_cost(side, chosen, runs)
    real = count["fix"] + count["minor"]
    return {
        **{f"{v} a page": round(count[v], 2) for v in scoring.VERDICTS},
        "tokens a page": round(tokens),
        "list price a page, USD": round(dollars, 3),
        "fix or minor per 100k tokens": round(real / tokens * 1e5, 2),
        "fix per 100k tokens": round(count["fix"] / tokens * 1e5, 2),
        "fix or minor per USD": round(real / dollars, 2),
    }


def tally(chosen, runs):
    known = key(chosen)
    subject = scoring.subjects(pages().values())
    levels = {}
    for page in sorted({r["page"] for r in known}):
        levels |= fault_levels(page)
    said = confirm_verdicts(chosen)
    by_source = {s: [r for r in known if r["source"] == s] for s in SOURCES}
    out = {
        "runs": runs,
        "page versions": len(chosen),
        "pages": len({subject[p] for p in chosen}),
        "second reader on the known faults": {
            source: collections.Counter(
                said[r["id"]] for r in known_on(chosen) if r["source"] == source
            )
            for source in SOURCES
        },
        "recall": {
            source: recall_table(rows, levels, runs, subject)
            for source, rows in by_source.items()
            if rows
        },
    }
    if by_source["hcb"]:
        out["agreement with one HCB judge"] = scoring.judge_agreement(
            by_source["hcb"], levels, runs, load_json(SET / "pages.json")["judges"]
        )
    judged = [
        (subject[p], g["found_by"], said_real[g["src"]])
        for p in chosen
        for said_real in [real_verdicts(p)]
        for g in groups(p)
    ]
    out["found"] = {
        side: found_table(judged, side, chosen, runs) for side in scoring.sides(runs)
    }
    for side, rival in scoring.rivals(runs):
        for name, kept in (("fix or minor", scoring.REAL), ("fix", ("fix",))):
            items = [(page, by) for page, by, verdict in judged if verdict in kept]
            out["found"][f"{side} against {rival}, {name}"] = scoring.versus(
                items, (side, rival), runs
            )
    return out


def spread(jobs, work, workers):
    with ThreadPoolExecutor(workers) as pool:
        done = list(pool.map(work, jobs))
    if not all(done):
        raise SystemExit(f"{done.count(False)} of {len(done)} not done: run it again")


def pick(names, known):
    if not names:
        return sorted(known)
    unknown = sorted(set(names) - set(known))
    if unknown:
        raise SystemExit(f"no page {', '.join(unknown)}")
    return sorted(names)


def run_counts(text):
    counts = {}
    for part in text.split(","):
        critic, _, n = part.partition("=")
        if critic not in scoring.ARM or not (n or "1").isdigit() or int(n or 1) < 1:
            raise argparse.ArgumentTypeError(
                f"{part}: a critic of {', '.join(scoring.ARM)}, then =<runs>"
            )
        counts[critic] = int(n or 1)
    return counts


def options(argv):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("mode", choices=list(MODES))
    ap.add_argument("--pages", type=lambda s: s.split(","))
    ap.add_argument("--critics", type=run_counts, default=CRITICS)
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--out")
    return ap.parse_args(argv)


def main(argv):
    args = options(argv)
    if args.mode == "private":
        return fetch_private()
    known = pages()
    chosen = pick(args.pages, known)
    runs = args.critics
    if args.mode in CHILD_MODES:
        runner.require_canary(model=CRITIC_MODEL)
    if args.mode == "packets":
        for p in chosen:
            make_packet(known[p])
    elif args.mode == "critics":
        for c in STORE:
            rules_folder(c)
        jobs = [
            j
            for run, c in asked_runs(runs)
            for p in chosen
            for j in critic_jobs(run, c, p)
        ]
        spread(jobs, run_critic, args.jobs)
    elif args.mode == "confirm":
        spread(
            [p for p in chosen if fault_rows(p, all_known())], run_confirm, args.jobs
        )
    elif args.mode == "match":
        with_faults = [p for p in chosen if fault_rows(p, key([p]))]
        spread(
            [(p, r, runs) for p in with_faults for r in MATCHERS], run_match, args.jobs
        )
    elif args.mode == "group":
        spread([(p, runs) for p in chosen], run_group, args.jobs)
    elif args.mode == "real":
        spread([(p, r) for p in chosen for r in (1, 2)], run_real, args.jobs)
        spread([(p, 3) for p in chosen if split_of(p)], run_real, args.jobs)
    else:
        result = tally(chosen, runs)
        if args.out:
            dump(pathlib.Path(args.out), result)
        print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
