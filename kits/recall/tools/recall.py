#!/usr/bin/env python3
"""Usage: python3 kits/recall/tools/recall.py <mode> [--pages p01,...] [--critics P=4,W,T,G] [--jobs 3]

  private   fetch the private half (health pages and their faults) into private/recall/
  packets   make each page's packet: its shots, brief and parts map
  confirm   a second reader on each known fault: does the page have it?
  critics   run each critic the times --critics gives: P plain, W whole-page, T type, G gate (one child a pass)
  match     three text-only scorers a page: which findings name each known fault
  group     one text-only scorer a page: which findings name the same fault
  real      two readers a page, a third on their splits: is each grouped fault there?
  tally     recall, real faults found and cost, for each critic and side [--out <file>]

Run them in that order with one --critics throughout. A finished child is skipped, so a rerun resumes; a usage limit
stops the run. Everything a run writes goes to $RECALL_WORK or .claude/tmp/recall/, and critics refuse to start until
its canary.json holds (calibration-critic.js --canary). HEALTH_REPO names the private pages' clone, ~/health-and-fitness
by default.
"""

import argparse
import collections
import io
import json
import math
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
VAULT = ROOT.parents[1]
KIT = VAULT / "kits/planted-faults"
SCRIPTS = VAULT / "plugin/skills/design-round/scripts"
PRIVATE = VAULT / "private/recall"
WORK = pathlib.Path(
    os.environ.get("RECALL_WORK") or VAULT / ".claude/tmp/recall"
).resolve()
os.environ["KIT_WORK"] = str(WORK)
os.environ.setdefault("CRITIC_MODEL", "claude-opus-5-6")
sys.path[:0] = [str(KIT / "tools"), str(SCRIPTS)]
import runner
import siblings

CRITIC_MODEL = runner.MODEL
# another Claude version than the critics', since a judge favours its own output (docs/practice/llm-evaluation.md)
JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "claude-sonnet-5-6")
PLAIN, VAULT_ARM = "plain", "vault"
ARM = {"P": PLAIN, "W": VAULT_ARM, "T": VAULT_ARM, "G": VAULT_ARM}
STORE = {"W": "whole-page", "T": "type"}
WHOLE_FILES = ("house-principles.md", "first-visit-trust.md", "tone.md")
SOURCES = ("luc", "hcb", "plain13")
LEVELS = {"none": 0, "part": 1, "full": 2}
MATCHED = (("full", 2), ("full or part", 1))
VERDICTS = ("fix", "minor", "absent", "unsure")
REAL = VERDICTS[:2]
MATCHERS = (1, 2, 3)
MODES = ("private", "packets", "confirm", "critics", "match", "group", "real", "tally")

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
        for p in load_json(ROOT / "pages.json")["pages"]
        + load_json(PRIVATE / "pages.json", [])
    }


def all_known():
    return load_json(ROOT / "key.json") + load_json(PRIVATE / "key.json", [])


def key():
    """The known faults to score against: a pooled one only where the second reader agrees the page has it."""
    said = confirm_verdicts()
    return [r for r in all_known() if r["source"] != "plain13" or said[r["id"]] in REAL]


def private_half(body):
    blocks = [
        json.loads(b) for b in re.findall(r"```json\n(.*?)\n```", body, re.DOTALL)
    ]
    if len(blocks) != 1 or set(blocks[0]) != {"pages", "key"}:
        raise ValueError("the comment holds no one json block of pages and key")
    return blocks[0]


def fetch_private():
    where = load_json(ROOT / "pages.json")["private"]
    half = {"pages": [], "key": []}
    for comment in where["comments"]:
        body = subprocess.run(
            ["gh", "api", f"repos/{where['repo']}/issues/comments/{comment}"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        got = private_half(json.loads(body)["body"])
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
        tab.wait_for_timeout(2500)
        full = out / "full.png"
        page_shot.save(tab, str(full))
        browser.close()
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(full) as image:
        for n, cut in slices(image.convert("RGB"), height):
            cut.save(out / f"shot-{n:02d}.png")
    full.unlink()


def make_packet(page):
    packet = WORK / "packets" / page["id"]
    if (packet / "parts.txt").exists():
        return
    packet.mkdir(parents=True, exist_ok=True)
    width, height = page["viewport"]
    (packet / "brief.md").write_text(
        f"# The page\n\n{page['brief']}\n\nScreen: {width} × {height} px, the size each shot shows.\n"
    )
    if page.get("sha"):
        html = private_source(page)
        shoot(page, html, packet / "shots")
    else:
        html = ROOT / "hcb" / page["id"] / "page.html"
        shutil.copytree(html.parent / "shots", packet / "shots", dirs_exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "parts-map.py"),
            str(html),
            "--out",
            str(packet / "pm"),
        ],
        check=False,
        capture_output=True,
        cwd=VAULT,
        timeout=runner.RENDER_TIMEOUT,
    )
    subprocess.run(
        [
            sys.executable,
            str(KIT / "tools/parts-txt.py"),
            str(packet / "pm/parts.json"),
            str(packet / "parts.txt"),
        ],
        check=True,
    )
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


