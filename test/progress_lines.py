import re


def ticks(said, name):
    return [
        re.sub(r", \d+ s$", "", line)
        for line in said.splitlines()
        if re.fullmatch(rf"{name}: (\w+ \d+/\d+, )+\d+ s", line)
    ]


def counted(n):
    return [f"{i}/{n}" for i in range(1, n + 1)]


def runs(said, name):
    out = []
    for line in ticks(said, name):
        unit, count = line.removeprefix(f"{name}: ").split(" ", 1)
        if out and out[-1][0] == unit:
            out[-1][1].append(count)
        else:
            out.append((unit, [count]))
    return out
