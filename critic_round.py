import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

VAULT = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path(
    os.environ.get("PLAIN_CRITIC_WORK") or VAULT / ".claude/tmp/plain-critic"
).resolve()
os.environ["RECALL_WORK"] = str(WORK)
sys.path.insert(0, str(VAULT / "kits/recall/tools"))
import recall  # noqa: E402
import runner  # noqa: E402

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
CANDIDATE = re.compile(r"v[1-9]\d*-[\w-]+")
KINDS = {
    "web-surface": ("web page", "page"),
    "brand-art": ("piece of brand art", "picture"),
    "motion": ("animation", "animation"),
    "identity": ("style tile", "tile"),
    "print": ("print piece", "piece"),
    "social": ("social post", "post"),
}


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


PLUGIN = "design-vault@lucmoseley"


def enables_plugin(root):
    config = os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude"
    for path in (
        root / ".claude/settings.local.json",
        root / ".claude/settings.json",
        pathlib.Path(config) / "settings.json",
    ):
        if path.is_file():
            on = (read(path).get("enabledPlugins") or {}).get(PLUGIN)
            if on is not None:
                return on is True
    return False


def round_session(folder):
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    root = next((p for p in (folder, *folder.parents) if (p / ".git").exists()), None)
    if not session:
        return None
    if root is None:
        print(f"{folder} is in no repo, so no hook holds this round", file=sys.stderr)
        return None
    return session, root


def check_project(folder):
    held = round_session(folder)
    if held and not enables_plugin(held[1]):
        root = held[1]
        raise RefusedError(
            f"{root} does not enable the {PLUGIN} plugin, so nothing would hold this "
            f'round to its record: set enabledPlugins["{PLUGIN}"] to true in '
            f"{root / '.claude/settings.json'}, commit it, and run the round in a "
            "session started afterwards"
        )


def owe_round(folder, told):
    held = round_session(folder)
    if not held:
        return
    owed = pathlib.Path.home() / ".claude/design-round-owed"
    owed.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^\w-]", "_", held[0])
    row = {"ticket": told["ticket"], "round": told["round"], "folder": str(folder)}
    with open(owed / f"{name}.jsonl", "a") as out:
        out.write(json.dumps(row) + "\n")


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
    return recall.tokens_of(got)
