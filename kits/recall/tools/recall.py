#!/usr/bin/env python3
"""Usage: python3 kits/recall/tools/recall.py <mode> [--pages p01,...] [--critics P=4,W,G] [--jobs 3]

  private   fetch the private half (the founder's projects' pages and their faults) into private/recall/
  packets   make each page's packet: its shots, brief and parts map
  confirm   a second reader on each known fault: does the page have it?
  critics   run each critic the times --critics gives: P plain, W whole-page, G gate (one child a pass),
            O the earlier whole-page critic, A to F its variants, K the W before, H to J its variants (README.md)
  match     three text-only scorers a page: which findings name each known fault
  group     one text-only scorer a page: which findings name the same fault
  real      two readers a page, a third on their splits: is each grouped fault there?
  tally     recall, real faults found and cost, for each critic and side [--out <file>]

  due       say whether a run is due: what a vault critic reads is not what was last scored, and none was scored today
            [--file: only where this checkout holds main's text, and file the run's ticket] [--today <YYYY-MM-DD>]
  stored    lay the last scored replies into the work folder, and print the --critics a due run takes

Run private to tally in that order with one --critics throughout; a due run takes stored after packets (README.md). A
finished child is skipped, so a rerun resumes; a usage limit stops the run. Every mode but private and due writes to
$RECALL_WORK or .claude/tmp/recall/, and none that starts a child does so until canary.json there holds
(calibration-critic.js --canary). tally --out results-<n>.json also keeps the critics' replies as replies-<n>.json in the
private half, and files a ticket where the vault fails. RECALL_CLONES names the folder that holds the private pages'
clones, ~ by default, and RECALL_SET and RECALL_PRIVATE a set's public and private halves; the private half is
private/recall/ in the main checkout by default.
"""

import argparse
import collections
import datetime
import hashlib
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
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple

HERE = pathlib.Path(__file__).resolve().parent
VAULT = HERE.parents[2]
SET = pathlib.Path(os.environ.get("RECALL_SET") or HERE.parent)
KIT = VAULT / "kits/planted-faults"
SCRIPTS = VAULT / "plugin/skills/design-round/scripts"
WORK = pathlib.Path(
    os.environ.get("RECALL_WORK") or VAULT / ".claude/tmp/recall"
).resolve()
os.environ["KIT_WORK"] = str(WORK)
sys.path[:0] = [str(HERE), str(KIT / "tools"), str(SCRIPTS)]
import look_first  # noqa: E402
import regression  # noqa: E402
import runner  # noqa: E402
import scoring  # noqa: E402
import siblings  # noqa: E402
from fail_open import fail_open  # noqa: E402

PRIVATE = pathlib.Path(
    os.environ.get("RECALL_PRIVATE")
    or regression.main_checkout(VAULT) / "private/recall"
)
CRITIC_MODEL = os.environ.get("CRITIC_MODEL", "claude-opus-5-6")
JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "claude-sonnet-5-6")
WHOLE_FILES = ("house-principles.md", "first-visit-trust.md", "tone.md")
LENSES = "lenses.md"
ALL_BUT_RECORDS = (*WHOLE_FILES, LENSES)
RULES = {
    "W": runner.RULES["WM"],
    # #829
    "A": ALL_BUT_RECORDS,
    "B": ALL_BUT_RECORDS,
    "C": (LENSES,),
    "D": None,
    "E": (LENSES,),
    "F": None,
    "O": None,
    # #826
    "H": ("records.md",),
    "I": (*ALL_BUT_RECORDS, "records.md"),
    "J": (),
    "K": None,
}
SOURCES = ("luc", "luc-unreviewed", "hcb", "plain13")
MATCHERS = (1, 2, 3)  # guess, #828
CRITICS = "P=4,W,G"  # guess, #828
RUNS = 2  # measured, detects 0.43 a page, #942
JOBS = 3  # guess, #828
SETTLE_MS = 2500  # guess, #828
USAGE = (
    "input_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
    "output_tokens",
)
CHILD_MODES = ("confirm", "critics", "match", "group", "real")
MODES = ("private", "packets", *CHILD_MODES, "tally", "due", "stored")

