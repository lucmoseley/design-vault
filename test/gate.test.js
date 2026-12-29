"use strict";
const assert = require("node:assert/strict");
const { runInProcess } = require("./core-run-in-process.js");
const path = require("node:path");
const { test } = require("node:test");

const ROOT = path.join(__dirname, "..");
const SCRIPT = path.join(ROOT, "plugin", "skills", "design-round", "scripts", "gate.js");
const FORM = path.join(ROOT, "plugin", "skills", "design-round", "scripts", "gate-form.js");
const { STORE: VAULT_GATE, RECORD_COUNT, storeRecords } = require("./rule-store.js");
const FIXTURES = path.join(__dirname, "fixtures", "gate");

const check = (...files) => {
  const r = runInProcess(SCRIPT, ["check", ...files.map((f) => (path.isAbsolute(f) ? f : path.join(FIXTURES, f)))]);
  return { status: r.status, out: r.stdout, err: r.stderr };
};

test("the vault's store of rule records passes", () => {
  const { status, out } = check(VAULT_GATE);
  assert.equal(status, 0, out);
  assert.match(out, /pass/);
});

test("a live record outside the pinned gate map that is not the builder's or the whole-page critic's fails, and so does a pinned record gone missing or moved to another answerer", () => {
  const records = storeRecords().filter((q) => q.fields.status.value === "live").map((q) => [q.id, q.fields["answered-by"].value]);
  const others = records.filter(([, a]) => !["script", "code", "look"].includes(a));
  assert.deepEqual(others.filter(([, a]) => !["builder", "whole-page"].includes(a)), []);
  assert.deepEqual(Object.fromEntries(records.filter((r) => !others.includes(r))), {
    "vault.curves-script": "script",
    "vault.curves-look": "look",
    "vault.contacts-code": "code",
    "vault.contacts-script": "script",
    "vault.contacts-seam": "script",
    "vault.contacts-look": "look",
    "vault.flow-script": "script",
    "vault.flow-code": "code",
    "vault.fall-script": "script",
    "vault.flow-look": "look",
    "vault.length-range": "code",
    "vault.length": "script",
    "vault.clip-loop": "script",
    "vault.drafts-kept": "script",
    "vault.end-frame": "script",
    "vault.render-size": "script",
    "vault.render-checkerboard": "script",
    "vault.logo-unchanged": "script",
    "vault.logo-ground-script": "script",
    "vault.baked-ui-look": "look",
    "vault.headline-plain-look": "look",
    "vault.reflow": "script",
    "vault.layout": "script",
    "vault.focal-crop": "script",
    "vault.one-site": "script",
    "vault.load": "script",
    "vault.affordance": "look",
    "vault.borrowing": "look",
    "vault.primary-action": "look",
    "vault.one-target": "script",
    "vault.high-stakes": "look",
    "vault.contrast": "script",
    "vault.control-edges": "script",
    "vault.target-size": "script",
    "vault.colour-script": "script",
    "vault.colour-look": "look",
    "vault.render-palette-look": "look",
    "vault.keyboard": "script",
    "vault.focus": "script",
    "vault.pause": "script",
    "vault.icon-optical-size": "script",
    "vault.proof": "code",
    "vault.consistent-help": "code",
    "vault.live-region-ready": "script",
    "vault.validation-timing": "script",
    "vault.on-input": "script",
    "vault.slider-direction": "script",
    "vault.media-alternatives": "code",
    "vault.content-image": "code",
    "vault.key-shortcuts": "script",
    "vault.hover-reveal": "script",
    "vault.hover-content": "script",
    "vault.native-scroll": "script",
    "vault.drag-release": "script",
    "vault.drag-release-spring-code": "code",
    "vault.dialog-default": "script",
    "vault.dialog-default-look": "look",
    "vault.menu-click": "script",
    "vault.submenu-close": "script",
    "vault.interruptions": "script",
    "vault.cookie-banner": "script",
    "vault.cookies-page": "code",
    "vault.figure-face": "script",
    "vault.font-features": "script",
    "vault.glyph-distinct": "script",
    "vault.small-caps": "script",
    "vault.type-axes": "script",
    "vault.ring-outline": "script",
    "vault.forced-colour-edges": "script",
    "vault.action-colour": "script",
    "vault.axis-properties": "script",
    "vault.border-shadow": "script",
    "vault.calm-colour-share": "script",
    "vault.caption-colours": "script",
    "vault.caret-shape": "script",
    "vault.dark-raise": "script",
    "vault.edit-wrap": "script",
    "vault.emphasis-cue": "script",
    "vault.emphasis-form": "script",
    "vault.face-count": "script",
    "vault.fallback-metrics": "script",
    "vault.font-smoothing": "script",
    "vault.font-stack": "script",
    "vault.heading-fill": "script",
    "vault.hyphen-char": "script",
    "vault.image-scaling": "script",
    "vault.kept-breaks": "look",
    "vault.kerning": "script",
    "vault.key-action": "script",
    "vault.pixel-image-kind": "look",
    "vault.rtl-sides": "script",
    "vault.ruby-position": "script",
    "vault.shadow-meaning": "look",
    "vault.skip-ink": "script",
    "vault.spacing-step": "script",
    "vault.spelling-mark": "script",
    "vault.surface-shadow": "script",
    "vault.table-print-header": "script",
    "vault.tag-shape": "script",
    "vault.text-stroke": "script",
    "vault.true-faces": "script",
    "vault.white-space": "script",
    "vault.border-width": "script",
    "vault.edge-alpha": "script",
    "vault.gradient-kind": "script",
    "vault.gradient-space": "script",
    "vault.image-edge": "script",
    "vault.justify-space": "script",
    "vault.measure-unit": "script",
    "vault.name-case": "script",
    "vault.joined-fills": "script",
    "vault.safe-centre": "script",
    "vault.visible-nav": "script",
    "vault.dash-glyphs": "script",
    "vault.emphasis-share": "script",
    "vault.fractions": "script",
    "vault.rtl-digit-order": "script",
    "vault.sentence-space": "script",
    "vault.week-hour": "script",
    "vault.space-plays": "script",
    "vault.pinch-anchor": "script",
    "vault.drag-tracking": "script",
    "vault.scroller-input": "script",
    "vault.action-on-dark": "script",
    "vault.disabled-look": "look",
    "vault.button-group-size": "script",
    "vault.button-icon-side": "script",
    "vault.button-icon": "look",
    "vault.help-button": "script",
    "vault.help-button-target": "look",
    "vault.bottom-safe-area": "script",
    "vault.button-group-stack": "script",
    "vault.destructive-action": "look",
    "vault.destructive-fill": "script",
    "vault.button-size": "script",
    "vault.button-place": "look",
    "vault.body-ink": "script",
    "vault.text-steps": "script",
    "vault.text-on-dark": "script",
    "vault.controls-on-photo": "script",
    "vault.dark-ground": "script",
    "vault.colour-pair": "script",
    "vault.image-fallback-colour": "script",
    "vault.color-scheme": "script",
    "vault.vibrating-edge": "look",
    "vault.imagery-colour": "look",
    "vault.contrast-ladder": "script",
    "vault.theme-contrast": "script",
    "vault.fill-text": "script",
    "vault.image-wash": "script",
    "vault.gradient-function": "look",
    "vault.gradient-place": "script",
    "vault.gradient-text": "script",
    "vault.offer-deadline": "look",
    "vault.offer-end-date": "script",
    "vault.landmarks": "script",
    "vault.landmark-elements": "script",
    "vault.table-use": "script",
    "vault.table-markup": "script",
    "vault.table-markup-look": "look",
    "vault.table-headers": "script",
    "vault.table-header-cells": "script",
    "vault.chart-contrast": "script",
    "vault.chart-carried": "look",
    "vault.zebra-rows": "look",
    "vault.zebra-tint": "script",
    "vault.card-alignment": "script",
    "vault.table-align": "script",
    "vault.table-width": "script",
    "vault.table-narrow": "script",
    "vault.table-narrow-form": "look",
    "vault.stacked-row-header": "script",
    "vault.card-media-stack": "script",
    "vault.missing-page": "script",
    "vault.badge-name": "script",
    "vault.progress-name": "script",
    "vault.progress-element-name": "script",
    "vault.status-no-focus": "script",
    "vault.badge-kind": "look",
    "vault.count-badge": "look",
    "vault.choice-control": "look",
    "vault.mixed-check": "script",
    "vault.auth-paste": "script",
    "vault.auth-paste-look": "look",
    "vault.field-paste": "script",
    "vault.password-empty": "script",
    "vault.control-font": "script",
    "vault.textarea-resize": "script",
    "vault.field-keyboard": "script",
    "vault.autocomplete": "script",
    "vault.enter-key": "script",
    "vault.enter-submits": "script",
    "vault.prefilled-repeat": "script",
    "vault.same-address": "script",
    "vault.redundant-entry": "look",
    "vault.keep-answers": "look",
    "vault.answers-kept": "script",
    "vault.form-help-link": "script",
    "vault.form-help": "look",
    "vault.paste-allowed": "script",
    "vault.sign-in": "look",
    "vault.time-limit": "script",
    "vault.time-limit-look": "look",
    "vault.one-thing-per-page": "look",
    "vault.questions-per-page": "script",
    "vault.question-heading": "script",
    "vault.error-summary-focus": "script",
    "vault.disabled-legibility": "look",
    "vault.disabled-dim": "script",
    "vault.icon-use": "look",
    "vault.current-icon": "script",
    "vault.icon-fill": "look",
    "vault.image-earns": "look",
    "vault.map-list": "look",
    "vault.icon-vector": "script",
    "vault.flat-art-vector": "code",
    "vault.favicon": "script",
    "vault.rtl-fixed-icons": "script",
    "vault.rtl-icons": "look",
    "vault.rtl-images": "script",
    "vault.rtl-image-order": "script",
    "vault.video-captions": "script",
    "vault.flash-limit": "script",
    "vault.background-image-role": "script",
    "vault.illustration-detail": "look",
    "vault.edge-over-image": "script",
    "vault.control-states": "script",
    "vault.toggle-state": "script",
    "vault.whole-target": "script",
    "vault.whole-target-look": "look",
    "vault.hover-reflow": "script",
    "vault.coarse-target": "script",
    "vault.drag-buttons": "script",
    "vault.drag-alternative": "look",
    "vault.slider-keys": "script",
    "vault.focus-visible": "script",
    "vault.scroller-focus": "script",
    "vault.roving-focus": "script",
    "vault.menu-focus": "script",
    "vault.carousel-focus": "script",
    "vault.on-focus": "script",
    "vault.motion-control": "script",
    "vault.motion-input": "look",
    "vault.touch-action": "script",
    "vault.editable-cue": "script",
    "vault.expanded-state": "script",
    "vault.act-on-release": "script",
    "vault.focus-colour": "look",
    "vault.focus-colour-kept": "script",
    "vault.visual-order": "script",
    "vault.false-floor": "script",
    "vault.content-width": "script",
    "vault.capped-centre": "script",
    "vault.alignment-lines": "script",
    "vault.alignment-lines-look": "look",
    "vault.alignment-break": "look",
    "vault.optical-alignment": "script",
    "vault.optical-icon": "look",
    "vault.panes-by-width": "script",
    "vault.pane-split": "look",
    "vault.content-columns": "script",
    "vault.side-pane": "script",
    "vault.stack-order": "look",
    "vault.component-swap": "look",
    "vault.row-wrap": "script",
    "vault.label-value-stack": "script",
    "vault.popover-sheet": "script",
    "vault.grid-ornament": "look",
    "vault.parallax": "script",
    "vault.carousel-timing": "script",
    "vault.motion-frequency": "script",
    "vault.motion-purpose": "look",
    "vault.motion-frequency-look": "look",
    "vault.slow-update": "script",
    "vault.exit-warning": "script",
    "vault.exit-warning-look": "look",
    "vault.nav-by-width": "script",
    "vault.carousel-use": "look",
    "vault.filter-bar": "look",
    "vault.filter-panel": "look",
    "vault.filter-drawer": "look",
    "vault.label-in-name": "script",
    "vault.flow-back": "script",
    "vault.once-only-back": "look",
    "vault.multiple-ways": "script",
    "vault.skip-link": "script",
    "vault.suggestions-announced": "script",
    "vault.nav-wide": "script",
    "vault.nav-strip": "script",
    "vault.breadcrumb-narrow": "script",
    "vault.tabs-narrow": "script",
    "vault.footer-narrow": "script",
    "vault.bar-overflow": "look",
    "vault.bar-fit": "script",
    "vault.grabber": "script",
    "vault.sheet-grabber": "look",
    "vault.dialog-name": "script",
    "vault.nav-order": "script",
    "vault.menu-ellipsis": "script",
    "vault.tag-fill": "script",
    "vault.inverse-surface": "script",
    "vault.inverse-surface-look": "look",
    "vault.radius-scale": "script",
    "vault.shadow-form": "script",
    "vault.surface-layers": "look",
    "vault.card-type": "look",
    "vault.card-treatment": "script",
    "vault.glass-dimming": "look",
    "vault.typed-rules": "script",
    "vault.forced-colours-edge": "script",
    "vault.border-style": "script",
    "vault.border-image": "script",
    "vault.heading-rule": "script",
    "vault.side-accent": "script",
    "vault.ground-step": "script",
    "vault.region-ground": "look",
    "vault.region-fill": "script",
    "vault.bar-ground": "script",
    "vault.footer-ground": "script",
    "vault.card-image-tint": "look",
    "vault.list-header-fill": "script",
    "vault.target-highlight": "script",
    "vault.price-ground": "script",
    "vault.logo-version": "script",
    "vault.logo-link-name": "script",
    "vault.logo-link-words": "script",
    "vault.native-html": "script",
    "vault.generated-content": "script",
    "vault.generated-content-look": "look",
    "vault.prose-quotes": "script",
    "vault.code-quotes": "script",
    "vault.prime-marks": "script",
    "vault.math-signs": "script",
    "vault.leading-zero": "script",
    "vault.locale-numbers": "script",
    "vault.heading-markup": "script",
    "vault.heading-markup-div": "script",
    "vault.list-markup": "script",
    "vault.lang-parts": "script",
    "vault.lang-parts-look": "look",
    "vault.typed-case": "script",
    "vault.visited-links": "script",
    "vault.sibling-emphasis": "look",
    "vault.list-marker": "script",
    "vault.text-align": "script",
    "vault.centred-text": "script",
    "vault.alignment-count": "script",
    "vault.text-columns": "script",
    "vault.side-indent": "script",
    "vault.text-case": "look",
    "vault.label-case": "script",
    "vault.badge-case": "script",
    "vault.hyphens-body": "script",
    "vault.hyphen-chars": "script",
    "vault.hyphen-lines": "script",
    "vault.soft-hyphens": "script",
    "vault.heading-hyphens": "script",
    "vault.text-wrap": "script",
    "vault.nonbreaking": "script",
    "vault.heading-space": "script",
    "vault.type-size": "script",
    "vault.type-floor": "script",
    "vault.type-weight": "script",
    "vault.type-leading": "script",
    "vault.type-tracking": "script",
    "vault.type-width": "look",
    "vault.prose-width": "script",
    "vault.code-size": "script",
    "vault.weight-count": "script",
    "vault.figures": "script",
    "vault.fluid-type": "script",
    "vault.glyph-coverage": "script",
    "vault.fluid-zoom": "script",
    "vault.leading-unitless": "script",
    "vault.text-spacing": "script",
    "vault.text-spacing-reveal": "look",
    "vault.emphasis-weight": "script",
    "vault.line-length": "script",
    "vault.table-text-narrow": "script",
    "vault.caps-extent": "script",
    "vault.text-style-count": "look",
    "vault.action-rung": "look",
    "vault.dark-palette": "script",
    "vault.more-contrast": "script",
    "vault.forced-marks": "script",
    "vault.yellow-accent": "look",
    "vault.text-accent": "look",
    "vault.text-colour-strength": "script",
    "vault.category-colour": "look",
    "vault.status-hue": "script",
    "vault.badge-colour": "look",
    "vault.switch-on": "script",
    "vault.native-accent": "script",
    "vault.icon-hue": "look",
    "vault.meter-colour": "look",
    "vault.nav-colours": "look",
    "vault.skeleton-colour": "script",
    "vault.selection-colour": "script",
    "vault.answers-reload": "script",
    "vault.icon-market": "look",
    "vault.rating-star": "look",
    "vault.icon-fill-dark": "look",
    "vault.card-over-image": "look",
    "vault.icon-size": "script",
    "vault.icon-text-scale": "script",
    "vault.icon-label-size": "script",
    "vault.icon-label-place": "script",
    "vault.avatar-gap": "script",
    "vault.icon-stroke": "script",
    "vault.icon-ends": "script",
    "vault.icon-detail": "look",
    "vault.icon-view": "look",
    "vault.icon-set": "look",
    "vault.icon-style": "look",
    "vault.icon-source": "look",
    "vault.icon-colour": "script",
    "vault.icon-gradient": "look",
    "vault.icon-level": "look",
    "vault.icon-tile": "look",
    "vault.icon-badge-align": "look",
    "vault.icon-prominence": "look",
    "vault.slider-wheel": "script",
    "vault.editable-shown": "look",
    "vault.header-footer-place": "look",
    "vault.fluid-width": "script",
    "vault.breakpoint-unit": "script",
    "vault.short-viewport": "script",
    "vault.orientation": "script",
    "vault.text-resize": "script",
    "vault.safe-area": "script",
    "vault.rtl-layout": "script",
    "vault.full-height": "script",
    "vault.spacing-by-width": "script",
    "vault.block-space": "script",
    "vault.column-baselines": "script",
    "vault.sibling-gap": "script",
    "vault.control-padding": "script",
    "vault.box-padding": "script",
    "vault.gutter-width": "script",
    "vault.side-margin": "script",
    "vault.grid-across-pages": "look",
    "vault.grid-coarseness": "look",
    "vault.column-span": "script",
    "vault.translated-column": "script",
    "vault.motion-base": "script",
    "vault.motion-not-alone": "look",
    "vault.flicker-contrast": "script",
    "vault.loop-end": "script",
    "vault.marquee": "look",
    "vault.entrance-visible": "script",
    "vault.local-nav-place": "look",
    "vault.tooltip-radius": "look",
    "vault.heading-outline": "script",
    "vault.one-h1": "script",
    "vault.heading-levels": "script",
    "vault.heading-length": "look",
    "vault.heading-numbering": "look",
    "vault.heading-indent": "script",
    "vault.link-text-unique": "script",
    "vault.link-hue": "look",
    "vault.link-red-green": "script",
    "vault.link-underline-weight": "script",
    "vault.link-underline-offset": "script",
    "vault.link-underline-colour": "script",
    "vault.link-span": "look",
    "vault.link-count": "script",
    "vault.new-tab-mark": "script",
    "vault.external-mark": "script",
    "vault.file-link": "script",
    "vault.related-links": "look",
    "vault.phone-link": "script",
    "vault.list-type": "look",
    "vault.marker-size": "script",
    "vault.marker-colour": "script",
    "vault.list-style-kept": "look",
    "vault.unstyled-list-role": "script",
    "vault.marker-outside": "script",
    "vault.list-indent": "script",
    "vault.list-item-space": "script",
    "vault.child-indent": "look",
    "vault.size-count": "script",
    "vault.heading-sizes": "script",
    "vault.display-step": "look",
    "vault.size-ceiling": "script",
    "vault.size-span": "script",
    "vault.font-unit": "script",
    "vault.root-size": "script",
    "vault.body-width-size": "script",
    "vault.heading-narrow": "script",
    "vault.same-body-size": "script",
    "vault.wordmark-legible": "look",
    "vault.font-preload": "script",
  });
});

