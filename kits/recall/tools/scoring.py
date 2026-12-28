import collections
import itertools
import json
import math
import re
from fractions import Fraction

PLAIN, VAULT, VARIANT, LAST = "plain", "vault", "variant", "last"
PLAIN_CRITIC = "P"
NOW = {PLAIN_CRITIC: PLAIN, "W": VAULT, "T": VAULT, "G": VAULT}
ARM = (
    NOW
    | dict.fromkeys("ABCDEFHIJKO", VARIANT)
    | {f"{LAST}-{c}": LAST for c, arm in NOW.items() if arm == VAULT}
)
LEVELS = {"part": 1, "full": 2}
MATCHED = (("full", 2), ("full or part", 1))
VERDICTS = ("fix", "minor", "absent", "unsure")
REAL = VERDICTS[:2]
VOTES = 2  # guess, #828
SURE = 0.05  # guess, #828


def private_half(body):
    blocks = [
        json.loads(b) for b in re.findall(r"```json\n(.*?)\n```", body, re.DOTALL)
    ]
    if len(blocks) != 1 or set(blocks[0]) != {"pages", "key"}:
        raise ValueError("the comment holds no one json block of pages and key")
    return blocks[0]


def pass_count(look, asked, limit):
    said = re.search(r"in (\d+) passes of at most", look)
    if not said and asked > limit:
        raise ValueError(
            f"gate.js printed over {limit} questions with no pass count this reads"
        )
    return int(said.group(1)) if said else 1


def plain_words(text):
    text = re.sub(
        r"\s*[(\[]?`?\bvault\.[\w-]+`?(?:\s*,\s*`?vault\.[\w-]+`?)*[)\]]?",
        "",
        str(text),
    )
    return re.sub(r"\s*\(?`?rules/[\w./#-]+`?\)?", "", text).strip()


def one_line(where, fault):
    return ": ".join(t for t in (plain_words(where), plain_words(fault)) if t)


def subjects(pages):
    return {
        p["id"]: f"{p['repo']}/{p['path']}" if "path" in p else p["id"] for p in pages
    }


def replies(parsed, name):
    said = parsed.get(name)
    return said if isinstance(said, dict) else {}


def word(reply, name):
    return reply.get(name) if isinstance(reply, dict) else None


def unanswered(parsed, asked, allowed):
    given = replies(parsed, "answers")
    return [
        q for q in asked if str(word(given.get(q), "answer")).lower() not in allowed
    ]


def unmatched(parsed, faults, found):
    given = replies(parsed, "matches")
    wrong = {
        f
        for matches in given.values()
        for f, level in replies({"m": matches}, "m").items()
        if f not in found or level not in LEVELS
    }
    unread = {k for k, matches in given.items() if not isinstance(matches, dict)}
    return sorted((set(faults) ^ set(given)) | unread) + sorted(wrong)


def ungrouped(parsed, found):
    seen = collections.Counter(
        f for g in parsed["groups"] for f in g.get("findings", [])
    )
    return sorted(set(found) - set(seen)) + sorted(
        f for f, n in seen.items() if n > 1 or f not in found
    )


def unjudged(parsed, faults):
    given = replies(parsed, "verdicts")
    return [f for f in faults if word(given.get(f), "verdict") not in VERDICTS]


def settled(said):
    if said.count("fix") >= VOTES:
        return "fix"
    if sum(v in REAL for v in said) >= VOTES:
        return "minor"
    return "absent" if said.count("absent") >= VOTES else "unsure"


def agreed_level(levels):
    return sorted([*levels, *[0] * VOTES], reverse=True)[VOTES - 1]


def origin(src):
    run, critic, _ = src.split(":", 2)
    return int(run[1:]), critic


def runs_naming(sources, critic, level=0):
    levels = sources if isinstance(sources, dict) else dict.fromkeys(sources, 0)
    return {
        origin(src)[0]
        for src, n in levels.items()
        if origin(src)[1] == critic and n >= level
    }


def vault_critics(runs):
    return [c for c in runs if ARM[c] == VAULT]


def current(runs):
    return {c: n for c, n in runs.items() if ARM[c] != LAST}


def times(side):
    critic, _, k = side.partition(" x")
    return critic, int(k or 1)


def members(side, runs):
    if side == VAULT:
        return vault_critics(runs)
    if side == LAST:
        before = {c: f"{LAST}-{c}" for c in vault_critics(runs)}
        return [before[c] if before[c] in runs else c for c in before]
    return times(side)[0].split("+")


