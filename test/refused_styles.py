import pathlib

# #939
POLICY = (
    '<meta http-equiv="Content-Security-Policy" content="style-src \'nonce-fixture\'">'
)


def refusing(fixture, folder):
    text = pathlib.Path(fixture).read_text(encoding="utf8")
    if "style=" in text or 'rel="stylesheet"' in text:
        raise ValueError(f"{fixture} has styles the policy would take off the page")
    at = text.index("<style")
    page = pathlib.Path(folder, pathlib.Path(fixture).name)
    page.write_text(
        text[:at] + POLICY + text[at:].replace("<style", '<style nonce="fixture"'),
        encoding="utf8",
    )
    return str(page)
