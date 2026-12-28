import datetime
import fcntl
import json
import os
import pathlib
import re
import subprocess
from typing import NamedTuple

MAP = "827"
SIMILAR = re.compile(r"re-run with --distinct-from ([\d,]+)")
LABELS = ("wayfinder:task", "takes:implement", "kind:ticket")
MAIN = "refs/remotes/origin/main"
READ_BY_CRITICS = ("plugin/skills", "kits/planted-faults", "kits/recall")
CRITIC_TEXT = (
    "plugin/skills/design-critique",
    "plugin/skills/design-round/scripts/gate*.js",
    "kits/planted-faults/prompts",
    "kits/planted-faults/tools",
    "kits/recall/tools",
)
RUN_TITLE = "Run the recall set: what a vault critic reads has changed"
RUN_BODY = """Paths: kits/recall
Rulings: R825-1

## Problem

What the vault's critics read ({moved}) is not what was last scored on the recall set, so nothing shows that they still find more than a plain critic. `W` is the whole-page critic, `T` the type critic, `G` the gate questions.

## Do

Run the set by `kits/recall/README.md` §The regression run, on `main` as it stands that day.

## Acceptance criteria

- [ ] The results file is on `main`, so `python3 kits/recall/tools/recall.py due` prints nothing.
- [ ] The score, whether it passed, and the tokens spent are posted here.

## Values

none open: the test and the one run a day are #942's delegated decisions.
"""
FAILED_TITLE = "The vault's critics fell below {below} on the recall set ({day})"
FAILED_BODY = """Paths: kits/recall, plugin/skills/design-critique
Rulings: R825-1

## Problem

The recall run of {day} (`kits/recall/{name}`) failed: the vault's critics found fewer faults worth fixing a page than {below}.

```json
{score}
```

What the critics read changed in these commits since the run before:

{commits}

## Do

Find which commit lost the faults, and mend or revert it. The faults each critic found are in the run's replies file, in the main checkout's gitignored `private/recall/`.

## Acceptance criteria

- [ ] A recall run on the mended text passes.

## Values

none open: the test is #942's delegated decision.
"""


class Scored(NamedTuple):
    name: str
    at: datetime.datetime
    digests: dict


def scored(folder, *, but=None):
    rows = []
    for f in folder.glob("results-*.json"):
        data = json.loads(f.read_text())
        if f.name != but and data.get("digests"):
            at = datetime.datetime.fromisoformat(data["scored"])
            rows.append(Scored(f.name, at, data["digests"]))
    return sorted(rows, key=lambda r: r.at)


def newest(rows, critic):
    return next((r for r in reversed(rows) if critic in r.digests), None)


def changed(rows, now):
    last = {c: newest(rows, c) for c in now}
    return [c for c in now if last[c] is None or last[c].digests[c] != now[c]]


def scored_on(rows, day):
    return any(r.at.astimezone().date() == day for r in rows)


def replies_name(results):
    return results.replace("results-", "replies-", 1)


def git(vault, *args, check=True):
    cmd = ["git", "-C", str(vault), *args]
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def common_dir(vault):
    return pathlib.Path(
        git(
            vault, "rev-parse", "--path-format=absolute", "--git-common-dir"
        ).stdout.strip()
    )


def main_checkout(vault):
    return common_dir(vault).parent


def holds_main(vault):
    said = git(vault, "diff", "--quiet", MAIN, "--", *READ_BY_CRITICS, check=False)
    if said.returncode > 1:
        raise ValueError(said.stderr.strip())
    return said.returncode == 0


def gh_json(vault, *args):
    cmd = [os.environ.get("WFC_GH") or "gh", *args]
    said = subprocess.run(cmd, cwd=vault, capture_output=True, text=True, check=True)
    return json.loads(said.stdout)


def run_filer(vault, cmd, body):
    return subprocess.run(
        cmd, cwd=vault, input=body, capture_output=True, text=True, check=False
    )


def file_once(vault, title, body, *labels):
    with (common_dir(vault) / "recall-ticket.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        fields = ("--limit", "1000", "--json", "number,title")
        for issue in gh_json(vault, "issue", "list", "--state", "open", *fields):
            if issue["title"] == title:
                return f"its ticket is open: #{issue['number']}"
        cmd = ["node", str(vault / "scripts/lib/resolve-core.js")]
        cmd += ["scripts/file-issue.js", "--title", title, "--parent", MAP]
        for label in (*LABELS, *labels):
            cmd += ["--label", label]
        cmd += ["--origin", "follow-up", "--no-fault", "--body-file", "-"]
        said = run_filer(vault, cmd, body)
        alike = SIMILAR.search(said.stderr)
        if said.returncode and alike:
            said = run_filer(vault, [*cmd, "--distinct-from", alike[1]], body)
        said.check_returncode()
        return f"filed its ticket: {said.stdout.strip().splitlines()[-1]}"


def file_run(vault, moved):
    return file_once(vault, RUN_TITLE, RUN_BODY.format(moved=", ".join(moved)))


def commits_since(vault, rows):
    since = [f"--since={rows[-1].at.isoformat()}"] if rows else []
    log = git(
        vault,
        "log",
        "--no-merges",
        "--format=- %h %s",
        *since,
        "--",
        *CRITIC_TEXT,
    ).stdout
    return log.strip() or "- none: only the critics' model changed"


def file_failure(vault, name, result, before):
    below = " and ".join(result["regression"]["failed"])
    day = result["scored"][:10]
    body = FAILED_BODY.format(
        day=day,
        name=name,
        below=below,
        score=json.dumps(result["regression"], indent=1),
        commits=commits_since(vault, before),
    )
    held = gh_json(vault, "issue", "view", MAP, "--json", "labels")["labels"]
    urgent = [] if any(row["name"] == "urgent" for row in held) else ["urgent"]
    return file_once(vault, FAILED_TITLE.format(below=below, day=day), body, *urgent)