def pass_count(whole):
    said = re.search(r"in (\d+) passes of at most", whole)
    if not said and len(runner.QUESTION.findall(whole)) > runner.LOOK_LIMIT:
        raise ValueError(
            f"gate.js printed over {runner.LOOK_LIMIT} questions with no pass count this reads"
        )
    return int(said.group(1)) if said else 1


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
        passes = pass_count(whole)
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
    # vault.affordance is answered against the parts key, part by part, which a one-page shot cannot carry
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
    return head + task + (KIT / "prompts/common-tail.md").read_text()


def critic_folder(run, critic, page, n=None):
    return WORK / f"runs/r{run}/{critic}{n or ''}/{page}"


def fill(folder, page, *files):
    packet = WORK / "packets" / page
    folder.mkdir(parents=True, exist_ok=True)
    for f in ("brief.md", *files):
        shutil.copy(packet / f, folder / f)
    shutil.copytree(packet / "shots", folder / "shots", dirs_exist_ok=True)


def child(folder, prompt, expect, *, model, valid=None):
    runner.MODEL = model
    ok = runner.run_child(folder, prompt, runner.READ_ONLY, expect, valid=valid)
    runner.log("done" if ok else "FAILED", folder.relative_to(WORK))
    return ok


def unanswered(parsed, asked):
    given = parsed.get("answers") if isinstance(parsed.get("answers"), dict) else {}
    return [
        q
        for q in asked
        if not isinstance(given.get(q), dict)
        or str(given[q].get("answer", "")).lower() not in runner.LOOKED
    ]


def critic_jobs(run, critic, page):
    if critic == "G":
        for n, look in enumerate(look_lists(), 1):
            yield run, critic, page, n, look
    else:
        yield run, critic, page, None, None


def run_critic(job):
    run, critic, page, n, look = job
    folder = critic_folder(run, critic, page, n)
    if (folder / "result.json").exists():
        return True
    if critic == "P":
        fill(folder, page)
        prompt = (
            PLAIN_PROMPT.replace("{SHOTS}", SHOTS)
            + (KIT / "prompts/common-tail.md").read_text()
        )
        return child(folder, prompt, "findings", model=CRITIC_MODEL)
    if critic == "G":
        fill(folder, page)
        shutil.copy(look, folder / "look.txt")
        asked = list(questions(look))
        return child(
            folder,
            GATE_PROMPT.replace("{GATE_SHOTS}", GATE_SHOTS),
            "answers",
            model=CRITIC_MODEL,
            valid=lambda parsed: unanswered(parsed, asked),
        )
    fill(folder, page, "parts.txt")
    shutil.copytree(rules_folder(critic), folder / "rules", dirs_exist_ok=True)
    return child(folder, vault_prompt(critic), "findings", model=CRITIC_MODEL)


def plain_words(text):
    """The finding without what names its critic: a rule id, or a rules file."""
    text = re.sub(
        r"\s*[(\[]?`?\bvault\.[\w-]+`?(?:\s*,\s*`?vault\.[\w-]+`?)*[)\]]?",
        "",
        str(text),
    )
    return re.sub(r"\s*\(?`?rules/[\w./#-]+`?\)?", "", text).strip()


def findings(run, critic, page):
    out = []
    for *_, n, look in critic_jobs(run, critic, page):
        got = load_json(critic_folder(run, critic, page, n) / "result.json")
        if got is None:
            raise SystemExit(f"no {critic} r{run} on {page}: run critics first")
        if critic == "G":
            words = questions(look)
            for q, a in got["parsed"]["answers"].items():
                if q in words and str(a.get("answer", "")).lower() == "no":
                    out.append(
                        {
                            "src": f"r{run}:G:{q}",
                            "where": "",
                            "fault": plain_words(a.get("evidence", "")),
                        }
                    )
            continue
        for i, f in enumerate(got["parsed"]["findings"]):
            out.append(
                {
                    "src": f"r{run}:{critic}:{i}",
                    "where": plain_words(f.get("where", "")),
                    "fault": plain_words(f.get("fault", "")),
                }
            )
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


