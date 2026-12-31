#!/usr/bin/env python3
"""Usage: python3 kits/planted-faults/tools/runner.py <mode> …

  runner.py packets                                           render each candidate's packet into the work folder
  runner.py critics --runs 1,2,3 --critics W,W2,... [--cands c05,...] [--jobs 3]
  runner.py chain   --runs 1,2,3 [--cands ...] [--jobs 3]     shape 4: C1, fix, render, C2, fix, render, C3
  runner.py gate-lists --loads M-old,M-new                    freeze those loads' look lists, cut from the rule store
  runner.py gate    --runs 1,2,3 --loads M-old,M-new [--passes M-new:3,...] [--cands ...] [--jobs 3]
  runner.py scripts --runs 1,2,3 [--cands ...] [--jobs 3]     check-flow.py --records on the script plants' pages, tallied
  runner.py usage                                             token totals of every finished child

Inputs come from the kit (fixtures/, prompts/, packets/); everything a run writes goes to the work folder, $KIT_WORK
or .claude/tmp/planted-faults/. Each critic runs in its own folder, runs/r<k>/<critic>/<cid>/; a gate critic answers
for up to 6 candidates at once, in runs/r<k>/<load>/p<pass>-<a|b|c>/g-<ids>/. Finished children are skipped, so a
rerun resumes. A usage-limit reply stops the run. --jobs counts dispatches for gate, each of three repeats at once.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import pathlib
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
VAULT = ROOT.parents[1]
sys.path += [
    str(VAULT / "plugin/skills/design-round/scripts"),
    str(ROOT / "tools"),
    str(VAULT),
]
from fail_open import expected, fail_open  # noqa: E402
import look_first  # noqa: E402
import siblings  # noqa: E402
import gate_needs  # noqa: E402

WORK = pathlib.Path(
    os.environ.get("KIT_WORK") or VAULT / ".claude/tmp/planted-faults"
).resolve()
MODEL = os.environ.get("CRITIC_MODEL", "claude-opus-5-6")
CONFINED = json.loads((VAULT / "confined-child.json").read_text())
EFFORT = CONFINED[CONFINED.index("--effort") + 1]
# #1024: 1,345 stored results, the longest run 104 s, the 95th percentile near 60 s
TIMEOUT = 10 * 60
# #238
FIXROOT = WORK / "chain-work"
META = json.load(open(ROOT / "packets/meta.json"))
CID = META["ids"]
NAME = {v: k for k, v in CID.items()}
RULES = {
    "W": None,
    "W2": None,
    "W3": None,
    "T-function": ["house-principles.md"],
    "T-type": ["text-presentation.md"],
    "T-colour": ["brand-palette.md", "surface-styling.md"],
    "T-layout": ["lenses.md"],
    "T-trust": ["first-visit-trust.md", "lenses.md"],
    "C1": ["house-principles.md"],
    "C2": ["house-principles.md", "lenses.md", "first-visit-trust.md"],
    "C3": ["brand-palette.md", "surface-styling.md", "text-presentation.md"],
    "W0": None,
    "W1": None,
    "TT1": None,
    "WL": None,
    "WS": None,
    "TS": None,
    "WT": None,
    "WN": None,
    "TN": None,
    "WO": None,
    "WB": None,
    "WM": [
        "records.md",
        "house-principles.md",
        "first-visit-trust.md",
        "tone.md",
        "lenses.md",
    ],
    "WV0": None,
    "WV1": None,
    "WQ0": None,
    "WQ1": None,
    "WP0": None,
    "WP1": None,
    "WE0": None,
    "WE1": None,
}
REFS = {
    "W0": "refs-268/old",
    "W1": "refs-268/new-w",
    "TT1": "refs-268/new-t",
    "WL": "refs-292/old-w",
    "WS": "refs-292/new-w",
    "TS": "refs-292/new-t",
    "WT": "refs-293/new-w",
    "WN": "refs-294/new-w",
    "TN": "refs-292/new-t",
    "WO": "refs-294/new-w",
    "WB": "refs-941/w",
    "WM": "refs-941/w",
    "WV0": "refs-502/old-w",
    "WV1": "refs-502/new-w",
    "WQ0": "refs-972/old",
    "WQ1": "refs-972/new-w",
    "WP0": "refs-1010/old",
    "WP1": "refs-1010/new-w",
    "WE0": "refs-1014/today",
    "WE1": "refs-1014/with-gate",
}
PROMPT = {
    "WL": "W1",
    "WS": "W1",
    "TS": "TT1",
    "WT": "W1",
    "TN": "TT1",
    "WB": "WO",
    "WV0": "WO",
    "WV1": "WO",
    "WQ0": "WM",
    "WQ1": "WM",
    "WP0": "WM",
    "WP1": "WM",
    "WE0": "WM",
    "WE1": "WG",
}
WHOLE_PROMPTS = ("WM", "WO", "WG")
LOOK_FIRST = ("WM", "WG")
GATE_PLANT_CRITICS = ("WE0", "WE1")
BRIEF = {
    c: "brief-tone.md"
    for c in (
        "WN",
        "TN",
        "WO",
        "WB",
        "WM",
        "WV0",
        "WV1",
        "WQ0",
        "WQ1",
        "WP0",
        "WP1",
        *GATE_PLANT_CRITICS,
    )
}
GATE = {
    "G-old": {"lists": "gate-415", "role": "old", "flags": [], "facts": ["has-cta"]},
    "G-new": {
        "lists": "gate-415",
        "role": "new",
        "flags": ["--staged"],
        "facts": ["has-cta"],
    },
    "M-old": {
        "lists": "gate-711",
        "role": "old",
        "flags": [],
        "facts": ["has-cta", "has-motion"],
    },
    "M-new": {
        "lists": "gate-711",
        "role": "new",
        "flags": ["--staged"],
        "facts": ["has-cta", "has-motion"],
    },
    "G-710": {"lists": "gate-710", "flags": ["--staged"], "facts": ["has-cta"]},
    "G-712": {"lists": "gate-712", "flags": ["--staged"], "facts": ["has-cta"]},
    "F-old": {
        "lists": "gate-720",
        "role": "old",
        "flags": [],
        "facts": ["has-cta", "has-motion"],
    },
    "F-new": {
        "lists": "gate-720",
        "role": "new",
        "flags": ["--staged"],
        "facts": ["has-cta", "has-motion"],
    },
    "B1-old": {
        "lists": "gate-793",
        "role": "old",
        "flags": [],
        "facts": ["has-cta", "has-motion"],
        "every_page": True,  # ruling:R793-3
    },
    "B1-new": {
        "lists": "gate-793",
        "role": "new",
        "flags": ["--staged"],
        "facts": ["has-cta", "has-motion"],
        "every_page": True,  # ruling:R793-3
        "staged_only": True,
    },
    "B-971": {
        "lists": "gate-971",
        "role": "new",
        "flags": ["--staged"],
        "facts": ["has-cta", "has-motion"],
        "every_page": True,  # ruling:R793-3
        "staged_only": True,
    },
    "D-old": {
        "lists": "gate-884",
        "role": "old",
        "flags": [],
        "facts": ["has-cta", "has-motion"],
        "every_page": True,  # ruling:R793-3
    },
    "D-new": {
        "lists": "gate-884",
        "role": "new",
        "flags": ["--staged"],
        "facts": ["has-cta", "has-motion"],
        "every_page": True,  # ruling:R793-3
        "staged_only": True,
    },
}
# #778
DEVICES = ("1920x945", "390x664")
SHOTS = (
    "the page after its scripts ran, as a visitor sees it at two windows, "
    + " and ".join(DEVICES)
    + " px, one window at a time from the top down. `slice-<window>-NN-…png` is one window, `01` the first screen;"
    " `sheet-<window>-NN-…png` sets several side by side at full size, each labelled. Slices can overlap where a fixed"
    " part hides the page."
)
MOTION_SHOTS = (
    " `sheet-desktop.png` and `sheet-phone.png` tile the page's motion from load, a frame every 0.25 s, each labelled"
    " with its time."
)
SHEET_FILES = ("sheet-desktop.png", "sheet-phone.png", "sheet.json")
GATE_CRITICS = ("a", "b", "c")
LOOK_LIMIT = 20
# guess, #415
RENDER_TIMEOUT = 300
# guess, #720: one check-flow.py --records run of the plants' checks
SCRIPT_TIMEOUT = 300
GATE_GROUP = 6
# guess, #228
SHEETS_PER_DISPATCH = 30
GATE_SCRIPTS = VAULT / "plugin/skills/design-round/scripts"
FLOW_TABLE = GATE_SCRIPTS / "check-flow.table"
MOTION_RECORDS = siblings.load(str(GATE_SCRIPTS), "motion-records.py")
STORE = VAULT / "plugin/skills/design-critique/rules"
PARTS_QUESTION = "vault.affordance"
USAGE_LIMIT = "USAGE LIMIT:"
LOOKED = ("yes", "no", "unsure")
QUESTION = re.compile(r"^\d+\. (vault\.[\w-]+)(?: \(script owed\))?: (.+)$", re.M)
EXTRA = {
    "W3": "- `overview.png`: the whole desktop page at once, scaled down.\n",
    "C2": "- `settled.md`: the earlier passes' findings, fixed and settled.\n",
    "C3": "- `settled.md`: the earlier passes' findings, fixed and settled.\n",
}
STOP = threading.Event()
LOG = threading.Lock()


def claude_bin():
    return os.environ.get("WFC_CLAUDE_BIN") or "claude"


def log(*a):
    with LOG:
        print(time.strftime("%H:%M:%S"), *a, flush=True)


def prompt_for(critic, cand):
    name = PROMPT.get(critic, critic)
    tail = (ROOT / "prompts/common-tail.md").read_text()
    if name in WHOLE_PROMPTS:
        whole = (ROOT / f"prompts/{name}.md").read_text()
        shots = SHOTS
        if shown_motion(critic, cand):
            shots += MOTION_SHOTS
        return whole.replace("{SHOTS}", shots) + tail
    head = (
        (ROOT / "prompts/common-head.md")
        .read_text()
        .replace("{EXTRA_FILES}\n", EXTRA.get(critic, ""))
        .replace("{SHOTS}", SHOTS)
    )
    task = (
        (ROOT / f"prompts/{name}.md")
        .read_text()
        .replace("{PERSONA}", META["persona"][META["project"][cand]])
    )
    return head + task + tail


def fill(folder, critic, packet):
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(packet / BRIEF.get(critic, "brief.md"), folder / "brief.md")
    shutil.copy(packet / "parts.txt", folder / "parts.txt")
    shutil.copytree(packet / "shots", folder / "shots", dirs_exist_ok=True)
    if critic == "W3":
        shutil.copy(packet / "overview.png", folder / "overview.png")
    rules = folder / "rules"
    rules.mkdir(exist_ok=True)
    refs = ROOT / "prompts" / REFS.get(critic, "refs")
    for f in RULES[critic] or sorted(os.listdir(refs)):
        shutil.copy(refs / f, rules / f)


def fence(text):
    m = re.findall(r"```json\s*(\{.*?\})\s*```", text or "", re.S)
    if not m:
        m = re.findall(r"(\{.*\})", text or "", re.S)
    for cand in reversed(m):
        try:
            return json.loads(cand)
        except json.JSONDecodeError as e:
            expected(e, "the next candidate is read")
            continue
    return None


def transcript_events(text):
    for line in text.splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError as e:
            expected(e, "the line is skipped")


def is_stored(folder, model):
    done = folder / "result.json"
    if not done.exists():
        return False
    stored = json.loads(done.read_text())
    return stored.get("parsed") is not None and stored.get("model") == model


def child_env():
    # CLAUDE_CODE_EFFORT_LEVEL outranks --effort (#1024)
    return {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_EFFORT_LEVEL"}


def run_child(
    folder, prompt, expect, *, valid=None, model=None, look_first_check=False
):
    model = model or MODEL
    done = folder / "result.json"
    if is_stored(folder, model):
        return True
    done.unlink(missing_ok=True)
    for attempt in (1, 2):
        if STOP.is_set():
            return False
        t0 = time.time()
        try:
            p = subprocess.run(
                [claude_bin(), *CONFINED, "--model", model],
                cwd=folder,
                env=child_env(),
                input=prompt,
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
            )
            out = p.stdout
        except subprocess.TimeoutExpired as e:
            fail_open(e, f"{folder.relative_to(WORK)}'s partial transcript is read")
            out = (
                (e.stdout or b"").decode()
                if isinstance(e.stdout, bytes)
                else (e.stdout or "")
            )
        (folder / "transcript.jsonl").write_text(out)
        events = list(transcript_events(out))
        final = next((e for e in reversed(events) if e.get("type") == "result"), None)
        if final and final.get("api_error") == "usage_limit_reached":
            log(USAGE_LIMIT, final.get("result"))
            STOP.set()
            return False
        parsed = fence(final.get("result")) if final else None
        answered = parsed is not None and expect in parsed
        missing = valid(parsed) if valid and answered else []
        if look_first_check and answered:
            missing = missing + look_first.order_breaches(events, folder)
        if missing:
            (folder / "transcript.jsonl").rename(folder / f"transcript-{attempt}.jsonl")
            log(
                "refused reply",
                folder.relative_to(WORK),
                "attempt",
                attempt,
                missing[:5],
            )
            continue
        if answered:
            json.dump(
                {
                    "parsed": parsed,
                    "usage": final.get("usage"),
                    "cost": final.get("total_cost_usd"),
                    "turns": final.get("num_turns"),
                    "secs": round(time.time() - t0),
                    "model": model,
                    "effort": EFFORT,
                    "attempt": attempt,
                },
                open(done, "w"),
                indent=1,
            )
            return True
        log(
            "unparsed reply",
            folder.relative_to(WORK),
            "attempt",
            attempt,
            (final or {}).get("result", "")[:200] if final else "no result event",
        )
    return False


def critic_job(run, critic, cid, *, packet=None, settled=None):
    folder = WORK / f"runs/r{run}/{critic}/{cid}"
    if not is_stored(folder, MODEL):
        fill(folder, critic, packet or WORK / "packets" / NAME[cid])
        if settled is not None:
            (folder / "settled.md").write_text(settled)
        if shown_motion(critic, NAME[cid]):
            for f in SHEET_FILES:
                if f.endswith(".png"):
                    shutil.copy(motion_sheet(NAME[cid]) / f, folder / "shots" / f)
    ok = run_child(
        folder,
        prompt_for(critic, NAME[cid]),
        "findings",
        look_first_check=PROMPT.get(critic, critic) in LOOK_FIRST,
    )
    log("done" if ok else "FAILED", f"r{run} {critic} {cid}")
    return ok


def findings_of(run, critic, cid):
    return json.load(open(WORK / f"runs/r{run}/{critic}/{cid}/result.json"))["parsed"][
        "findings"
    ]


def parts_of(html, packet):
    mapped = subprocess.run(
        [
            sys.executable,
            str(VAULT / "plugin/skills/design-round/scripts/parts-map.py"),
            str(html),
            "--out",
            str(packet / "pm"),
        ],
        capture_output=True,
        text=True,
        cwd=VAULT,
        timeout=RENDER_TIMEOUT,
    )
    if mapped.returncode > 1 or not (packet / "pm/parts.json").exists():
        raise RuntimeError(
            f"parts-map.py exit {mapped.returncode} on {html}: {(mapped.stderr or mapped.stdout).strip()}"
        )
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools/parts-txt.py"),
            str(packet / "pm/parts.json"),
            str(packet / "parts.txt"),
        ],
        check=True,
        cwd=ROOT,
    )


def run_script(script, *args):
    p = subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        capture_output=True,
        text=True,
        cwd=VAULT,
        timeout=RENDER_TIMEOUT,
    )
    if p.returncode:
        said = (p.stderr or p.stdout).strip()
        raise RuntimeError(f"{pathlib.Path(script).name} exited {p.returncode}: {said}")


def render(page_dir, packet, parts=True):
    packet.mkdir(parents=True, exist_ok=True)
    if (packet / "overview.png").exists() and windows_of(packet) == list(DEVICES):
        return
    idx = page_dir / "index.html"
    slices, shots = packet / "slices", packet / "shots"
    for old in (slices, shots):
        if old.exists():
            shutil.rmtree(old)
    devices = [x for d in DEVICES for x in ("--device", d)]
    run_script(GATE_SCRIPTS / "page-slices.py", idx, *devices, "--out", slices)
    shots.mkdir()
    for device in sliced(packet):
        for f in device["show"]:
            shutil.copy(slices / f, shots / f)
    if parts:
        parts_of(idx, packet)
    run_script(
        ROOT / "tools/snap.py", "overview", idx, packet / "overview.png", DEVICES[0]
    )


def windows_of(packet):
    if not (packet / "slices/slices.json").exists():
        return []
    return [d["device"] for d in sliced(packet)]


def sliced(packet):
    return json.load(open(packet / "slices/slices.json"))["devices"]


def canary_gap():
    f = WORK / "canary.json"
    installed = subprocess.run(
        [claude_bin(), "--version"], capture_output=True, text=True
    ).stdout.split()[:1]
    held = json.load(open(f)) if f.exists() else {}
    if held.get("held") and [held.get("claude_code")] == installed:
        return None
    return f"no canary held on Claude Code {' '.join(installed) or '?'} in {f}"


def require_canary(*, model=None):
    gap = canary_gap()
    if gap:
        out = WORK / "canary.json"
        sys.exit(
            f"{gap}: run node calibration-critic.js --canary --model {model or MODEL} --out {out} first"
        )


def tone_brief(name):
    tone = json.load(open(ROOT / "packets/tone-294.json"))
    brief = (ROOT / "packets" / name / "brief.md").read_text()
    project = tone[META["project"][name]]
    if "cards" not in project:
        line = "(the project's, from its rules file) " + project["line"]
    else:
        card = tone["candidates"][name]
        line = f"(direction card {card}'s Tone) " + project["cards"][card]
        if "\n**Reference** —" not in brief:
            raise ValueError(f"{name}: brief.md has no Reference field")
        brief = brief.replace(
            "\n**Reference** —",
            f"\n**Tone** — {project['brief']}\n\n**Reference** —",
            1,
        )
        for title, tl in project["cards"].items():
            head = f"### {title}\n"
            at = brief.index(head) + len(head)
            evidence = brief.index("\n", brief.index("- **Evidence** —", at)) + 1
            brief = brief[:evidence] + f"- **Tone** — {tl}\n" + brief[evidence:]
    first = brief.index("\n\nStand-ins:")
    return brief[:first] + f"\n\nTone line: {line}" + brief[first:]


def render_packets():
    for name in sorted(CID):
        packet = WORK / "packets" / name
        packet.mkdir(parents=True, exist_ok=True)
        for f in ("brief.md", "parts.txt"):
            shutil.copy(ROOT / "packets" / name / f, packet / f)
        (packet / "brief-tone.md").write_text(tone_brief(name))
        render(ROOT / "fixtures" / name, packet, parts=False)
        log("packet", name)


def settled_text(passes):
    out = ["# Settled by the earlier passes\n"]
    for name, findings, fixes in passes:
        out.append(f"\n## {name}\n")
        by = {f.get("finding"): f for f in fixes}
        if not findings:
            out.append("\nNo faults found.\n")
        for i, f in enumerate(findings):
            fx = by.get(i, {})
            state = "fixed" if fx.get("fixed") else "left as it is"
            out.append(
                f"\n{i + 1}. {f.get('where')}: {f.get('fault')} ({f.get('severity')}). "
                f"Settled, {state}: {fx.get('change', 'no change recorded')}\n"
            )
    return "".join(out)


def fix_job(chain, step, findings):
    folder = chain / f"fix{step}"
    page = folder / "page"
    if not is_stored(folder, MODEL):
        page.mkdir(parents=True, exist_ok=True)
        src = chain / (f"fix{step - 1}/page/index.html" if step > 1 else "start.html")
        shutil.copy(src, page / "index.html")
        for d in ("shared", "assets", "manta-assets"):
            if not (folder / d).exists():
                os.symlink(ROOT / "fixtures" / d, folder / d)
        json.dump(findings, open(folder / "findings.json", "w"), indent=1)
    if not findings:
        json.dump(
            {
                "parsed": {"fixes": []},
                "usage": None,
                "model": MODEL,
                "note": "no findings, nothing to fix",
            },
            open(folder / "result.json", "w"),
        )
        return True, []
    ok = run_child(folder, (ROOT / "prompts/fixer.md").read_text(), "fixes")
    if ok:
        res = json.load(open(folder / "result.json"))
        if "applied" not in res:
            html = (page / "index.html").read_text()
            applied = []
            for e in res["parsed"].get("edits") or []:
                old, new = e.get("old", ""), e.get("new", "")
                n = html.count(old) if old else 0
                if n == 1:
                    html = html.replace(old, new, 1)
                applied.append(n == 1)
            (page / "index.html").write_text(html)
            res["applied"] = applied
            json.dump(res, open(folder / "result.json", "w"), indent=1)
    return ok, (
        json.load(open(folder / "result.json"))["parsed"]["fixes"] if ok else None
    )


def chain_job(run, cid):
    name = NAME[cid]
    chain = FIXROOT / f"r{run}/{cid}"
    keep = WORK / f"runs/r{run}/chain/{cid}"
    chain.mkdir(parents=True, exist_ok=True)
    start = chain / "start.html"
    if not start.exists():
        html = (ROOT / "fixtures" / name / "index.html").read_text()
        start.write_text(
            re.sub(r"/\*\s*(?:v1p|v3p|v5p|v7p|mhp|mcp)-[FGTCR]\s*\*/\s*", "", html)
        )
    passes = []
    packet = WORK / "packets" / name
    for step, critic in enumerate(("C1", "C2", "C3"), 1):
        if not critic_job(
            run,
            critic,
            cid,
            packet=packet,
            settled=settled_text(passes) if passes else None,
        ):
            return False
        found = findings_of(run, critic, cid)
        if step == 3:
            break
        ok, fixes = fix_job(chain, step, found)
        if not ok:
            log("FAILED fix", f"r{run} {cid} step {step}")
            return False
        passes.append(
            (
                f"Pass {step}: {'function' if step == 1 else 'what stands out'}",
                found,
                fixes,
            )
        )
        packet = keep / f"packet{step}"
        render(chain / f"fix{step}/page", packet)
        shutil.copy(WORK / "packets" / name / "brief.md", packet / "brief.md")
        log("rendered", f"r{run} {cid} after fix {step}")
    shutil.copytree(chain, keep, symlinks=True, dirs_exist_ok=True)
    log("chain done", f"r{run} {cid}")
    return True


def lists_dir(load):
    return ROOT / "prompts" / GATE[load]["lists"] / load


def page_facts(name):
    return META["facts"][name]


def suits(load, name):
    return GATE[load].get("every_page", False) or set(GATE[load]["facts"]) <= set(
        page_facts(name)
    )


def has_motion(load):
    return "has-motion" in GATE[load]["facts"]


def moves(load, cid):
    return has_motion(load) and "has-motion" in page_facts(NAME[cid])


def shown_motion(critic, name):
    return critic in GATE_PLANT_CRITICS and "has-motion" in page_facts(name)


def without_live_checks(record):
    ready = "- status: staged" in record and "- script: owed" not in record
    if ready or not re.search(r"^- answered-by: (look|script|code)\b", record, re.M):
        return record
    drop = "script|target" if "- stage: value" in record else "script"
    record = re.sub(rf"^- ({drop}): .*\n", "", record, flags=re.M)
    return re.sub(
        r"^- answered-by: .*$", "- answered-by: whole-page", record, flags=re.M
    )


def staged_store(out):
    for f in STORE.glob("*.md"):
        records = re.split(r"^(?=### )", f.read_text(), flags=re.M)
        (out / f.name).write_text("".join(map(without_live_checks, records)))
    return out


def gate_lists(loads):
    for load in loads:
        with tempfile.TemporaryDirectory() as tmp:
            staged_only = GATE[load].get("staged_only")
            cut_lists(load, staged_store(pathlib.Path(tmp)) if staged_only else STORE)


def cut_lists(load, store):
    out = lists_dir(load)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("look-*.txt"):
        f.unlink()
    cmd = ["node", str(GATE_SCRIPTS / "gate.js"), "list", "--asset", "web-surface"]
    cmd += [x for fact in GATE[load]["facts"] for x in ("--fact", fact)]
    cmd += GATE[load]["flags"] + ["--look"]
    whole = subprocess.run(
        [*cmd, str(store)], capture_output=True, text=True, check=True
    ).stdout
    m = re.search(r"in (\d+) passes of at most", whole)
    if not m and len(QUESTION.findall(whole)) > LOOK_LIMIT:
        sys.exit(
            f"gate.js printed {load}'s list of over {LOOK_LIMIT} questions with no pass count this reads"
        )
    passes = int(m.group(1)) if m else 1
    for n in range(1, passes + 1):
        text = whole
        if passes > 1:
            text = subprocess.run(
                [*cmd, "--pass", str(n), str(store)],
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        (out / f"look-{n}.txt").write_text(text)
    log(load, passes, "pass(es),", len(QUESTION.findall(whole)), "questions")


def gate_passes(load):
    if not lists_dir(load).is_dir():
        raise ValueError(f"no frozen lists for {load} in {lists_dir(load)}")
    return sorted(int(f.stem.split("-")[1]) for f in lists_dir(load).glob("look-*.txt"))


def pass_plan(loads, spec):
    for load in loads:
        if load not in GATE:
            raise ValueError(f"no gate load {load}: one of {', '.join(GATE)}")
    plan = {load: gate_passes(load) for load in loads}
    named = {}
    for item in (spec or "").split(",") if spec else []:
        load, _, n = item.partition(":")
        if load not in plan or not n.isdigit() or int(n) not in plan[load]:
            have = "; ".join(f"{k}:1 to {k}:{len(v)}" for k, v in plan.items())
            raise ValueError(f"--passes {item}: not a pass of the loads run ({have})")
        named.setdefault(load, []).append(int(n))
    return {load: sorted(named.get(load, plan[load])) for load in loads}


def gate_questions(look):
    return dict(QUESTION.findall(look.read_text()))


def source(name):
    return META.get("sources", {}).get(name) or re.sub(r"-?p$", "", name)


def sheets_of(cid, motion=False):
    name = NAME[cid]
    n = sum(d["sheets"] for d in sliced(WORK / "packets" / name))
    if motion and "has-motion" in page_facts(name):
        n += sum(f.endswith(".png") for f in SHEET_FILES)
    return n


def gate_groups(cids, sheets):
    by = {}
    for cid in cids:
        by.setdefault(META["project"][NAME[cid]], []).append(cid)
    groups = []
    for _, mine in sorted(by.items()):
        open_groups = []
        for cid in sorted(mine, key=lambda c: (-sheets[c], c)):
            for g in open_groups:
                if (
                    len(g) < GATE_GROUP
                    and sum(sheets[c] for c in g) + sheets[cid] <= SHEETS_PER_DISPATCH
                    and source(NAME[cid]) not in {source(NAME[c]) for c in g}
                ):
                    g.append(cid)
                    break
            else:
                open_groups.append([cid])
        groups += [sorted(g) for g in open_groups]
    return groups


def parts_key(name):
    pm = WORK / "packets" / name / "pm"
    if not (pm / "key.txt").exists():
        subprocess.run(
            [
                sys.executable,
                str(GATE_SCRIPTS / "parts-map.py"),
                str(ROOT / "fixtures" / name / "index.html"),
                "--out",
                str(pm),
            ],
            check=True,
            capture_output=True,
            cwd=VAULT,
        )
    return pm


def motion_sheet(name):
    sheet = WORK / "packets" / name / "sheet"
    if not (sheet / "sheet.json").exists():
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(ROOT / "fixtures/shared", pathlib.Path(tmp) / "shared")
            page = pathlib.Path(tmp) / "page"
            shutil.copytree(ROOT / "fixtures" / name, page)
            run_script(
                GATE_SCRIPTS / "contact-sheet.py", page / "index.html", "--out", sheet
            )
    return sheet


def gate_folder(run, load, n, *, critic, group):
    return WORK / f"runs/r{run}/{load}/p{n}-{critic}/g-{'-'.join(group)}"


def brief_parts(name):
    text = (ROOT / "packets" / name / "brief.md").read_text()
    dispatch, brief, rules = re.split(
        r"^# The (?:round's brief|project: .*)\n|^# The project's rules file: .*\n",
        text,
        flags=re.M,
    )
    which = re.search(r"^This candidate: (.*)$", dispatch, re.M).group(1)
    line = re.search(r"^Stand-ins: (.*)$", dispatch, re.M).group(1)
    stand_ins = [] if line == "none." else [line]
    return which, brief.strip(), rules.strip(), stand_ins


def not_made(load, cid, questions):
    lacks = {
        "look/": "no contact or curve sheet was made",
        "parts-declared.json": "its builder declared no parts",
        "exempt.txt": "no contrast check was run",
        "hidden-text.txt": "no text spacing check was run",
    }
    return {
        q: why
        for q in questions
        for start, why in lacks.items()
        if any(need.startswith(start) for need in gate_needs.needs_of(q) or ())
    }


def round_folder(run, load, n, group, *, critic):
    folder = WORK / f"rounds/r{run}/{load}/p{n}/{'-'.join(group)}/{critic}"
    gate = folder / "gate"
    last = gate / "plain-round.json"
    # gate-critics.py reuses the answer files it finds, whatever model wrote them
    if last.exists() and json.loads(last.read_text())["model"] != MODEL:
        shutil.rmtree(folder)
    gate.mkdir(parents=True, exist_ok=True)
    look = gate / f"look-{n}.txt"
    shutil.copy(lists_dir(load) / f"look-{n}.txt", look)
    called = {cid: f"v{i}-{cid}" for i, cid in enumerate(group, 1)}
    for cid, name in called.items():
        packet, out = WORK / "packets" / NAME[cid], folder / name
        shutil.copytree(packet / "slices", out / "slices", dirs_exist_ok=True)
        shutil.copytree(packet / "pm", out / "parts", dirs_exist_ok=True)
        if moves(load, cid):
            shutil.copytree(packet / "sheet", out / "sheet", dirs_exist_ok=True)
    _, brief, rules, stand_ins = brief_parts(NAME[group[0]])
    which = "".join(f"- `{v}`: {brief_parts(NAME[c])[0]}\n" for c, v in called.items())
    (gate / "brief.md").write_text(f"# The candidates\n\n{which}\n{brief}\n")
    (gate / "rules.md").write_text(rules + "\n")
    questions = gate_questions(look)
    plain = {
        "project": META["project"][NAME[group[0]]],
        "ticket": f"{load} {'-'.join(group)} {critic}",
        "round": run,
        "asset": "web-surface",
        "model": MODEL,
        "brief": "gate/brief.md",
        "stand_ins": stand_ins,
        "report": None,
        "candidates": {v: [f"{v}/slices/slices.json"] for v in called.values()},
    }
    given = {
        "brief": "gate/brief.md",
        "brief_delta": None,
        "motion_kinds": None,
        "copy_bans": None,
        "project_rules": ["gate/rules.md"],
        "examples": None,
        "pages": {
            v: str(ROOT / "fixtures" / NAME[c] / "index.html")
            for c, v in called.items()
        },
        "not_made": {v: not_made(load, c, questions) for c, v in called.items()},
        "by_hand": [],
        "date": None,
    }
    (gate / "plain-round.json").write_text(json.dumps(plain, indent=1))
    (gate / "gate-round.json").write_text(json.dumps(given, indent=1))
    return folder, called


def gate_children(load):
    return WORK / "children" / load


def gate_job(run, load, n, *, group):
    folders = {
        c: gate_folder(run, load, n, critic=c, group=group) for c in GATE_CRITICS
    }
    if all(is_stored(f, MODEL) for f in folders.values()):
        return True
    if STOP.is_set():
        return False
    env = {k: v for k, v in os.environ.items() if k not in ("KIT_WORK", "RECALL_WORK")}
    env.pop("CLAUDE_CODE_SESSION_ID", None)
    env["PLAIN_CRITIC_WORK"] = str(gate_children(load))
    owed = {c: f for c, f in folders.items() if not is_stored(f, MODEL)}
    with ThreadPoolExecutor(len(owed)) as pool:
        jobs = [
            pool.submit(
                gate_repeat, run, load, n, group=group, critic=c, out=out, env=env
            )
            for c, out in owed.items()
        ]
    said = [job.result() for job in jobs]
    failed = [
        f"{c}: {why}" for c, (why, _) in zip(owed, said, strict=True) if why is not None
    ]
    left = sorted({q for _, asked_by_hand in said for q in asked_by_hand})
    if failed:
        status = f"FAILED ({'; '.join(failed)})"
    elif left:
        status = f"done, not asked as they need the page driven: {', '.join(left)};"
    else:
        status = "done"
    log(status, f"r{run} {load} pass {n} {'-'.join(group)}")
    return not failed


def gate_repeat(run, load, n, *, group, critic, out, env):
    folder, called = round_folder(run, load, n, group, critic=critic)
    p = subprocess.run(
        [
            sys.executable,
            str(VAULT / "gate-critics.py"),
            str(folder),
            "--pass",
            str(n),
        ],  # ruling:R793-4
        capture_output=True,
        text=True,
        cwd=VAULT,
        env=env,
    )
    (folder / "gate-critics.log").write_text(p.stdout + p.stderr)
    if USAGE_LIMIT in p.stdout:
        STOP.set()
    hand = folder / f"gate/hand-{n}.txt"
    left = list(gate_questions(hand)) if hand.exists() else []
    if p.returncode != 0:
        return (p.stdout + p.stderr).strip(), left
    all_left = set(left) >= set(gate_questions(folder / f"gate/look-{n}.txt"))
    said = (
        {"answers": {v: {} for v in called.values()}, "clashes": []}
        if all_left
        else json.loads((folder / f"gate/critic-a-{n}.json").read_text())
    )
    answers = {cid: said["answers"][v] for cid, v in called.items()}
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(folder / f"gate/look-{n}.txt", out / "look.txt")
    parsed = {"answers": answers, "clashes": said["clashes"], "by_hand": left}
    stored = {"parsed": parsed, "model": MODEL, "effort": EFFORT}
    (out / "result.json").write_text(json.dumps(stored, indent=1))
    return None, left


def script_records():
    return {line.id for line in MOTION_RECORDS.parse_table(FLOW_TABLE.read_text())}


def is_script_plant(k):
    return k.get("set") == "script"


def names_plant(plant, fault):
    return plant["subject"] in fault["subject"]


def script_plants():
    return [
        k for k in json.load(open(ROOT / "fixtures/key.json")) if is_script_plant(k)
    ]


def script_table():
    wanted = {k["record"] for k in script_plants()}
    text = FLOW_TABLE.read_text()
    kept = [line.raw for line in MOTION_RECORDS.parse_table(text) if line.id in wanted]
    table = WORK / "script.table"
    table.parent.mkdir(parents=True, exist_ok=True)
    table.write_text("\n".join(kept) + "\n")
    return table


def script_folder(run, name):
    return WORK / f"runs/r{run}/script/{name}"


def script_job(run, name, table):
    out = script_folder(run, name)
    if (out / "motion.json").exists():
        return True
    p = subprocess.run(
        [
            sys.executable,
            str(GATE_SCRIPTS / "check-flow.py"),
            str(ROOT / "fixtures" / name / "index.html"),
            "--out",
            str(out),
            "--records",
            "--table",
            str(table),
        ],
        capture_output=True,
        text=True,
        cwd=VAULT,
        timeout=SCRIPT_TIMEOUT,
    )
    ok = p.returncode in (0, 1) and (out / "motion.json").exists()
    why = (p.stderr.strip().splitlines() or [f"exit {p.returncode}"])[-1]
    log("done" if ok else f"FAILED {why}", f"r{run} script {name}")
    return ok


def script_faults(run, name, record):
    got = json.load(open(script_folder(run, name) / "motion.json"))["records"]
    return got.get(record, {}).get("faults", [])


def script_tally(runs, names):
    plants = [k for k in script_plants() if k["candidate"] in names]
    out = {"plants": {}, "pages": {}}
    for k in plants:
        caught = [
            any(
                names_plant(k, f) for f in script_faults(r, k["candidate"], k["record"])
            )
            for r in runs
        ]
        out["plants"][k["id"]] = caught
        print(f"{k['id']} ({k['record']}): caught in {sum(caught)} of {len(runs)} runs")
    for name in names:
        for record in sorted({k["record"] for k in plants}):
            n = [
                sum(
                    not any(
                        names_plant(k, f)
                        for k in plants
                        if k["candidate"] == name and k["record"] == record
                    )
                    for f in script_faults(r, name, record)
                )
                for r in runs
            ]
            out["pages"].setdefault(name, {})[record] = n
            print(f"{name} {record}: {'/'.join(map(str, n))} other fault(s) by run")
    (WORK / "scripts.json").write_text(json.dumps(out, indent=1))
    return out


def usage():
    tot = {}
    ran = [(f, f.relative_to(WORK).parts[2]) for f in WORK.glob("runs/**/result.json")]
    ran += [
        (f, f.relative_to(WORK).parts[1])
        for f in WORK.glob("children/*/runs/*/result.json")
    ]
    for f, key in ran:
        r = json.load(open(f))
        if "usage" not in r:
            continue
        u = r["usage"] or {}
        if key == "chain":
            key = "fix"
        t = tot.setdefault(
            key,
            {"n": 0, "in": 0, "cache_read": 0, "cache_write": 0, "out": 0, "secs": 0},
        )
        t["n"] += 1
        t["in"] += u.get("input_tokens", 0)
        t["out"] += u.get("output_tokens", 0)
        t["cache_read"] += u.get("cache_read_input_tokens", 0)
        t["cache_write"] += u.get("cache_creation_input_tokens", 0)
        t["secs"] += r.get("secs", 0)
    for k, t in sorted(tot.items()):
        total = t["in"] + t["cache_read"] + t["cache_write"] + t["out"]
        print(
            f"{k:12} n={t['n']:3}  total/child={total // max(t['n'], 1):>8,}  out/child={t['out'] // max(t['n'], 1):>7,}  "
            f"secs/child={t['secs'] // max(t['n'], 1)}"
        )


def run_ids(text):
    return [int(r) for r in text.split(",")]


def add_runs(ap, runs=run_ids):
    ap.add_argument("--runs", type=runs, default="1,2,3")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "mode",
        choices=[
            "packets",
            "critics",
            "chain",
            "gate-lists",
            "gate",
            "scripts",
            "usage",
        ],
    )
    add_runs(ap)
    ap.add_argument(
        "--critics", default="W,W2,W3,T-function,T-type,T-colour,T-layout,T-trust"
    )
    ap.add_argument(
        "--cands",
        help="candidate names or neutral ids; default every candidate, the gate pages only for gate",
    )
    ap.add_argument("--loads", help=f"gate loads, comma-joined: of {', '.join(GATE)}")
    ap.add_argument(
        "--passes", help="<load>:<pass>,...; default every pass of each load"
    )
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    if a.mode == "usage":
        return usage()
    if a.mode in ("gate-lists", "gate") and not a.loads:
        ap.error(f"{a.mode} needs --loads, of {', '.join(GATE)}")
    if a.mode == "gate-lists":
        loads = a.loads.split(",")
        if any(load not in GATE for load in loads):
            ap.error(f"--loads: one of {', '.join(GATE)}")
        return gate_lists(loads)
    if a.mode == "packets":
        return render_packets()
    gate_pages = {CID[n] for n in META["gate_pages"]}
    cands = (
        [c if c in NAME else CID.get(c, c) for c in a.cands.split(",")]
        if a.cands
        else []
    )
    if any(c not in NAME for c in cands):
        ap.error(
            f"--cands: no candidate {', '.join(c for c in cands if c not in NAME)}"
        )
    if a.mode == "scripts":
        names = [NAME[c] for c in cands] or sorted(
            {
                n
                for k in script_plants()
                for n in (k["candidate"], source(k["candidate"]))
            }
        )
        table = script_table()
        with ThreadPoolExecutor(a.jobs) as ex:
            jobs = [ex.submit(script_job, r, n, table) for r in a.runs for n in names]
            results = [j.result() for j in jobs]
        if not all(results):
            print(f"{sum(results)} of {len(results)} finished")
            sys.exit(1)
        script_tally(a.runs, names)
        return
    cands = cands or [
        c for c in sorted(NAME) if a.mode == "gate" or c not in gate_pages
    ]
    if a.mode == "gate":
        try:
            plan = pass_plan(a.loads.split(","), a.passes)
        except ValueError as e:
            ap.error(str(e))
        suited = {load: [c for c in cands if suits(load, NAME[c])] for load in plan}
        for load, mine in suited.items():
            if not mine:
                ap.error(
                    f"{load}: no candidate given has its facts, {', '.join(GATE[load]['facts'])}"
                )
    require_canary()
    with ThreadPoolExecutor(a.jobs) as ex:
        if a.mode == "critics":
            for cid in cands:
                if any(shown_motion(c, NAME[cid]) for c in a.critics.split(",")):
                    motion_sheet(NAME[cid])
            jobs = [
                ex.submit(critic_job, r, c, cid)
                for r in a.runs
                for c in a.critics.split(",")
                for cid in cands
            ]
        elif a.mode == "gate":
            for cid in cands:
                parts_key(NAME[cid])
            for load in plan:
                for cid in suited[load]:
                    if moves(load, cid):
                        motion_sheet(NAME[cid])
            groups = {
                load: gate_groups(
                    mine, {c: sheets_of(c, has_motion(load)) for c in mine}
                )
                for load, mine in suited.items()
            }
            for load in plan:
                gate_children(load).mkdir(parents=True, exist_ok=True)
                shutil.copy(WORK / "canary.json", gate_children(load) / "canary.json")
            jobs = [
                ex.submit(gate_job, r, load, n, group=group)
                for r in a.runs
                for load, passes in plan.items()
                for n in passes
                for group in groups[load]
            ]
        else:
            jobs = [ex.submit(chain_job, r, cid) for r in a.runs for cid in cands]
        results = [j.result() for j in jobs]
    print(
        f"{sum(results)} of {len(results)} finished"
        + ("; stopped at the usage limit" if STOP.is_set() else "")
    )
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