SCROLLED = "A pane scrolls inside the page: after the full page, the last shots show the screen with that pane scrolled down."
PANES = """() => [...document.querySelectorAll("body *")]
  .filter((e) => /auto|scroll/.test(getComputedStyle(e).overflowY) && e.clientHeight)
  .map((e, i) => { e.dataset.pane = i; return e; })
  .filter((e) => e.scrollHeight > e.clientHeight)
  .map((e) => [e.dataset.pane, Math.ceil(e.scrollHeight / e.clientHeight) - 1])"""
SCROLL_PANE = """(e) => { e.scrollIntoView({ behavior: "instant", block: "nearest" });
  e.scrollBy({ top: e.clientHeight, behavior: "instant" }); }"""

CLICK = """<script>addEventListener("load", () => {{
  document.querySelector({selector}).click();
  document.documentElement.dataset.clicked = "";
}});</script>"""

SHOTS_LINE = re.compile(r"^- `shots/`: .*$", re.MULTILINE)
SHOTS = (
    "- `shots/`: the page rendered after its scripts ran, as `shot-NN` slices from top to bottom (`shot-01` is the first"
    " screen), each one screen of the size `brief.md` gives."
)
GATE_SHOTS = "one page: `brief.md`, `shots/` (`shot-NN`, one screen each, top to bottom) and `look.txt`, the questions."

TAIL = KIT / "prompts/common-tail.md"
PLAIN_PROMPT = HERE.parent / "prompts/P.md"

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


def now():
    return datetime.datetime.now().astimezone()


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
    for comment, listed in where["comments"].items():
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
        held = [r["id"] for r in got["key"] if r["source"] != "plain13"]
        if sorted(held) != sorted(listed):
            sys.exit(
                f"comment {comment} holds {', '.join(held)}: pages.json lists {', '.join(listed)}; make its ids under private.comments match"
            )
        half = {k: half[k] + got[k] for k in half}
    dump(PRIVATE / "pages.json", half["pages"])
    dump(PRIVATE / "key.json", half["key"])
    print(f"{PRIVATE}: {len(half['pages'])} pages, {len(half['key'])} faults")


def private_source(page):
    out = WORK / "sources" / page["id"]
    if not out.exists():
        clones = pathlib.Path(os.environ.get("RECALL_CLONES") or pathlib.Path.home())
        folder = os.path.dirname(page["path"]) or "."
        tar = subprocess.run(
            ["git", "-C", str(clones / page["repo"]), "archive", page["sha"], folder],
            capture_output=True,
            check=True,
        ).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(out, filter="data")
        if page.get("click"):
            with (out / page["path"]).open("a") as html:
                html.write(CLICK.format(selector=json.dumps(page["click"])))
    return out / page["path"]


def slices(image, height):
    for n, top in enumerate(range(0, image.height, height), 1):
        yield n, image.crop((0, top, image.width, min(image.height, top + height)))


def shoot(page, html, out):
    from PIL import Image
    from playwright.sync_api import sync_playwright

    width, height = page["viewport"]
    page_shot = siblings.load(str(SCRIPTS), "page-shot.py")
    page_runner = siblings.load(str(SCRIPTS), "runner.py")
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=["--allow-file-access-from-files", *page_runner.HINTING_ARGS]
        )
        tab = browser.new_page(viewport={"width": width, "height": height})
        if page.get("clock"):
            tab.clock.set_fixed_time(page["clock"])
        tab.goto(html.resolve().as_uri(), wait_until="load")
        tab.wait_for_timeout(SETTLE_MS)
        if page.get("click") and not tab.query_selector("html[data-clicked]"):
            sys.exit(
                f"{page['id']}: click {page['click']} finds nothing on the page; correct it in its comment"
            )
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


CUTTING = threading.Lock()


