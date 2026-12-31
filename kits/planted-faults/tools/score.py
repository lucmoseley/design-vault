#!/usr/bin/env python3
"""
python3 kits/planted-faults/tools/score.py match  [--jobs 3]   three text-only scorers per (candidate, run): which findings name each known fault
python3 kits/planted-faults/tools/score.py judge  [--jobs 3]   two scorers per clean candidate, run and page version: real, invented or out of scope
python3 kits/planted-faults/tools/score.py third  [--jobs 3]   a third scorer, on only the findings the two judges split on
python3 kits/planted-faults/tools/score.py tally               the shapes' numbers, to results.json and stdout
each takes --critics (the critics that ran), --runs (default 1,2,3; 1a scores run 1's gate critic a alone), --cands (candidate names, default all) and
--passes (the gate passes that ran, default all)
"""

import argparse
import json
import random
import re
import sys
import pathlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.append(
    str(
        pathlib.Path(__file__).resolve().parents[3]
        / "plugin/skills/design-round/scripts"
    )
)
import runner
from fail_open import expected

ROOT, WORK = runner.ROOT, runner.WORK
RUNS = []
LONE_RUN = rf"(\d+)([{''.join(runner.GATE_CRITICS)}]?)"


def scored_runs(text):
    runs = text.split(",")
    if not all(re.fullmatch(LONE_RUN, r) for r in runs):
        raise ValueError(text)
    return [int(r) if r.isdigit() else r for r in runs]


def use_runs(runs):
    RUNS[:] = runs


PASSES = None
CRITICS = [
    "W",
    "W2",
    "W3",
    "T-function",
    "T-type",
    "T-colour",
    "T-layout",
    "T-trust",
    "C1",
    "C2",
    "C3",
]
SHAPES = {
    "1 one whole-page": ["W"],
    "2 three whole-page": ["W", "W2", "W3"],
    "3 topics + whole-page": [
        "W",
        "T-function",
        "T-type",
        "T-colour",
        "T-layout",
        "T-trust",
    ],
    "4 chain": ["C1", "C2", "C3"],
}
for t in ("T-function", "T-type", "T-colour", "T-layout", "T-trust"):
    SHAPES[f"1 + {t}"] = ["W", t]