test("each record gives its stage and names its script exactly where a script answers it, a script owed only on a staged record", () => {
  const records = storeRecords();
  assert.equal(records.length, RECORD_COUNT);
  for (const q of records) {
    const f = (name) => q.fields[name]?.value;
    assert.ok(["live", "staged"].includes(f("status")), q.id);
    assert.ok(["function", "role", "treatment", "value"].includes(f("stage")), q.id);
    assert.equal(Boolean(f("script")), f("answered-by") === "script", q.id);
    if (f("status") === "live") assert.notEqual(f("script"), "owed", q.id);
  }
});

test("a clean gate file passes: and- and or-joined conditions, a dated era, an id and a level yielded to, and none", () => {
  const { status, out } = check("clean.md");
  assert.equal(status, 0, out);
  assert.match(out, /^3 gate question\(s\) in 1 file\(s\) pass$/m);
});

const refusals = [
  ["missing-field.md", /:2: demo\.no-writes is missing its writes$/m],
  ["bad-answered-by.md", /:5: demo\.critic is answered by critic, not one of script, code, look, whole-page, builder$/m],
  ["bad-era.md", /:9: demo\.era has an era that is neither `timeless` nor `dated <YYYY-MM-DD>`: E \(2026\)$/m],
  ["bad-date.md", /:9: demo\.date has an era .*: dated 2026-02-30$/m],
  ["duplicate-id.md", /:12: demo\.twice is already the id of a question at .*duplicate-id\.md:2$/m],
  ["unresolved-yields-to.md", /:7: demo\.yields yields to demo\.absent, which is no question id/m],
  ["bad-level.md", /:7: demo\.level yields to level 7, which is no question id in the files given and no precedence level \(level 1 to level 6\)$/m],
  ["bad-applies-when.md", /:3: demo\.still names an asset condition outside the vocabulary: still-image /m],
  ["wrong-owner.md", /:2: other\.owner is not prefixed by its owner, `demo\.`$/m],
  ["no-strength.md", /:8: demo\.source gives its source no `; strength: `$/m],
  ["stray-line.md", /:11: demo\.prose holds a line that is not a `- <field>: <value>` field$/m],
  ["repeated-field.md", /:11: demo\.twice-field gives writes twice$/m],
  ["unknown-field.md", /:11: demo\.extra has a field the form does not: id /m],
  ["mixed-joiners.md", /:3: demo\.mixed joins its asset condition with both `and` and `or`/m],
  ["no-part-condition.md", /:3: demo\.no-part gives no part condition/m],
  ["no-question.md", /:1: holds no gate question/m],
  ["record-missing-stage.md", /:1: vault\.no-stage is a vault rule record missing its stage$/m],
  ["record-no-script.md", /:1: vault\.no-script is answered by script but names no script/m],
  ["record-bad-stage.md", /:10: vault\.bad-stage has a stage that is not one of function, role, treatment, value: polish$/m],
  ["record-bad-status.md", /:14: vault\.bad-status has a status that is not one of live, staged: draft$/m],
  ["record-owed-look.md", /:15: vault\.owed-look gives `script: owed` but is answered by look: only a record answered by script names one$/m],
  ["record-no-target.md", /:1: vault\.no-target is loaded by the builder \(stage function\) but gives no target$/m],
  ["record-builder-no-target.md", /:1: vault\.builder-no-target is loaded by the builder \(answered by builder\) but gives no target$/m],
  ["record-inputs-alone.md", /:12: vault\.inputs-alone gives inputs with no output/m],
  ["record-output-named.md", /:3: vault\.output-named names `output` in its question but gives none$/m],
  ["record-bad-ledger.md", /:13: vault\.bad-ledger names a ledger entry that is no row key \(or `none`\): forms$/m],
  ["project-stage-no-target.md", /:1: demo\.staged is loaded by the builder \(stage role\) but gives no target$/m],
  ["record-unread-target.md", /:14: vault\.unread-target gives a target no reader prints \(stage value, answered by script\): only a record at function, role, treatment, or answered by builder, gives one$/m],
  ["project-unread-target.md", /:10: demo\.unread gives a target no reader prints \(no stage, answered by look\): only a record at function, role, treatment, or answered by builder, gives one$/m],
];
for (const [fixture, why] of refusals) {
  test(`check refuses ${fixture} with exit 1, naming the line and the fault, and nothing else (#157, #265)`, () => {
    const { status, out } = check(fixture);
    assert.equal(status, 1, out);
    assert.match(out, why);
    assert.equal(out.trim().split("\n").length, 1, out);
  });
}

