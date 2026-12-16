import os
import tempfile
import unittest.mock


def browsers(case):
    slots = tempfile.TemporaryDirectory()
    case.addCleanup(slots.cleanup)
    meminfo = os.path.join(slots.name, "meminfo")
    with open(meminfo, "w") as info:
        info.write("MemAvailable: 1073741824 kB\n")
    env = unittest.mock.patch.dict(
        os.environ,
        {"DESIGN_VAULT_BROWSER_SLOTS": slots.name, "DESIGN_VAULT_MEMINFO": meminfo},
    )
    env.start()
    case.addCleanup(env.stop)
    return slots.name