def rules_folder(root):
    out = root / "W"
    if not (out / "sections.md").exists():
        subprocess.run(
            [
                sys.executable,
                str(KIT / "tools/store-refs.py"),
                str(VAULT / "plugin/skills"),
                "whole-page",
                str(out),
            ],
            check=True,
            capture_output=True,
            cwd=VAULT,
        )
        for f in WHOLE_FILES:
            shutil.copy(VAULT / "plugin/skills/design-critique/references" / f, out / f)
        shutil.copy(KIT / "prompts/refs/lenses.md", out / LENSES)
    return out


def look_lists(root):
    out = root / "G"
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


def vault_prompt():
    prompt, swapped = SHOTS_LINE.subn(SHOTS, (KIT / "prompts/WM.md").read_text())
    if swapped != 1:
        raise ValueError("WM.md names shots/ on no one line")
    return prompt


def prompt_of(critic):
    if critic == "G":
        return GATE_PROMPT.replace("{GATE_SHOTS}", GATE_SHOTS)
    if critic == "P":
        return plain_prompt(SHOTS)
    if critic == "W":
        prompt = vault_prompt()
    else:
        prompt = (HERE.parent / f"prompts/{critic}.md").read_text()
    return prompt + TAIL.read_text()


def rule_files(critic, root):
    if critic == "P":
        return []
    if critic == "G":
        return look_lists(root)
    kept = RULES[critic]
    with CUTTING:
        source = rules_folder(root)
    return sorted(f for f in source.iterdir() if kept is None or f.name in kept)


def digest(critic, root):
    files = [[f.name, f.read_text()] for f in rule_files(critic, root)]
    given = json.dumps([CRITIC_MODEL, prompt_of(critic), files])
    return hashlib.sha256(given.encode()).hexdigest()


def scored_critics():
    return [scoring.PLAIN_CRITIC, *scoring.vault_critics(scoring.ARM)]


def pin_digests(critics):
    held = load_json(WORK / "digests.json", {})
    given = {c: digest(c, WORK / "rules") for c in critics if c in scored_critics()}
    moved = [c for c in given if held.get(c, given[c]) != given[c]]
    if moved:
        raise SystemExit(
            f"{', '.join(moved)}: the prompt, rules or model changed since this work folder's runs began: start again in a new RECALL_WORK"
        )
    dump(WORK / "digests.json", held | given)
    if not (WORK / "commit.json").exists():
        dump(WORK / "commit.json", regression.head(VAULT))
    return given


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


def child(folder, prompt, expect, *, model, valid=None, look_first_check=False):
    ok = runner.run_child(
        folder,
        prompt,
        expect,
        valid=valid,
        model=model,
        look_first_check=look_first_check,
    )
    runner.log("done" if ok else "FAILED", folder.relative_to(WORK))
    return ok


def critic_jobs(run, critic, page):
    if critic == "G":
        for n, look in enumerate(look_lists(WORK / "rules"), 1):
            yield Job(run, critic, page, n, look)
    else:
        yield Job(run, critic, page)


def plain_prompt(shots, kind="web page", it="page"):
    text = PLAIN_PROMPT.read_text()
    for slot, words in (("{SHOTS}", shots), ("{KIND}", kind), ("{IT}", it)):
        text = text.replace(slot, words)
    return text + TAIL.read_text()


def run_critic(job):
    critic, page, folder = job.critic, job.page, job.folder
    if runner.is_stored(folder, CRITIC_MODEL):
        return True
    prompt = prompt_of(critic)
    fill(folder, page, *(["parts.txt"] if "parts.txt" in prompt else []))
    if critic == "G":
        shutil.copy(job.look, folder / "look.txt")
        asked = list(questions(job.look))
        return child(
            folder,
            prompt,
            "answers",
            model=CRITIC_MODEL,
            valid=lambda parsed: scoring.unanswered(parsed, asked, runner.LOOKED),
        )
    for f in rule_files(critic, WORK / "rules"):
        (folder / "rules").mkdir(exist_ok=True)
        shutil.copy(f, folder / "rules" / f.name)
    return child(
        folder,
        prompt,
        "findings",
        model=CRITIC_MODEL,
        look_first_check=f"## {look_first.HEADING}" in prompt,
    )