def blind(folder, name, rows, src, seed):
    """Write rows under shuffled ids, and the id map beside the folder, where no scorer can read it."""
    ids = folder.parent / f"{folder.name}.ids.json"
    order = list(rows)
    random.Random(seed).shuffle(order)
    mapping = {f"{name[0]}{i}": r[src] for i, r in enumerate(order, 1)}
    if ids.exists():
        if set(load_json(ids).values()) != set(mapping.values()):
            raise SystemExit(
                f"{folder} scored other {name}: give this test its own RECALL_WORK"
            )
        return load_json(ids)
    folder.mkdir(parents=True, exist_ok=True)
    dump(ids, mapping)
    shown = [
        {"id": f"{name[0]}{i}", **{k: v for k, v in r.items() if k != src}}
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
    known = fault_rows(page, key())
    fids = blind(folder, "findings", pooled(page, runs), "src", f"m{page}{reader}")
    kfolder = folder.parent / f"{folder.name}-known"
    kids = blind(kfolder, "known", known, "src", f"k{page}{reader}")
    shown = load_json(kfolder / "known.json")
    dump(folder / "faults.json", shown)
    return child(
        folder,
        MATCH_PROMPT,
        "matches",
        model=JUDGE_MODEL,
        valid=lambda p: (
            sorted(set(kids) - set(p["matches"]))
            + sorted({f for m in p["matches"].values() for f in m} - set(fids))
        ),
    )


def ungrouped(parsed, ids):
    seen = collections.Counter(
        f for g in parsed["groups"] for f in g.get("findings", [])
    )
    return sorted(set(ids) - set(seen)) + sorted(
        f for f, n in seen.items() if n > 1 or f not in ids
    )


def run_group(job):
    page, runs = job
    folder = score_folder("group", page)
    ids = blind(folder, "findings", pooled(page, runs), "src", f"g{page}")
    return child(
        folder,
        GROUP_PROMPT,
        "groups",
        model=JUDGE_MODEL,
        valid=lambda p: ungrouped(p, ids),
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
    ids = blind(folder, "faults", rows, "src", seed)
    fill(folder, page)
    return child(
        folder,
        REAL_PROMPT,
        "verdicts",
        model=JUDGE_MODEL,
        valid=lambda p: sorted(set(ids) - set(p["verdicts"])),
    )


def group_rows(page, only=None):
    return [
        {"src": g["src"], "fault": g["fault"]}
        for g in groups(page)
        if only is None or g["src"] in only
    ]


def split_of(page):
    """The grouped faults where the first two readers disagree on whether the page has them."""
    a, b = (verdicts(score_folder("real", page, r)) for r in (1, 2))
    return {g for g in a if (a[g] in REAL) != (b.get(g) in REAL)}


def run_real(job):
    page, reader = job
    only = split_of(page) if reader == 3 else None
    return run_reader(
        score_folder("real", page, reader),
        page,
        group_rows(page, only),
        f"r{page}{reader}",
    )


def settled(said):
    """One verdict from two or three readers: fix or absent where two gave it, minor where two found it at all."""
    if said.count("fix") >= 2:
        return "fix"
    if sum(v in REAL for v in said) >= 2:
        return "minor"
    return "absent" if said.count("absent") >= 2 else "unsure"


def real_verdicts(page):
    readers = [verdicts(score_folder("real", page, r)) for r in (1, 2, 3)]
    return {g: settled([r[g] for r in readers if g in r]) for g in readers[0]}


def run_confirm(page):
    return run_reader(
        score_folder("confirm", page),
        page,
        fault_rows(page, all_known()),
        f"c{page}",
    )


def confirm_verdicts():
    out = {}
    for page in {r["page"] for r in all_known()}:
        got = verdicts(score_folder("confirm", page))
        if not got:
            raise SystemExit(f"no second reader on {page}: run confirm first")
        out.update(got)
    return out


def fault_levels(page):
    """{fault id: {finding src: level}}, a level where at least two of the three matchers gave it or a higher one."""
    votes = collections.defaultdict(list)
    for reader in MATCHERS:
        folder = score_folder("match", page, reader)
        fids = load_json(folder.parent / f"{folder.name}.ids.json")
        kids = load_json(folder.parent / f"{folder.name}-known.ids.json")
        got = load_json(folder / "result.json")["parsed"]["matches"]
        for k, found in got.items():
            for f, level in found.items():
                if k in kids and f in fids:
                    votes[kids[k], fids[f]].append(LEVELS.get(level, 0))
    out = {k: {} for k in kids.values()}
    for (fault, src), levels in votes.items():
        level = sorted(levels, reverse=True)[1] if len(levels) > 1 else 0
        if level:
            out[fault][src] = level
    return out


def critic_of(src):
    return src.split(":")[1]


def reach(sources, critic, level=0):
    """The runs of one critic that named the item, from {src: level} or a list of srcs."""
    levels = sources if isinstance(sources, dict) else dict.fromkeys(sources, 0)
    return {
        int(src.split(":")[0][1:])
        for src, n in levels.items()
        if critic_of(src) == critic and n >= level
    }


def rate(side, sources, runs, level=0):
    """How often this side names the item: a critic, the vault's critics together, or the plain critic run k times.

    The plain critic k times is the any-of-k estimate over its n runs, 1 - C(n-c, k)/C(n, k).
    """
    if side == VAULT_ARM:
        critics = [c for c in runs if ARM[c] == VAULT_ARM]
        whole = range(1, min(runs[c] for c in critics) + 1)
        named = set().union(*(reach(sources, c, level) for c in critics))
        return sum(run in named for run in whole) / len(whole)
    critic, _, k = side.partition(" x")
    n, c, k = runs[critic], len(reach(sources, critic, level)), int(k or 1)
    return 1 - math.comb(n - c, k) / math.comb(n, k)


def sides(runs):
    plain = [f"P x{k}" for k in range(2, runs.get("P", 0) + 1)]
    vault = [c for c in runs if ARM[c] == VAULT_ARM]
    return (
        [c for c in runs if c == "P"] + plain + vault + ([VAULT_ARM] if vault else [])
    )


def sign_flip(differences):
    """Exact two-sided sign-flip test over pages, each page one cluster."""
    sums = collections.Counter({0: 1})
    for d in differences:
        flipped = collections.Counter()
        for total, ways in sums.items():
            flipped[round(total + d, 6)] += ways
            flipped[round(total - d, 6)] += ways
        sums = flipped
    seen = abs(sum(differences)) - 1e-5
    return sum(n for total, n in sums.items() if abs(total) >= seen) / sums.total()


def cost_of(run, critic, page):
    tokens = dollars = 0
    for job in critic_jobs(run, critic, page):
        got = load_json(critic_folder(run, critic, page, job[3]) / "result.json")
        u = got["usage"]
        tokens += sum(
            u.get(k) or 0
            for k in (
                "input_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
                "output_tokens",
            )
        )
        dollars += got["cost"] or 0
    return tokens, dollars


def judge_agreement(rows, levels, runs):
    """HCB only: how often a side names what one judge named, beside how often one other judge of that page did."""
    panel = load_json(ROOT / "pages.json")["judges"]
    pairs = [r for r in rows for _ in r["judges"]]
    other = [(len(r["judges"]) - 1) / (panel[r["page"]] - 1) for r in pairs]
    return {
        "judge faults": len(pairs),
        "one other judge": mean(other),
        **{side: both_levels(pairs, levels, side, runs) for side in sides(runs)},
    }


def mean(values):
    values = list(values)
    return round(sum(values) / len(values), 3) if values else None


def both_levels(rows, levels, side, runs):
    return {
        name: mean(rate(side, levels[r["id"]], runs, n) for r in rows)
        for name, n in MATCHED
    }


def versus(items, plain, runs, level=0):
    """The vault's critics once against the plain critic, item by item, as expected counts."""
    out = collections.Counter()
    for _, sources in items:
        v = rate(VAULT_ARM, sources, runs, level)
        p = rate(plain, sources, runs, level)
        out["both"] += v * p
        out["vault only"] += v * (1 - p)
        out["plain only"] += p * (1 - v)
        out["neither"] += (1 - v) * (1 - p)
    return {k: round(n, 1) for k, n in out.items()} | {
        "sign-flip p over pages": page_test(items, plain, runs, level)
    }


def page_test(items, plain, runs, level=0):
    """The sign-flip p of the vault's lead over the plain critic, from (page, sources) items."""
    by_page = collections.defaultdict(float)
    for page, sources in items:
        by_page[page] += rate(VAULT_ARM, sources, runs, level) - rate(
            plain, sources, runs, level
        )
    return round(sign_flip(list(by_page.values())), 3)


def tally(chosen, runs):
    known = [r for r in key() if r["page"] in chosen]
    levels = {
        f: v for p in {r["page"] for r in known} for f, v in fault_levels(p).items()
    }
    said = confirm_verdicts()
    out = {
        "runs": runs,
        "pages": len(chosen),
        "second reader on the known faults": {
            source: dict(
                collections.Counter(
                    said[r["id"]] for r in all_known() if r["source"] == source
                )
            )
            for source in SOURCES
        },
        "recall": {},
    }
    plains = [s for s in sides(runs) if s in ("P", f"P x{runs.get('P')}")]
    paired = plains if VAULT_ARM in sides(runs) else []
    for source in SOURCES:
        rows = [r for r in known if r["source"] == source]
        if not rows:
            continue
        table = {"faults": len(rows), "pages": len({r["page"] for r in rows})}
        table |= {side: both_levels(rows, levels, side, runs) for side in sides(runs)}
        for plain in paired:
            table[f"vault against {plain}"] = {
                name: versus(
                    [(r["page"], levels[r["id"]]) for r in rows], plain, runs, n
                )
                for name, n in MATCHED
            }
        table["full match by no critic"] = sorted(
            r["id"]
            for r in rows
            if not any(rate(s, levels[r["id"]], runs, 2) for s in sides(runs))
        )
        out["recall"][source] = table
    hcb = [r for r in known if r["source"] == "hcb"]
    if hcb:
        out["agreement with one HCB judge"] = judge_agreement(hcb, levels, runs)
    judged = [
        (p, g["found_by"], real_verdicts(p)[g["src"]])
        for p in chosen
        for g in groups(p)
    ]
    out["found"] = {}
    for side in sides(runs):
        count = collections.Counter()
        for _, by, verdict in judged:
            count[verdict] += rate(side, by, runs) / len(chosen)
        tokens, dollars = side_cost(side, chosen, runs)
        real = count["fix"] + count["minor"]
        out["found"][side] = {
            **{f"{v} a page": round(count[v], 2) for v in VERDICTS},
            "tokens a page": round(tokens),
            "list price a page, USD": round(dollars, 3),
            "fix or minor per 100k tokens": round(real / tokens * 1e5, 2),
            "fix per 100k tokens": round(count["fix"] / tokens * 1e5, 2),
            "fix or minor per USD": round(real / dollars, 2),
        }
    for plain in paired:
        for name, kept in (("fix or minor", REAL), ("fix", ("fix",))):
            rows = [(p, by) for p, by, verdict in judged if verdict in kept]
            out["found"][f"vault against {plain}, {name}"] = versus(rows, plain, runs)
    return out


def side_cost(side, chosen, runs):
    """Tokens and list price a page for one pass of this side."""
    critic, _, k = side.partition(" x")
    critics = (
        [c for c in runs if ARM[c] == VAULT_ARM] if side == VAULT_ARM else [critic]
    )
    tokens = dollars = 0
    for run, c in asked_runs(runs, critics):
        for page in chosen:
            t, d = cost_of(run, c, page)
            tokens += t / runs[c] / len(chosen)
            dollars += d / runs[c] / len(chosen)
    return tokens * int(k or 1), dollars * int(k or 1)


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
        if critic not in ARM or not (n or "1").isdigit() or int(n or 1) < 1:
            raise argparse.ArgumentTypeError(
                f"{part}: a critic of {', '.join(ARM)}, then =<runs>"
            )
        counts[critic] = int(n or 1)
    return counts


def options(argv):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("mode", choices=list(MODES))
    ap.add_argument("--pages", type=lambda s: s.split(","))
    ap.add_argument("--critics", type=run_counts, default="P=4,W,T,G")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--out")
    return ap.parse_args(argv)


def main(argv):
    args = options(argv)
    if args.mode == "private":
        return fetch_private()
    known = pages()
    chosen = pick(args.pages, known)
    runs = args.critics
    if args.mode == "packets":
        for p in chosen:
            make_packet(known[p])
    elif args.mode == "critics":
        runner.require_canary()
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
        with_faults = [p for p in chosen if fault_rows(p, key())]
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
