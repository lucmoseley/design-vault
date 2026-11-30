OWNER_LINKS = (
    "_impl_obj",
    "_event",
    "_sync_base",
    "_parent",
    "_frame",
    "_browser_context",
    "_channel",
    "_object",
)


def owning_browser(obj, kind):
    seen = set()
    while obj is not None and not isinstance(obj, kind):
        seen.add(id(obj))
        obj = next(
            (
                link
                for a in OWNER_LINKS
                if (link := getattr(obj, a, None)) is not None and id(link) not in seen
            ),
            None,
        )
    return obj
