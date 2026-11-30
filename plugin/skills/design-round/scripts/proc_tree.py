import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from fail_open import expected  # noqa: E402


def descendants(pid):
    found, todo = [], [pid]
    while todo:
        parent = todo.pop()
        try:
            tasks = os.listdir(f"/proc/{parent}/task")
        except FileNotFoundError as exc:  # #432
            expected(exc, "no children")
            continue
        for task in tasks:
            try:
                with open(f"/proc/{parent}/task/{task}/children") as f:
                    kids = [int(k) for k in f.read().split()]
            except (FileNotFoundError, ProcessLookupError) as exc:  # #432
                expected(exc, "no children")
                continue
            found += kids
            todo += kids
    return found


def process_args(pid):
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            return f.read().decode(errors="replace").replace("\0", " ").split()
    except (FileNotFoundError, ProcessLookupError) as exc:  # #432
        expected(exc, "no command line")
        return []


def parent_pid(pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            # comm may hold spaces: https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html
            return int(f.read().rsplit(")", 1)[1].split()[1])
    except (FileNotFoundError, ProcessLookupError) as exc:  # #464
        expected(exc, "no parent")
        return None


def browser_pids(pids):
    found = [
        pid
        for pid in pids
        if "--remote-debugging-pipe" in (args := process_args(pid))
        and not any(a.startswith("--type=") for a in args)
    ]
    # #662
    return [pid for pid in found if parent_pid(pid) not in found]


def browsers_under(pid):
    return browser_pids(descendants(pid))


def driver_pid(browser):
    parent = parent_pid(browser)
    if parent is None:
        return None
    return parent if "run-driver" in process_args(parent) else None