def sides(runs):
    pooled = [f"P x{k}" for k in range(2, runs.get("P", 0) + 1)]
    others = [c for c in runs if c != "P"]
    beside = [f"P+{c}" for c in others] if "P" in runs else []
    vault = [VAULT] if vault_critics(runs) else []
    return [c for c in runs if c == "P"] + pooled + others + vault + beside


def rivals(runs):
    plain = [s for s in sides(runs) if s in ("P", f"P x{runs.get('P')}")]
    variants = [c for c in runs if ARM[c] == VARIANT]
    pairs = [(VAULT, p) for p in plain if vault_critics(runs)]
    pairs += [(v, r) for v in variants for r in ("P", "W") if r in runs]
    pairs += [(c, "W") for c in vault_critics(runs) if c != "W" and "W" in runs]
    if runs.get("P", 0) > 1:
        pairs += [(s, "P x2") for s in sides(runs) if s.startswith("P+")]
    return pairs


def rate(side, sources, runs, level=0):
    critics = members(side, runs)
    if side in (VAULT, LAST) or len(critics) > 1:
        whole = range(max(runs[c] for c in critics))
        named = {c: runs_naming(sources, c, level) for c in critics}
        found = sum(any(k % runs[c] + 1 in named[c] for c in critics) for k in whole)
        return Fraction(found, len(whole))
    critic, k = times(side)
    n, c = runs[critic], len(runs_naming(sources, critic, level))
    return 1 - Fraction(math.comb(n - c, k), math.comb(n, k))


def only_critic(sources, runs, level=0):
    named = [c for c in runs if runs_naming(sources, c, level)]
    return named[0] if len(named) == 1 else None


def sign_flip(differences):
    sums = collections.Counter({0: 1})
    for d in differences:
        flipped = collections.Counter()
        for (total, ways), sign in itertools.product(sums.items(), (1, -1)):
            flipped[total + sign * d] += ways
        sums = flipped
    seen = abs(sum(differences))
    return sum(n for total, n in sums.items() if abs(total) >= seen) / sums.total()


def page_p(items, pair, runs, level=0):
    side, rival = pair
    by_page = collections.defaultdict(Fraction)
    for page, sources in items:
        by_page[page] += rate(side, sources, runs, level) - rate(
            rival, sources, runs, level
        )
    return sign_flip(list(by_page.values()))


def page_test(items, pair, runs, level=0):
    return round(page_p(items, pair, runs, level), 3)


def versus(items, pair, runs, level=0):
    side, rival = pair
    out = collections.Counter()
    for _, sources in items:
        a = rate(side, sources, runs, level)
        b = rate(rival, sources, runs, level)
        out["both"] += a * b
        out[f"{side} only"] += a * (1 - b)
        out[f"{rival} only"] += b * (1 - a)
        out["neither"] += (1 - a) * (1 - b)
    return {k: round(float(n), 1) for k, n in out.items()} | {
        "sign-flip p over pages": page_test(items, pair, runs, level)
    }


def regression(fixes, pages, runs, subject):
    chosen, held = pages

    def a_page(side, on):
        found = sum(rate(side, by, runs) for page, by in fixes if page in on)
        return Fraction(found) / len(on)

    vault, plain = a_page(VAULT, chosen), a_page(PLAIN_CRITIC, chosen)
    out = {"vault": vault, "one plain run": plain}
    failed = ["one plain run"] if vault < plain else []
    if held:
        items = [(subject[page], by) for page, by in fixes if page in held]
        now, before = a_page(VAULT, held), a_page(LAST, held)
        p = page_p(items, (VAULT, LAST), runs)
        out |= {
            "page versions the last vault was scored on": len(held),
            "vault on those": now,
            "last vault on those": before,
        }
        if now < before and p < SURE:
            failed.append("the last scored vault")
    fix = {k: round(float(n), 2) for k, n in out.items()}
    tested = {"sign-flip p against the last vault": round(p, 3)} if held else {}
    return {"fix a page": fix, **tested, "failed": failed}


def mean(values):
    values = list(values)
    return round(float(sum(values) / len(values)), 3) if values else None


def both_levels(sources, side, runs):
    return {
        name: mean(rate(side, named, runs, level) for named in sources)
        for name, level in MATCHED
    }


def judge_agreement(rows, levels, runs, panel):
    pairs = [r for r in rows for _ in r["judges"]]
    named = [levels[r["id"]] for r in pairs]
    other = [Fraction(len(r["judges"]) - 1, panel[r["page"]] - 1) for r in pairs]
    return {
        "judge faults": len(pairs),
        "one other judge": mean(other),
        **{side: both_levels(named, side, runs) for side in sides(runs)},
    }
