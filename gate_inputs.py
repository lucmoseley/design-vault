import shutil
import subprocess
import sys

from critic_round import VAULT, RefusedError, read

SCRIPTS = VAULT / "plugin/skills/design-round/scripts"


def make_facts(folder, name, page, end, *, date):
    out = folder / name / f"facts{end}"
    shutil.rmtree(out, ignore_errors=True)
    at = page if "://" in page else str(folder / page)
    cmd = [sys.executable, SCRIPTS / "critic-facts.py", at, "--out", out]
    if date:
        cmd += ["--date", date]
    made = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if made.returncode:
        raise RefusedError(
            f"{name}: critic-facts.py exited {made.returncode}: {(made.stderr or made.stdout).strip()}"
        )
    return read(out / "facts.json")["counts"]
