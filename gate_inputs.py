import shutil
import subprocess
import sys

from critic_round import VAULT, RefusedError, read

SCRIPTS = VAULT / "plugin/skills/design-round/scripts"
RULES = "project-rules.md"
IMAGES = "shots/*"
FACTS = "facts/"
MARKUP = "facts/markup.txt"
STATES = "facts/states-*.png"
MOTION = "motion/sheet-*.png"
NEEDS = {
    "vault.affordance": ("parts/key.txt", "parts/key-*.png"),
    "vault.alignment-lines-look": (MARKUP,),
    "vault.auth-paste-look": (MARKUP,),
    "vault.chart-carried": ("exempt.txt",),
    "vault.choice-control": (MARKUP,),
    "vault.contacts-look": ("look/contacts*/sheet-*.png",),
    "vault.curves-look": ("look/b*/sheet-*.png",),
    "vault.dialog-default-look": (MARKUP,),
    "vault.disabled-legibility": (MARKUP,),
    "vault.disabled-look": (MARKUP, STATES),
    "vault.drafts-kept": ("look/settled/*.png",),
    "vault.drag-alternative": (MARKUP,),
    "vault.end-frame": ("look/settled/end-*.png", "look/settled/asset-*.png"),
    "vault.exit-warning-look": (MARKUP,),
    "vault.flow-look": (MOTION,),
    "vault.focus-colour": (MARKUP, STATES),
    "vault.form-help": (MARKUP,),
    "vault.generated-content-look": (MARKUP,),
    "vault.help-button-target": (MARKUP,),
    "vault.icon-use": (MARKUP,),
    "vault.keep-answers": (MARKUP,),
    "vault.kept-breaks": (MARKUP,),
    "vault.lang-parts-look": (MARKUP,),
    "vault.motion-frequency-look": (MOTION,),
    "vault.motion-input": (MARKUP,),
    "vault.motion-purpose": (MOTION,),
    "vault.offer-deadline": (MARKUP,),
    "vault.once-only-back": (MARKUP,),
    "vault.one-thing-per-page": (MARKUP,),
    "vault.pixel-image-kind": (MARKUP, "parts-declared.json"),
    "vault.redundant-entry": (MARKUP,),
    "vault.shadow-meaning": (MARKUP,),
    "vault.sheet-grabber": (MARKUP,),
    "vault.sign-in": (MARKUP,),
    "vault.stack-order": (MARKUP,),
    "vault.table-markup-look": (MARKUP,),
    "vault.text-spacing-reveal": ("hidden-text.txt",),
    "vault.text-style-count": (MARKUP, RULES),
    "vault.time-limit-look": (MARKUP,),
    "vault.whole-target-look": (MARKUP, STATES),
}
CARD_SETS = frozenset(
    {"vault.grid-ornament", "vault.sibling-emphasis", "vault.text-case"}
)
IMAGES_ALONE = frozenset(
    f"vault.{name}"
    for name in (
        "alignment-break",
        "badge-kind",
        "baked-ui-look",
        "bar-overflow",
        "borrowing",
        "button-icon",
        "button-place",
        "card-image-tint",
        "card-type",
        "carousel-use",
        "colour-look",
        "component-swap",
        "count-badge",
        "destructive-action",
        "filter-bar",
        "filter-drawer",
        "filter-panel",
        "glass-dimming",
        "gradient-function",
        "headline-plain-look",
        "high-stakes",
        "icon-fill",
        "illustration-detail",
        "image-earns",
        "imagery-colour",
        "inverse-surface-look",
        "map-list",
        "optical-icon",
        "pane-split",
        "primary-action",
        "region-ground",
        "render-palette-look",
        "rtl-icons",
        "surface-layers",
        "table-narrow-form",
        "type-width",
        "vibrating-edge",
        "zebra-rows",
    )
)
BY_HAND_WHERE_COUNTED = {
    "vault.auth-paste-look": "passwords",
    "vault.dialog-default-look": "dialogs",
    "vault.form-help": "forms",
    "vault.keep-answers": "forms",
    "vault.motion-input": "motion_input",
    "vault.offer-deadline": "deadlines",
    "vault.once-only-back": "forms",
    "vault.one-thing-per-page": "forms",
    "vault.redundant-entry": "forms",
    "vault.sign-in": "passwords",
    "vault.time-limit-look": "limits",
}


def needs_of(q):
    if q in NEEDS:
        return NEEDS[q]
    if q in IMAGES_ALONE | CARD_SETS:
        return ()
    return None if q.startswith("vault.") else (RULES,)


def make_facts(folder, name, page, end):
    out = folder / name / f"facts{end}"
    shutil.rmtree(out, ignore_errors=True)
    at = page if "://" in page else str(folder / page)
    cmd = [sys.executable, SCRIPTS / "critic-facts.py", at, "--out", out]
    made = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if made.returncode:
        raise RefusedError(
            f"{name}: critic-facts.py exited {made.returncode}: {(made.stderr or made.stdout).strip()}"
        )
    return read(out / "facts.json")["counts"]
