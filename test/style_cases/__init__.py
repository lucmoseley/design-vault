import importlib
import pkgutil


def case(want, body, css="", **run):
    return {"want": want, "body": body, "css": css, **run}


def load():
    cases = {}
    for module in pkgutil.iter_modules(__path__):
        found = importlib.import_module(f"{__name__}.{module.name}").CASES
        for rid, own in found.items():
            cases.setdefault(rid, []).extend(own)
    return cases
