import os
import tempfile
import unittest.mock


def browsers(case):
    slots = tempfile.TemporaryDirectory()
    case.addCleanup(slots.cleanup)
    meminfo = os.path.join(slots.name, "meminfo")
    with open(meminfo, "w") as info:
        info.write("MemAvailable: 1073741824 kB\n")
    group = os.path.join(slots.name, "cgroup")
    with open(group, "w") as own:
        own.write("0::/sweep\n")
    os.makedirs(os.path.join(slots.name, "groups", "sweep"))
    env = unittest.mock.patch.dict(
        os.environ,
        {
            "DESIGN_VAULT_BROWSER_SLOTS": slots.name,
            "DESIGN_VAULT_MEMINFO": meminfo,
            "DESIGN_VAULT_CGROUP": group,
            "DESIGN_VAULT_CGROUP_ROOT": os.path.join(slots.name, "groups"),
        },
    )
    env.start()
    case.addCleanup(env.stop)
    return slots.name
