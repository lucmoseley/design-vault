import os
import pathlib
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from fail_open import fail_open  # noqa: E402

LAUNCHER_HELD = "WFC_BROWSER_SLOT"
NO_WAIT = "DESIGN_VAULT_NO_BROWSER_WAIT"
RESOLVER = os.path.join("scripts", "lib", "resolve-core.js")
FLAG = "--browser"
ASK_CORE = """
try {
  const [resolver, root] = process.argv.slice(1);
  process.stdout.write(require(resolver).resolveCore({ root }));
} catch (error) {
  process.stderr.write(error.message);
  process.exitCode = 1;
}
"""


class NoLauncherError(Exception):
    pass


def _adopter():
    cwd = pathlib.Path.cwd()
    for folder in (cwd, *cwd.parents):
        if (folder / RESOLVER).is_file():
            return folder
    raise NoLauncherError(f"no project holding {RESOLVER} at or above {cwd}")


def _launcher():
    root = _adopter()
    try:
        done = subprocess.run(
            ["node", "-e", ASK_CORE, str(root / RESOLVER), str(root)],
            capture_output=True,
            text=True,
            check=False,
        )
        if done.returncode:
            raise NoLauncherError(done.stderr.strip())
        path = os.path.join(done.stdout, "scripts", "queue-run.js")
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
    if LAUNCHER_HELD in os.environ or NO_WAIT in os.environ or not _is_script_run():
        return
    os.environ[NO_WAIT] = "1"
    try:
        launcher = _launcher()
    except NoLauncherError as exc:
        fail_open(exc, "the browser opens with no memory held for it")
        return
    words = [sys.executable, *sys.orig_argv[1:]]
    os.execvp("node", ["node", launcher, FLAG, "--", *words])