def stored_file(run, critic, page):
    return WORK / f"runs/r{run}/{critic}/{page}/stored.json"


def findings(run, critic, page):
    stored = load_json(stored_file(run, critic, page))
    if stored:
        return [
            {"src": f"r{run}:{critic}:{i}", "fault": fault}
            for i, fault in stored["findings"]
        ]
    if scoring.ARM[critic] == scoring.LAST:
        return []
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
    said = {r["src"]: {k: v for k, v in r.items() if k != "src"} for r in rows}
    if ids.exists():
        then = load_json(ids)
        shown = load_json(folder / f"{name}.json")
        if said != {then[r.pop("id")]: r for r in shown}:
            raise SystemExit(
                f"{folder} scored other {name}: give this test its own RECALL_WORK"
            )
        return then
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
    known = fault_rows(page, key([page]))
    named = pooled(page, scoring.current(runs))
    ok, _ = match_child(
        score_folder("match", page, reader),
        known,
        named,
        seeds=(f"m{page}{reader}", f"k{page}{reader}"),
    )
    return ok


def known_folder(folder):
    return folder.parent / f"{folder.name}-known"


def match_child(folder, known, named, *, seeds):
    fids = blind(folder, "findings", named, seed=seeds[0])
    kfolder = known_folder(folder)
    kids = blind(kfolder, "known", known, seed=seeds[1])
    dump(folder / "faults.json", load_json(kfolder / "known.json"))
    ok = child(
        folder,
        MATCH_PROMPT,
        "matches",
        model=JUDGE_MODEL,
        valid=lambda p: scoring.unmatched(p, kids, fids),
    )
    return ok, kids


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


def tokens_of(reply):
    return sum(reply["usage"].get(k) or 0 for k in USAGE)


def cost_of(run, critic, page):
    stored = load_json(stored_file(run, critic, page))
    if stored:
        return stored["tokens"], stored["cost"]
    tokens = dollars = 0
    for job in critic_jobs(run, critic, page):
        got = load_json(job.folder / "result.json")
        tokens += tokens_of(got)
        dollars += got["cost"] or 0
    return tokens, dollars


def side_cost(side, chosen, runs):
    k = scoring.times(side)[1]
    critics = scoring.members(side, runs)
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


def spent():
    out = {}
    for name, sub in (("critics", "r*"), ("scoring", "score")):
        got = [load_json(f) for f in (WORK / "runs").glob(f"{sub}/**/result.json")]
        out[name] = {
            "children": len(got),
            "tokens": sum(tokens_of(g) for g in got),
            "list price, USD": round(sum(g["cost"] or 0 for g in got), 2),
        }
    return out


def last_pages(chosen, pooled_runs):
    last = [
        (run, c) for run, c in asked_runs(pooled_runs) if scoring.ARM[c] == scoring.LAST
    ]
    return [
        p for p in chosen if last and all(stored_file(*r, p).exists() for r in last)
    ]


def replies(chosen, runs):
    return {
        c: {
            str(run): {
                p: {
                    "findings": [
                        [f["src"].split(":", 2)[2], f["fault"]]
                        for f in findings(run, c, p)
                    ],
                    **dict(zip(("tokens", "cost"), cost_of(run, c, p), strict=True)),
                }
                for p in chosen
            }
            for run in range(1, n + 1)
        }
        for c, n in runs.items()
        if c in scored_critics()
    }