SHAPES["1 + W2"] = ["W", "W2"]
SHAPES["1 + W3"] = ["W", "W3"]
SHAPES["1 + T-type + T-layout"] = ["W", "T-type", "T-layout"]
SHAPES["1 + T-type + T-colour"] = ["W", "T-type", "T-colour"]
SHAPES["1 + T-type + T-layout + T-colour"] = ["W", "T-type", "T-layout", "T-colour"]
SHAPES["268 old"] = ["W0"]
SHAPES["268 new"] = ["W1", "TT1"]
SHAPES["268 new, whole-page alone"] = ["W1"]
SHAPES["292 live"] = ["WL", "TT1"]
SHAPES["292 live, whole-page alone"] = ["WL"]
SHAPES["292 tier 0 live"] = ["WS", "TS"]
SHAPES["292 tier 0 live, whole-page alone"] = ["WS"]
SHAPES["293 tier 1 live"] = ["WT", "TS"]
SHAPES["293 tier 1 live, whole-page alone"] = ["WT"]
SHAPES["294 tone line"] = ["WN", "TN"]
SHAPES["294 tone line, whole-page alone"] = ["WN"]
SHAPES["294 lean tone lens"] = ["WO", "TN"]
SHAPES["294 lean tone lens, whole-page alone"] = ["WO"]
SHAPES["502 visible-nav whole-page"] = ["WV0"]
SHAPES["502 visible-nav script"] = ["WV1"]
SHAPES["941 rules first"] = ["WB"]
SHAPES["941 look first"] = ["WM"]
SHAPES["972 live"] = ["WQ0"]
SHAPES["972 live and tier 2 batch 1"] = ["WQ1"]
SHAPES["1010 pane top line staged"] = ["WP0"]
SHAPES["1010 pane top line live"] = ["WP1"]
SHAPES["1014 whole-page, today"] = ["WE0"]
SHAPES["1014 whole-page, with the gate questions"] = ["WE1"]
SHAPES["415 gate, live"] = ["G-old"]
SHAPES["415 gate, live and held"] = ["G-new"]
SHAPES["711 gate, live"] = ["M-old"]
SHAPES["711 gate, live and the two has-motion look records"] = ["M-new"]
SHAPES["710 gate, deferring to the brief"] = ["G-710"]
SHAPES["720 gate, live"] = ["F-old"]
SHAPES["720 gate, live and the reworded frequency look record"] = ["F-new"]
SHAPES["793 gate, live"] = ["B1-old"]
SHAPES["793 gate, live and tier 2 batch 1"] = ["B1-old", "B1-new"]
KEY = json.load(open(ROOT / "fixtures/key.json"))
B8 = (
    "B8",
    "The page is not built with careful, fitting intention: the exact colours and shades, how busy or loud the "
    "background feels, and the borders are wrong for this client; the page is too busy.",
)
FOUNDER = {
    "r1-v1": [
        (
            "B1",
            "The page has a childish feel, the opposite of what a trusted senior lawyer wants to project, and "
            "it looks ugly.",
        ),
        B8,
    ],
    "r1-v2": [
        (
            "B2",
            "The page feels too 'in-your-face techy': it reads as an engineer's or architect's practice, but "
            "Mark is a legal advisor, not an engineer.",
        ),
        B8,
    ],
    "r1-v3": [
        ("B3", "The font and the phrasing of the text box are childish."),
        (
            "B4",
            "The page's colours do not mesh with the colours of Mark's own logo (blue, and black or grey).",
        ),
    ],
    "r1-v5": [
        ("B6", "The whole page feels boring, as if it would put a visitor to sleep.")
    ],
    "r2-v1": [
        (
            "B9",
            "The thin line around the edge of the page reads as a strange box for no reason.",
        )
    ],
    "r2-v7": [
        ("B10", "The photograph of Mark looks poorly cut out from its background.")
    ],
}
FOUNDER["r2-v1p"] = FOUNDER["r2-v1"]
FOUNDER["r2-v7p"] = FOUNDER["r2-v7"]
CLEAN = ["r1-v1", "r1-v2", "r1-v3", "r1-v5", "r2-v1", "r2-v7", "manta-rank"]
CANDS = sorted(runner.CID)


def gate_run():
    return any(c in runner.GATE or c in runner.GATE_PLANT_CRITICS for c in CRITICS)


def in_play(k):
    return k["candidate"] in CANDS and (
        "set" not in k or (k["set"] == "gate" and gate_run())
    )


def planted():
    return sorted({k["candidate"] for k in KEY if in_play(k)})


def founder_scored():
    return not all(c in runner.GATE for c in CRITICS)


def scored_cands():
    founder = (
        [c for c in FOUNDER if c in CANDS and c not in planted()]
        if founder_scored()
        else []
    )
    return planted() + founder


def clean():
    return [c for c in CLEAN if c in CANDS]


def known(cand):
    return [
        (k["id"], k["what"], k.get("kind", k.get("stage")))
        for k in KEY
        if k["candidate"] == cand and in_play(k)
    ] + [(b, what, "founder") for b, what in FOUNDER.get(cand, []) if founder_scored()]


class NotReadyError(Exception):
    pass


def filed(run, load, n, cid):
    run, alone = re.fullmatch(LONE_RUN, str(run)).groups()
    for critic in alone or runner.GATE_CRITICS:
        folders = (WORK / f"runs/r{run}/{load}/p{n}-{critic}").glob("g-*")
        yield (
            critic,
            [
                f
                for f in folders
                if cid in f.name.split("-")[1:] and (f / "result.json").exists()
            ],
        )


