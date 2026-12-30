WINDOW_GAP_MS = 1000
WINDOW_SPAN_MS = 5000


def layout_shift(shifts):
    best, moved = 0.0, []
    total, names, start, last = 0.0, [], None, None
    for s in shifts:
        if (
            start is None
            or s["at"] - last >= WINDOW_GAP_MS
            or s["at"] - start >= WINDOW_SPAN_MS
        ):
            total, names, start = 0.0, [], s["at"]
        total, last = total + s["value"], s["at"]
        names += s["moved"]
        if total > best:
            best, moved = total, list(dict.fromkeys(names))
    return best, moved


def worst_shift(loads, presses):
    readings = sorted(layout_shift(s) for s in loads)
    return max([readings[len(readings) // 2], *map(layout_shift, presses)])
