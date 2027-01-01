import importlib
import pkgutil
import re


def case(want, body, css="", *, title="", **run):
    return {"want": want, "title": title, "body": body, "css": css, **run}


def method_name(rid, title):
    return "test_" + re.sub(r"\W+", "_", f"{rid} {title}").rstrip("_")


def refuse_bad_titles(cases):
    taken = {}
    for rid, own in cases.items():
        for each in own:
            title = each["title"]
            if not title.strip():
                raise ValueError(f"a case of {rid} has no title: {each['body']!r}")
            other = taken.setdefault(method_name(rid, title), each)
            if other is not each:
                raise ValueError(
                    f"{rid} titled {title!r} names the same test as {other['title']!r}"
                )


def load():
    cases = {}
    for module in pkgutil.iter_modules(__path__):
        found = importlib.import_module(f"{__name__}.{module.name}").CASES
        for rid, own in found.items():
            cases.setdefault(rid, []).extend(own)
    refuse_bad_titles(cases)
    return cases