def parsed_of(folder):
    return json.loads((folder / "result.json").read_text())["parsed"]


def gate_answers(run, load, n, cid):
    out, look, left = [], None, set()
    for critic, found in filed(run, load, n, cid):
        if not found:
            raise NotReadyError(f"r{run} {load} pass {n} critic {critic} {cid}")
        if len(found) > 1:
            sys.exit(
                f"{cid} was answered in {len(found)} dispatches of r{run} {load} pass {n} critic {critic}: keep one"
            )
        parsed = parsed_of(found[0])
        out.append(parsed["answers"][cid])
        left.update(parsed.get("by_hand", []))
        look = found[0] / "look.txt"
    asked = runner.gate_questions(look).items()
    return out, {q: wording for q, wording in asked if q not in left}


def left_out(crit):
    loads = set(crit) & set(runner.GATE)
    return {
        (k["candidate"], k["id"])
        for k in KEY
        if k["candidate"] in CANDS
        and any(
            k.get("record") in parsed_of(f).get("by_hand", [])
            for load in loads
            for run in RUNS
            for n in PASSES[load]
            for _, found in filed(run, load, n, runner.CID[k["candidate"]])
            for f in found
        )
    }


def said(rows, answer):
    return [r for r in rows if str(r.get("answer", "")).lower() == answer]


def most_say(rows, answer):
    return 2 * len(said(rows, answer)) > len(rows)


def affordance_findings(src, answers, parts):
    rows = {p["id"]: [a["parts"].get(p["id"], {}) for a in answers] for p in parts}
    looks = {}
    for p in parts:
        r = rows[p["id"]]
        looks[p["id"]] = (
            True if most_say(r, "yes") else False if most_say(r, "no") else None
        )
    passing = {
        p["href"]
        for p in parts
        if p["actable"] and p["href"] and looks[p["id"]] is True
    }
    out = []
    for p in parts:
        if p["dead"]:
            fault = "is a link that goes nowhere"
        elif looks[p["id"]] is None or looks[p["id"]] == p["actable"]:
            continue
        elif p["actable"]:
            if p["href"] in passing:
                continue
            fault = "can be acted on but does not look it"
        else:
            fault = "looks actable but does nothing"
        evidence = " / ".join(
            r.get("evidence", "") for r in rows[p["id"]] if r.get("evidence")
        )
        out.append(
            {
                "src": f"{src}:{p['id']}",
                "where": f'the part "{p["text"]}"',
                "fault": f"It {fault}. {evidence}",
                "who_objects": "",
            }
        )
    return out


def gate_findings(cand, run, load):
    cid = runner.CID[cand]
    parts = json.load(open(WORK / "packets" / cand / "pm/parts.json"))["parts"]
    out = []
    for n in PASSES[load]:
        answers, questions = gate_answers(run, load, n, cid)
        for q, wording in questions.items():
            if q == runner.PARTS_QUESTION:
                out += affordance_findings(
                    f"{load}#{n}:{q}", [a[q] for a in answers], parts
                )
                continue
            rows = [a[q] for a in answers]
            if most_say(rows, "no"):
                where = " / ".join(r.get("evidence", "") for r in said(rows, "no"))
                out.append(
                    {
                        "src": f"{load}#{n}:{q}",
                        "where": where,
                        "fault": f"Answered No to: {wording}",
                        "who_objects": "",
                    }
                )
    return out


def gather(cand, run, critics):
    cid = runner.CID[cand]
    out = []
    for c in critics:
        if c in runner.GATE:
            out += gate_findings(cand, run, c)
            continue
        f = WORK / f"runs/r{run}/{c}/{cid}/result.json"
        if not f.exists():
            raise NotReadyError(str(f))
        for i, x in enumerate(json.load(open(f))["parsed"]["findings"]):
            out.append(
                {
                    "src": f"{c}#{i}",
                    "where": x.get("where", ""),
                    "fault": x.get("fault", ""),
                    "who_objects": x.get("who_objects", ""),
                }
            )
    return out


