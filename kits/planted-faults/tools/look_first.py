import re

HEADING = "The look"
LIST = re.compile(rf"^#+ {HEADING}[ \t]*$(?:\n(?!#).*)*?\n- \S", re.MULTILINE)


def blocks(events):
    for event in events:
        content = (event.get("message") or {}).get("content")
        if event.get("type") in ("assistant", "user") and isinstance(content, list):
            yield from content


def order_breaches(events, folder):
    folder = folder.resolve()
    look = {folder / "brief.md", *(folder / "shots").iterdir()}
    asked, shown, early = {}, set(), []
    for block in blocks(events):
        kind = block["type"]
        if kind == "text" and LIST.search(block["text"]):
            unseen = sorted(p.name for p in look - shown)
            return early + [f"wrote its list before seeing {n}" for n in unseen]
        if kind == "tool_use":
            given = block["input"]
            path = folder / given.get("file_path", given.get("path", ""))
            asked[block["id"]] = path.resolve()
            if block["name"] == "Grep" or (
                block["name"] == "Read" and asked[block["id"]] not in look
            ):
                early.append(f"opened {path.name} before writing its list")
        elif kind == "tool_result" and not block.get("is_error"):
            shown.add(asked.get(block["tool_use_id"]))
    return ["never wrote its list"]
