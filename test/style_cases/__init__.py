"""check-style.table's cases: one module per group of records, each a CASES
dict of record id to cases. check-style.test.py runs them and holds each
record to the outcomes its cases name, read from the data alone."""

import importlib
import pkgutil


def case(want, body, css="", **run):
    """One page and the answer its record gives: pass, fail, no match or
    unjudged. `run` takes parts, headers, widths and brief."""
    return {"want": want, "body": body, "css": css, **run}


def load():
    cases = {}
    for module in pkgutil.iter_modules(__path__):
        found = importlib.import_module(f"{__name__}.{module.name}").CASES
        for rid, own in found.items():
            cases.setdefault(rid, []).extend(own)
    return cases