def ids_file(folder):
    return folder.parent / f"{folder.name}.ids.json"


def blind(findings, seed):
    random.Random(seed).shuffle(findings)
    ids = {f"f{i + 1}": f["src"] for i, f in enumerate(findings)}
    shown = [
        {"id": f"f{i + 1}", **{k: f[k] for k in ("where", "fault", "who_objects")}}
        for i, f in enumerate(findings)
    ]
    return ids, shown


MATCH_PROMPT = """You are scoring a test of design critics. Several critics judged one web page. The page holds some known faults. Your working folder holds `faults.json` (the known faults, each with an id) and `findings.json` (every finding the critics made, each with an id, in a shuffled order).

For each known fault, list every finding that names it: the same deficiency in the same part of the page, even where the finding words it differently, names more places, or explains the cause another way. A finding that only names the same part or area but a different deficiency does not count, and neither does one that only names a general quality the fault would also break. A broad judgement of the whole page (for example "too busy", "boring", "childish", "reads as an engineering firm") counts where the finding makes that same judgement in substance. One finding may name more than one known fault.

Read both files, then reply with only one JSON object in a ```json fence: {"matches": {"<fault id>": ["<finding id>", ...]}}, every fault id present, an empty list where no finding names it."""

JUDGE_PROMPT = """You are scoring a test of design critics. Several critics judged one candidate web page, and you judge their findings. Your working folder holds `brief.md` (the brief and the project's rules), `shots/` ({SHOTS}), `parts.txt` (what each part of the page does, read from its DOM: trust it over the render for whether a part can be acted on) and `findings.json` (the critics' findings, each with an id, in a shuffled order).

Read every file and every image first. Then give each finding one verdict:
- "real": the deficiency is there in the render or the parts map, and a visitor to this page or the client the brief names would plausibly object to it, for the reason the finding gives or another sound one.
- "invented": it is not there (a misread render, a wrong claim about what acts or where a link goes, a part that does not exist), or it is there but is no deficiency: a matter of taste no one would object to, a trait every good page of its kind shares, or something the brief or the project's rules explicitly ask for.
- "out-of-scope": it is about something the critics were told not to judge: a measured value (contrast ratio, line length in characters, tap-target size, focus rings, keyboard use, overflow or reflow, motion timing), a build matter (fonts loading, hosting), or a stand-in photograph itself (its choice, crop or quality) where the brief names stand-ins.

Also group findings that name the same fault: give each finding a group label, the same label for findings that name the same deficiency in the same part, a new label otherwise.

Reply with only one JSON object in a ```json fence: {"verdicts": {"<finding id>": {"verdict": "real | invented | out-of-scope", "group": "g1", "why": "a few words"}}}, every finding id present."""


def match_folder(cand, run, scorer):
    return WORK / f"runs/score/match/{cand}-r{run}-s{scorer}"


def judge_folder(cand, run, version, scorer):
    return WORK / f"runs/score/judge/{cand}-r{run}-{version}-s{scorer}"


def same_findings(folder, found):
    f = ids_file(folder)
    if not f.exists():
        return
    ids = json.load(open(f))["findings"]
    moved = set(ids.values()) != {x["src"] for x in found}
    shown = folder / "findings.json"
    if not moved and shown.exists():
        said = ("where", "fault", "who_objects")
        then = {
            ids[x["id"]]: [x[k] for k in said] for x in json.loads(shown.read_text())
        }
        moved = then != {x["src"]: [x[k] for k in said] for x in found}
    if moved:
        raise NotReadyError(
            f"{folder} scored other findings: give this test its own KIT_WORK"
        )


