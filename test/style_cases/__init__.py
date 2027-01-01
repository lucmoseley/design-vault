import importlib
import pkgutil
import re


def case(want, body, css="", *, title="", **run):
    return {"want": want, "title": title, "body": body, "css": css, **run}


def name(rid, title):
    return "test_" + re.sub(r"\W+", "_", f"{rid} {title}")


def refuse_untitled(cases):
    taken = set()
    for rid, own in cases.items():
        for each in own:
            title = each["title"]
            if not title.strip():
                raise ValueError(f"a case of {rid} has no title: {each['body']!r}")
            if name(rid, title) in taken:
                raise ValueError(f"{rid} has two cases titled {title!r}")
            taken.add(name(rid, title))


def load():
    cases = {}
    for module in pkgutil.iter_modules(__path__):
        found = importlib.import_module(f"{__name__}.{module.name}").CASES
        for rid, own in found.items():
            cases.setdefault(rid, []).extend(own)
    refuse_untitled(cases)
    return cases
