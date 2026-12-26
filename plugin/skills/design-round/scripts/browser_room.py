import os
import pathlib
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from fail_open import fail_open  # noqa: E402

LAUNCHER_HELD = "WFC_BROWSER_SLOT"  # workflow-core#8575
ASKED = "DESIGN_VAULT_BROWSER_ROOM"
RESOLVER = os.path.join("scripts", "lib", "resolve-core.js")
FLAG = "--browser"


class NoLauncherError(Exception):
    pass


def _adopter():
    cwd = pathlib.Path.cwd()
    return next((d for d in (cwd, *cwd.parents) if (d / RESOLVER).is_file()), None)


def _launcher(root):
    ask = "require(process.argv[1]).resolveCore({root: process.argv[2]})"
    try:
        done = subprocess.run(
            ["node", "-p", ask, str(root / RESOLVER), str(root)],
            capture_output=True,
            text=True,
            check=False,
        )
        if done.returncode:
            raise NoLauncherError(done.stderr.strip())
        path = os.path.join(done.stdout.strip(), "scripts", "queue-run.js")
        with open(path, encoding="utf8") as source:
            if FLAG not in source.read():
                raise NoLauncherError(f"{path} takes no {FLAG}")
    except OSError as exc:
        raise NoLauncherError(str(exc)) from exc
    return path


def _is_script_run():
    main = getattr(sys.modules.get("__main__"), "__file__", None)
    return main is not None and os.path.dirname(os.path.realpath(main)) == HERE


def rerun_when_room():
    if LAUNCHER_HELD in os.environ or ASKED in os.environ or not _is_script_run():
        return
    root = _adopter()
    if root is None:
        return
    os.environ[ASKED] = "1"
    try:
        launcher = _launcher(root)
    except NoLauncherError as exc:
        fail_open(exc, "the browser opens with no memory held for it")
        return
    words = [sys.executable, *sys.orig_argv[1:]]
    os.execvp("node", ["node", launcher, FLAG, "--", *words])