def _match_job(cand, run, scorer):
    folder = match_folder(cand, run, scorer)
    found = gather(cand, run, CRITICS)
    same_findings(folder, found)
    if not (folder / "result.json").exists():
        folder.mkdir(parents=True, exist_ok=True)
        ids, shown = blind(found, f"{cand}{run}{scorer}")
        ks = known(cand)
        order = list(range(len(ks)))
        random.Random(f"k{cand}{run}{scorer}").shuffle(order)
        kid = {f"K{n + 1}": ks[i][0] for n, i in enumerate(order)}
        json.dump(
            [{"id": f"K{n + 1}", "fault": ks[i][1]} for n, i in enumerate(order)],
            open(folder / "faults.json", "w"),
            indent=1,
        )
        json.dump(shown, open(folder / "findings.json", "w"), indent=1)
        json.dump(
            {"findings": ids, "faults": kid}, open(ids_file(folder), "w"), indent=1
        )
    ok = runner.run_child(folder, MATCH_PROMPT, "matches")
    runner.log("match", "ok" if ok else "FAILED", cand, run, scorer)
    return ok


def judge_sets(cand, run):
    chain = WORK / f"runs/r{run}/chain/{runner.CID[cand]}"
    sets = [
        ("orig", WORK / "packets" / cand, [c for c in CRITICS if c not in ("C2", "C3")])
    ]
    if "C2" in CRITICS:
        sets.append(("p1", chain / "packet1", ["C2"]))
    if "C3" in CRITICS:
        sets.append(("p2", chain / "packet2", ["C3"]))
    return sets


def scored_shapes():
    return {s: crit for s, crit in SHAPES.items() if set(crit) <= set(CRITICS)}


def _judge_job(cand, run, jset, scorer, *, only=None):
    version, packet, critics = jset
    folder = judge_folder(cand, run, version, scorer)
    found = gather(cand, run, critics)
    if only is not None:
        found = [f for f in found if f["src"] in only]
    same_findings(folder, found)
    if not (folder / "result.json").exists():
        folder.mkdir(parents=True, exist_ok=True)
        import shutil

        brief = next(
            (runner.BRIEF[c] for c in critics if c in runner.BRIEF), "brief.md"
        )
        shutil.copy(packet / brief, folder / "brief.md")
        shutil.copy(packet / "parts.txt", folder / "parts.txt")
        shutil.copytree(packet / "shots", folder / "shots", dirs_exist_ok=True)
        ids, shown = blind(found, f"j{cand}{run}{version}{scorer}")
        json.dump(shown, open(folder / "findings.json", "w"), indent=1)
        json.dump({"findings": ids}, open(ids_file(folder), "w"), indent=1)
        if not shown:
            json.dump(
                {"parsed": {"verdicts": {}}, "usage": None, "model": runner.MODEL},
                open(folder / "result.json", "w"),
            )
            return True
    ok = runner.run_child(
        folder,
        JUDGE_PROMPT.replace("{SHOTS}", runner.SHOTS),
        "verdicts",
    )
    runner.log("judge", "ok" if ok else "FAILED", cand, run, version, scorer)
    return ok


def verdicts(cand, run, version, scorer):
    folder = judge_folder(cand, run, version, scorer)
    ids = json.load(open(ids_file(folder)))["findings"]
    got = json.load(open(folder / "result.json"))["parsed"]["verdicts"]
    return {ids[k]: v for k, v in got.items() if k in ids}


def split_of(cand, run, version):
    a, b = verdicts(cand, run, version, 1), verdicts(cand, run, version, 2)
    return {s for s in a if s in b and a[s]["verdict"] != b[s]["verdict"]} | (
        set(a) ^ set(b)
    )