test("clean rule records pass: every answerer and stage, a staged record, a script owed, and inputs with their output", () => {
  const { status, out } = check("record-clean.md");
  assert.equal(status, 0, out);
  assert.match(out, /^5 gate question\(s\) in 1 file\(s\) pass$/m);
});

test("a project's questions with the eight fields alone pass beside the store, the client-fit template's among them", () => {
  const template = path.join(ROOT, "plugin", "skills", "design-project", "references", "fit-gate.md");
  const { status, out } = check("clean.md", template, VAULT_GATE);
  assert.equal(status, 0, out);
});

test("each of the six precedence levels resolves, and level 0 does not", () => {
  const { checkGates } = require(FORM);
  const text = require("node:fs").readFileSync(path.join(FIXTURES, "bad-level.md"), "utf8");
  for (let n = 0; n <= 7; n++) {
    const { faults } = checkGates([{ file: "g.md", text: text.replace("level 7", `level ${n}`) }]);
    assert.equal(faults.length, n >= 1 && n <= 6 ? 0 : 1, `level ${n}`);
  }
});

test("a project gate yielding to a vault question passes beside the vault gate, and is refused alone", () => {
  assert.equal(check("yields-to-vault.md", VAULT_GATE).status, 0);
  const alone = check("yields-to-vault.md");
  assert.equal(alone.status, 1);
  assert.match(alone.out, /yields to vault\.layout, which is no question id in the files given/);
});

