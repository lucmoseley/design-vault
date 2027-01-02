def page_boxes(page, wanted, *, border=False):
    devtools = page.context.new_cdp_session(page)
    try:
        return generated_boxes(devtools.send, wanted, border=border)
    finally:
        devtools.detach()


def generated_boxes(send, wanted, *, border=False):
    # #189
    from playwright.sync_api import Error as PlaywrightError

    out = []
    for expression, pseudo in wanted:
        try:
            element = send("Runtime.evaluate", {"expression": expression})
            node = send("DOM.describeNode", {"objectId": element["result"]["objectId"]})
            matching = [
                p
                for p in node["node"].get("pseudoElements", [])
                if p["pseudoType"] == pseudo
            ]
            quads = []
            if matching:
                of = {"backendNodeId": matching[0]["backendNodeId"]}
                quads = (
                    [send("DOM.getBoxModel", of)["model"]["border"]]
                    if border
                    else send("DOM.getContentQuads", of)["quads"]
                )
        except (PlaywrightError, KeyError):
            out.append(None)
            continue
        out.append(
            [[min(q[0::2]), min(q[1::2]), max(q[0::2]), max(q[1::2])] for q in quads]
        )
    return out