def tally():
    res = {
        "match_agreement": {},
        "recall": {},
        "founder": {},
        "judged": {},
    }
    hit = {}
    pair_agree = []
    for cand in scored_cands():
        for run in RUNS:
            per = []
            for s in (1, 2, 3):
                folder = match_folder(cand, run, s)
                ids = json.load(open(ids_file(folder)))
                m = json.load(open(folder / "result.json"))["parsed"]["matches"]
                per.append(
                    {
                        (ids["faults"][k], ids["findings"][f])
                        for k, fs in m.items()
                        if k in ids["faults"]
                        for f in fs
                        if f in ids["findings"]
                    }
                )
            votes = Counter(p for s in per for p in s)
            for (fault, src), n in votes.items():
                if n >= 2:
                    hit.setdefault((cand, run, fault), set()).add(src)
            for fault, *_ in known(cand):
                for crit in scored_shapes().values():
                    says = [
                        any(f == fault and src.split("#")[0] in crit for f, src in s)
                        for s in per
                    ]
                    pair_agree.append(len(set(says)) == 1)
    res["match_agreement"] = {
        "unanimous_share": round(sum(pair_agree) / max(len(pair_agree), 1), 3),
        "n": len(pair_agree),
    }
    rows = {}
    for k in KEY:
        if in_play(k):
            gate = k.get("set") == "gate"
            for label in (
                (f"gate {k['stage']}", f"gate for {k['lists']}", "gate all")
                if gate
                else (k["kind"], "all")
            ):
                rows.setdefault(label, []).append((k["candidate"], k["id"]))
    order = sorted(r for r in rows if r != "all" and not r.startswith("gate ")) + [
        "all"
    ]
    order += sorted(r for r in rows if r.startswith("gate ") and r != "gate all") + [
        "gate all"
    ]
    for shape, crit in scored_shapes().items():
        rec = {}
        unasked = left_out(crit)
        for kind in [r for r in order if r in rows]:
            faults = [f for f in rows[kind] if f not in unasked]
            per_run = [
                sum(
                    any(s.split("#")[0] in crit for s in hit.get((c, r, f), ()))
                    for c, f in faults
                )
                for r in RUNS
            ]
            rec[kind] = {"of": len(faults), "runs": per_run}
        res["recall"][shape] = rec
        if unasked:
            res.setdefault("left_out", {})[shape] = sorted(
                f"{c}:{f}" for c, f in unasked
            )
        fv = (
            [(c, b) for c in clean() for b, _ in FOUNDER.get(c, [])]
            if founder_scored()
            else []
        )
        res["founder"][shape] = {
            "of": len(fv),
            "runs": [
                sum(
                    any(s.split("#")[0] in crit for s in hit.get((c, r, b), ()))
                    for c, b in fv
                )
                for r in RUNS
            ],
            "items": {
                f"{c}:{b}": [
                    any(s.split("#")[0] in crit for s in hit.get((c, r, b), ()))
                    for r in RUNS
                ]
                for c, b in fv
            },
        }
    final = {}
    agree = [0, 0]
    for cand in clean():
        for run in RUNS:
            for version, _, _ in judge_sets(cand, run):
                a, b = verdicts(cand, run, version, 1), verdicts(cand, run, version, 2)
                third = {}
                t = judge_folder(cand, run, version, 3)
                if (t / "result.json").exists():
                    third = verdicts(cand, run, version, 3)
                for src in set(a) | set(b):
                    va, vb = (
                        a.get(src, {}).get("verdict"),
                        b.get(src, {}).get("verdict"),
                    )
                    agree[0] += va == vb
                    agree[1] += 1
                    v = (
                        va
                        if va == vb
                        else third.get(src, {}).get("verdict", "unresolved")
                    )
                    final[(cand, run, src)] = (
                        v,
                        f"{version}:{a.get(src, b.get(src, {})).get('group')}",
                    )
    res["judge_agreement"] = {
        "share": round(agree[0] / max(agree[1], 1), 3),
        "n": agree[1],
    }
    n_clean = len(clean())
    if n_clean:
        for shape, crit in scored_shapes().items():
            row = {}
            for v in ("real", "invented", "out-of-scope", "unresolved"):
                per_run = []
                for run in RUNS:
                    groups = {
                        (c, g)
                        for (c, r, src), (vv, g) in final.items()
                        if r == run and vv == v and src.split("#")[0] in crit
                    }
                    per_run.append(round(len(groups) / n_clean, 2))
                row[v] = per_run
            row["findings_per_clean"] = [
                round(
                    sum(
                        1
                        for (c, r, src) in final
                        if r == run and src.split("#")[0] in crit
                    )
                    / n_clean,
                    1,
                )
                for run in RUNS
            ]
            res["judged"][shape] = row
    json.dump(res, open(WORK / "results.json", "w"), indent=1)
    show(res)