test("a fault in a later file given is refused too", () => {
  const { status, out } = check(VAULT_GATE, "missing-field.md");
  assert.equal(status, 1);
  assert.match(out, /missing-field\.md:2: demo\.no-writes is missing its writes/);
});

test("an id one file repeats from another is refused", () => {
  const { status, out } = check("clean.md", "clean.md");
  assert.equal(status, 1);
  assert.match(out, /demo\.cta-script is already the id of a question at .*clean\.md:7/);
});

test("bad usage and an unreadable file exit 2, saying why on stderr", () => {
  for (const args of [[], ["lint", path.join(FIXTURES, "clean.md")]]) {
    const r = runInProcess(SCRIPT, args);
    assert.equal(r.status, 2);
    assert.match(r.stderr, /^usage: node gate\.js check /);
  }
  const absent = check("absent.md");
  assert.equal(absent.status, 2);
  assert.match(absent.err, /absent\.md: ENOENT/);
  const fs = require("node:fs");
  const bare = fs.mkdtempSync(path.join(require("node:os").tmpdir(), "gate-empty-"));
  try {
    const empty = check(bare);
    assert.equal(empty.status, 2);
    assert.match(empty.err, /gate-empty-\w+: a directory holding no \.md gate file/);
  } finally {
    fs.rmSync(bare, { recursive: true, force: true });
  }
});

test("gate-form's asset classes and facts are the terms rules.md and design-round's SKILL.md give their readers (#556)", () => {
  const fs = require("node:fs");
  const { ASSET_CLASSES, ASSET_FACTS } = require(FORM);
  const read = (file) => fs.readFileSync(path.join(ROOT, file), "utf8");
  const terms = (span) => [...span.matchAll(/`([\w-]+)`/g)].map((m) => m[1]);
  const rule = read("plugin/skills/design-critique/rules.md").match(/each one of: (.*?) \(the asset's class\); (.*?) \(facts the round declares/);
  assert.deepEqual([terms(rule[1]), terms(rule[2])], [ASSET_CLASSES, ASSET_FACTS]);
  const skill = read("plugin/skills/design-round/SKILL.md").match(/^- `asset` is the brief's asset class, as gate\.js names it \((.*?)\)\.$/m);
  assert.deepEqual(terms(skill[1]), ASSET_CLASSES);
});