def tally(chosen, pooled_runs):
    runs = scoring.current(pooled_runs)
    known = key(chosen)
    subject = scoring.subjects(pages().values())
    levels = {}
    for page in sorted({r["page"] for r in known}):
        levels |= fault_levels(page)
    said = confirm_verdicts(chosen)
    by_source = {s: [r for r in known if r["source"] == s] for s in SOURCES}
    whole = (PRIVATE / "pages.json").exists() and set(chosen) == set(pages())
    digests = load_json(WORK / "digests.json", {}) if whole else {}
    out = {
        "scored": now().isoformat(timespec="minutes"),
        "commit": load_json(WORK / "commit.json"),
        "digests": {c: d for c, d in digests.items() if c in runs},
        "spent": spent(),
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
    pages_judged = [
        (p, g["found_by"], said_real[g["src"]])
        for p in chosen
        for said_real in [real_verdicts(p)]
        for g in groups(p)
    ]
    judged = [(subject[p], by, verdict) for p, by, verdict in pages_judged]
    if scoring.PLAIN_CRITIC in runs and scoring.vault_critics(runs):
        out["regression"] = scoring.regression(
            [(p, by) for p, by, verdict in pages_judged if verdict == "fix"],
            (chosen, last_pages(chosen, pooled_runs)),
            pooled_runs,
            subject,
        )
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


def keep_score(out, result, chosen, runs):
    dump(out, result)
    if not out.name.startswith("results-"):
        return
    kept = replies(chosen, scoring.current(runs))
    dump(PRIVATE / regression.replies_name(out.name), kept)
    whole = set(scored_critics()) <= set(result["digests"])
    if whole and result["regression"]["failed"]:
        before = regression.scored(SET, but=out.name)
        print(regression.file_failure(VAULT, out.name, result, before))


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


def due(today, *, file):
    if file and not regression.holds_main(VAULT):
        return
    with tempfile.TemporaryDirectory() as root:
        critics = scoring.vault_critics(scoring.ARM)
        given = {c: digest(c, pathlib.Path(root)) for c in critics}
    rows = regression.scored(SET)
    moved = regression.changed(rows, given)
    if not moved or regression.scored_on(rows, today):
        return
    print(f"recall run due: what {', '.join(moved)} reads is not what was last scored")
    if file:
        print(regression.file_run(VAULT, moved))


def lay_stored():
    critics = scored_critics()
    given, rows = pin_digests(critics), regression.scored(SET)
    asked = {}
    for critic in critics:
        same = critic not in regression.changed(rows, {critic: given[critic]})
        asked[critic] = RUNS
        if not same and critic == scoring.PLAIN_CRITIC:
            continue
        row = regression.newest(rows, critic)
        if row is None:
            continue
        kept = load_json(PRIVATE / regression.replies_name(row.name), {}).get(critic)
        if kept is None:
            raise SystemExit(
                f"no replies of {critic} in {PRIVATE / regression.replies_name(row.name)}, which {row.name} scored"
            )
        name = critic if same else f"{scoring.LAST}-{critic}"
        for run, by_page in kept.items():
            for page, reply in by_page.items():
                dump(stored_file(run, name, page), reply)
        if not same:
            asked[name] = len(kept)
    print(",".join(f"{c}={n}" for c, n in asked.items()))


def options(argv):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("mode", choices=list(MODES))
    ap.add_argument("--pages", type=lambda s: s.split(","))
    ap.add_argument("--critics", type=run_counts, default=CRITICS)
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--out")
    ap.add_argument("--file", action="store_true")
    ap.add_argument("--today", type=datetime.date.fromisoformat, default=now().date())
    return ap.parse_args(argv)


def main(argv):
    args = options(argv)
    if args.mode == "private":
        return fetch_private()
    if args.mode == "due":
        try:
            return due(args.today, file=args.file)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
            if not args.file:
                raise
            said = getattr(e, "stderr", None) or e
            print(f"recall run: could not tell whether one is due, or file it: {said}")
            return fail_open(e, "the session starts without the recall check")
    if args.mode == "stored":
        return lay_stored()
    known = pages()
    chosen = pick(args.pages, known)
    runs = args.critics
    if args.mode in CHILD_MODES:
        runner.require_canary(model=CRITIC_MODEL)
    if args.mode == "packets":
        for p in chosen:
            make_packet(known[p])
    elif args.mode == "critics":
        current = scoring.current(runs)
        pin_digests(current)
        jobs = [
            j
            for run, c in asked_runs(current)
            for p in chosen
            if not stored_file(run, c, p).exists()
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
        print(json.dumps(result, indent=1, ensure_ascii=False))
        if args.out:
            keep_score(pathlib.Path(args.out), result, chosen, runs)


if __name__ == "__main__":
    main(sys.argv[1:])