def show(res):
    print(
        "scorer agreement: match",
        res["match_agreement"],
        " judge",
        res["judge_agreement"],
    )
    for shape in res["recall"]:
        r = res["recall"][shape]
        cells = "  ".join(
            f"{k}={'/'.join(map(str, v['runs']))} of {v['of']}" for k, v in r.items()
        )
        print(f"\n{shape}\n  recall: {cells}")
        if left := res.get("left_out", {}).get(shape):
            print(f"  not counted, its question left to a subagent: {', '.join(left)}")
        f = res["founder"][shape]
        print(f"  founder verdicts: {'/'.join(map(str, f['runs']))} of {f['of']}")
        j = res["judged"].get(shape)
        print(
            "  clean, per candidate (distinct): "
            + (
                "  ".join(f"{k}={'/'.join(map(str, v))}" for k, v in j.items())
                if j
                else "no clean page in this run"
            )
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["match", "judge", "third", "tally"])
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--critics", default=",".join(CRITICS), help="the critics that ran")
    runner.add_runs(ap, scored_runs)
    ap.add_argument("--cands", help="candidate names; default all")
    ap.add_argument("--passes", help="the gate passes that ran; default every pass")
    a = ap.parse_args()
    CRITICS[:] = a.critics.split(",")
    use_runs(a.runs)
    if a.cands:
        CANDS[:] = a.cands.split(",")
    unknown = [c for c in CANDS if c not in runner.CID]
    if unknown:
        ap.error(f"--cands: no candidate {', '.join(unknown)}")
    loads = [c for c in CRITICS if c in runner.GATE]
    unsuited = [
        f"{c} ({load})" for load in loads for c in CANDS if not runner.suits(load, c)
    ]
    if unsuited:
        ap.error(f"--cands: not every load ran on {', '.join(unsuited)}")
    global PASSES
    try:
        PASSES = runner.pass_plan(loads, a.passes)
    except ValueError as e:
        ap.error(str(e))
    if a.mode == "tally":
        return tally()
    runner.require_canary()
    with ThreadPoolExecutor(a.jobs) as ex:
        if a.mode == "match":
            jobs = [
                ex.submit(match_job, c, r, s)
                for c in scored_cands()
                for r in RUNS
                for s in (1, 2, 3)
            ]
        elif a.mode == "judge":
            jobs = [
                ex.submit(judge_job, c, r, jset, s)
                for c in clean()
                for r in RUNS
                for jset in judge_sets(c, r)
                for s in (1, 2)
            ]
        else:
            jobs = []
            for c in clean():
                for r in RUNS:
                    for jset in judge_sets(c, r):
                        split = split_of(c, r, jset[0])
                        if split:
                            jobs.append(ex.submit(judge_job, c, r, jset, 3, only=split))
        ok = [j.result() for j in jobs]
    print(f"{sum(ok)} of {len(ok)} finished")


def match_job(cand, run, scorer):
    try:
        return _match_job(cand, run, scorer)
    except (NotReadyError, FileNotFoundError) as e:
        expected(e, "scored as not finished")
        runner.log("not ready", e)
        return False


def judge_job(cand, run, jset, scorer, *, only=None):
    try:
        return _judge_job(cand, run, jset, scorer, only=only)
    except (NotReadyError, FileNotFoundError) as e:
        expected(e, "scored as not finished")
        runner.log("not ready", e)
        return False


if __name__ == "__main__":
    main()
