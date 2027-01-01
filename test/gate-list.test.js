"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { runInProcess } = require("./core-run-in-process.js");
const path = require("node:path");
const { test } = require("node:test");
const { buildKeptRule, gateScratch } = require("./gate-files.js");

const ROOT = path.join(__dirname, "..");
const SCRIPT = path.join(ROOT, "plugin", "skills", "design-round", "scripts", "gate.js");
const FORM = path.join(ROOT, "plugin", "skills", "design-round", "scripts", "gate-form.js");
const VAULT_GATE = path.join(ROOT, "plugin", "skills", "design-critique", "rules");
const FIXTURES = path.join(__dirname, "fixtures", "gate");
const FIXTURE_GATES = [path.join(FIXTURES, "list-vault.md"), path.join(FIXTURES, "list-project.md")];

const list = (args, files = [VAULT_GATE]) => {
  const r = runInProcess(SCRIPT, ["list", ...args, ...files]);
  return { status: r.status, out: r.stdout, err: r.stderr };
};
const ids = (out) => [...out.matchAll(/^\d+\. (\S+?)(?: \(\w+\))?:/gm)].map((m) => m[1]);
const clashLines = (out) => out.slice(out.indexOf("Clashes, for the reveal or the look request:")).split("\n").filter((l) => l.startsWith("- "));
const clash = (lines, a, b) => {
  const found = lines.filter((l) => l.includes(` ${a} `) && l.includes(` ${b} `)).map((l) => l.replace(/\d+\. /g, "N. "));
  assert.equal(found.length, 1, `${a} with ${b}:\n${lines.join("\n")}`);
  return found[0];
};
const fixtureClashes = () => clashLines(list(["--asset", "web-surface"], FIXTURE_GATES).out);

const BRAND_MOTION_ONLY = ["vault.flow-script", "vault.flow-code", "vault.fall-script", "vault.length-range", "vault.length", "vault.end-frame"];

test("list keeps the motion questions only for an asset with brand motion, not for interface motion alone (#158, #183)", () => {
  const still = list(["--asset", "web-surface"]);
  assert.equal(still.status, 0, still.out + still.err);
  for (const id of BRAND_MOTION_ONLY) assert.ok(!ids(still.out).includes(id), `${id} in a still asset's list`);
  const interfaceOnly = list(["--asset", "web-surface", "--fact", "has-motion"]);
  assert.equal(interfaceOnly.status, 0, interfaceOnly.out + interfaceOnly.err);
  for (const id of BRAND_MOTION_ONLY) assert.ok(!ids(interfaceOnly.out).includes(id), `${id} in an interface-motion asset's list`);
  const brand = list(["--asset", "web-surface", "--fact", "has-motion", "--fact", "has-brand-motion"]);
  assert.equal(brand.status, 0, brand.out + brand.err);
  for (const id of BRAND_MOTION_ONLY) assert.ok(ids(brand.out).includes(id), `${id} missing from a brand-motion asset's list`);
});

test("list keeps the clip-loop question for a motion asset alone, not a page's brand motion (#336)", () => {
  const page = list(["--asset", "web-surface", "--fact", "has-motion", "--fact", "has-brand-motion"]);
  assert.ok(!ids(page.out).includes("vault.clip-loop"), "vault.clip-loop in a web surface's list");
  const clip = list(["--asset", "motion", "--fact", "has-motion", "--fact", "has-brand-motion"]);
  assert.equal(clip.status, 0, clip.out + clip.err);
  assert.ok(ids(clip.out).includes("vault.clip-loop"), "vault.clip-loop missing from a motion asset's list");
});

test("list drops the page questions for brand art and keeps them for a web surface, the first screen's only with a call to action", () => {
  assert.ok(!ids(list(["--asset", "brand-art"]).out).includes("vault.reflow"));
  assert.ok(ids(list(["--asset", "web-surface"]).out).includes("vault.reflow"));
  assert.ok(!ids(list(["--asset", "web-surface"]).out).includes("vault.layout"));
  assert.ok(ids(list(["--asset", "web-surface", "--fact", "has-cta"]).out).includes("vault.layout"));
});

test("list keeps the focal box's crop question for brand art and a web surface alone (#334)", () => {
  const { ASSET_CLASSES } = require(FORM);
  const holding = ASSET_CLASSES.filter((asset) => ids(list(["--asset", asset]).out).includes("vault.focal-crop"));
  assert.deepEqual(holding.sort(), ["brand-art", "web-surface"]);
});

test("list matches an and-joined condition only when every term holds, and an or-joined one when any does", () => {
  const listed = (...args) => ids(list(args, FIXTURE_GATES).out);
  assert.ok(!listed("--asset", "web-surface").includes("vault.cta-look"));
  assert.ok(listed("--asset", "web-surface", "--fact", "has-cta").includes("vault.cta-look"));
  assert.ok(!listed("--asset", "print").includes("vault.mark"));
  assert.ok(listed("--asset", "brand-art").includes("vault.mark"));
  assert.ok(listed("--asset", "print", "--fact", "has-traced-mark").includes("vault.mark"));
  assert.ok(listed("--asset", "web-surface", "--fact", "has-payment-control").includes("demo.pay"));
});

test("list numbers the look questions first, then the script and code ones, each in file order", () => {
  const { out } = list(["--asset", "web-surface", "--fact", "has-cta"], FIXTURE_GATES);
  assert.deepEqual(ids(out), [
    "vault.spacing", "vault.cta-look", "demo.contrast", "demo.tone-a", "demo.tone-b",
    "vault.contrast", "vault.target", "vault.law-grid", "vault.house-grid", "vault.house-grid-b", "vault.ranked", "vault.motto", "vault.filters", "vault.law-filters", "vault.labels", "vault.filters-house", "vault.sort",
    "demo.spacing", "demo.voice-a", "demo.voice-b", "demo.target", "demo.focus-a", "demo.focus-b", "demo.caption", "demo.unread", "demo.six", "demo.filters", "demo.labels", "demo.sort", "demo.law-sort",
  ]);
  assert.match(out, /^1\. vault\.spacing: Does vault\.spacing hold\?\n {3}Applies to: every gap$/m);
  assert.match(out, /^6\. vault\.contrast \(script\): /m);
  assert.match(out, /^21\. demo\.target \(code\): /m);
  const look = out.slice(out.indexOf("Look questions"), out.indexOf("Script and code questions"));
  assert.deepEqual(ids(look), ids(out).slice(0, 5));
});

test("a part condition is printed whole, a `; ` inside it included", () => {
  assert.match(list(["--asset", "web-surface"], FIXTURE_GATES).out, /demo\.caption \(code\): Does demo\.caption hold\?\n {3}Applies to: the hero; and its caption$/m);
});

test("--look prints the look questions alone, numbered as in the whole list", () => {
  const args = ["--asset", "web-surface", "--fact", "has-cta"];
  const whole = list(args, FIXTURE_GATES).out;
  const { status, out } = list(["--look", ...args], FIXTURE_GATES);
  assert.equal(status, 0, out);
  assert.equal(out, `${whole.slice(0, whole.indexOf("\n\nScript and code questions")).replace(/30 question/, "5 question")}\n`);
  assert.doesNotMatch(out, /Script and code|Clashes|vault\.contrast/);
});

test("two calls on the same inputs give the same list, numbering included", () => {
  const args = ["--asset", "web-surface", "--fact", "has-cta", "--fact", "has-motion"];
  const first = list(args, [VAULT_GATE, path.join(FIXTURES, "list-project.md")]);
  assert.equal(first.status, 0, first.out + first.err);
  assert.equal(list(args, [VAULT_GATE, path.join(FIXTURES, "list-project.md")]).out, first.out);
});

test("a vault question that is not law or WCAG gives way to the project's", () => {
  assert.equal(clash(fixtureClashes(), "vault.spacing", "demo.spacing"),
    "- Settled by precedence (within one step, the project beats every vault question but law and WCAG, and domain evidence only on evidence of its own): N. vault.spacing and N. demo.spacing both write spacing and neither yields to the other; demo.spacing stands.");
});

test("a project question that departs from a vault question on domain evidence goes to the founder, unless the vault's gives way or the project's rests on evidence too", () => {
  const lines = fixtureClashes();
  assert.equal(clash(lines, "vault.filters", "demo.filters"),
    "- For the founder (the project's rule departs from domain evidence, and stands only on evidence of its own or a recorded answer that keeps it): N. vault.filters and N. demo.filters both write filters and neither yields to the other.");
  assert.ok(!lines.some((l) => l.includes("labels")), lines.join("\n"));
  for (const other of ["vault.filters", "demo.filters"]) {
    assert.match(clash(lines, other, "vault.law-filters"), /^- Settled by precedence \(within one step, law and WCAG beat every other rule\): .*; vault\.law-filters stands\.$/);
  }
  assert.match(clash(lines, "vault.sort", "demo.sort"), /^- Settled by precedence \(within one step, the project beats .*\): .*; demo\.sort stands\.$/);
  assert.match(clash(lines, "vault.sort", "demo.law-sort"), /^- Settled by precedence \(within one step, law and WCAG beat every other rule\): .*; demo\.law-sort stands\.$/);
});

const buildKeptGates = (strength, stage = "") => {
  const project = fs.readFileSync(path.join(__dirname, "fixtures", "gate", "list-project.md"), "utf8");
  const text = project.replace(/(### demo\.filters\n[\s\S]*?; strength: )client brief\n/, (_, before) => `${before}${strength}\n${stage}`);
  assert.notEqual(text, project);
  return [FIXTURE_GATES[0], gateScratch("gate-kept-").writeText("list-project.md", text)];
};
const KEPT = "kept against vault.filters, the client 2027-01-01";

test("a project question kept against a vault question stands against it, in the same step or a later one (#1006)", () => {
  for (const stage of ["", "- stage: value\n"]) {
    const { status, out, err } = list(["--asset", "web-surface"], buildKeptGates(KEPT, stage));
    assert.equal(status, 0, err);
    assert.match(clash(clashLines(out), "vault.filters", "demo.filters"), /^- Settled by precedence \(a recorded answer keeps the project's rule\): .*; demo\.filters stands\.$/, stage);
  }
});

test("a clash with domain evidence prints that evidence for the founder (#1006)", () => {
  const { status, out, err } = list(["--asset", "web-surface"], FIXTURE_GATES);
  assert.equal(status, 0, err);
  assert.match(out, /^- For the founder .*vault\.filters and .*demo\.filters .*\n {2}The evidence: a made-up rule; strength: domain evidence, a made-up study$/m);
});

test("check refuses a kept answer that list could not read as written (#1006)", () => {
  const check = (strength) => runInProcess(SCRIPT, ["check", ...buildKeptGates(strength)]);
  assert.equal(check(KEPT).status, 0, check(KEPT).stdout);
  for (const strength of [
    "kept against vault.filters",
    "kept against vault.filters, the client",
    "kept against vault.filters, the client 2027-99-99",
    "kept against vault.filters, asked the founder, no answer by 2027-01-01",
    "Kept against vault.filters, the client 2027-01-01",
    "kept against vault.filters, the client 2027-01-01.",
    "client brief; kept against vault.filters, the client 2027-01-01",
    "client brief; strength: kept against vault.filters, the client 2027-01-01",
  ]) {
    const r = check(strength);
    assert.equal(r.status, 1, strength);
    assert.match(r.stdout, /demo\.filters has a `kept against` strength that is not exactly/, strength);
  }
  for (const [id, fault] of [
    ["vault.filter", /is no vault question in the files given/],
    ["demo.labels", /is no vault question in the files given/],
    ["vault.spacing", /vault\.spacing, which writes spacing, not filters, so the two never clash/],
    ["vault.law-filters", /vault\.law-filters, which rests on law or WCAG, so no answer overrules it/],
  ]) {
    const r = check(`kept against ${id}, the client 2027-01-01`);
    assert.equal(r.status, 1, id);
    assert.match(r.stdout, fault);
  }
});

test("check reads a source that says a rule was kept against something as prose (#1006)", () => {
  const [vault] = FIXTURE_GATES;
  const project = buildKeptRule({ id: "filters", writes: "filters", against: "vault.filters" }).replace(/- source: .*/, "- source: a rule the client kept against the agency's advice; strength: client brief");
  const r = runInProcess(SCRIPT, ["check", vault, gateScratch("gate-prose-").writeText("project.md", project)]);
  assert.equal(r.status, 0, r.stdout);
});

const buildVaultRule = ({ id, answeredBy, yieldsTo = "level 1", script = "" }) =>
  `### vault.${id}\n- applies-when: any; the page\n- question: Does vault.${id} hold?\n- answered-by: ${answeredBy}\n- writes: ${id}\n- yields-to: ${yieldsTo}\n- source: a made-up rule; strength: domain evidence, a made-up study\n- era: timeless\n- owner: vault\n- stage: function\n- target: Build to vault.${id}.\n- reasons: made-up.md\n- ledger: none\n- status: live\n${script}`;
const buildPair = (vault, project) => {
  const { writeText } = gateScratch("gate-pair-");
  return [writeText("vault.md", vault), writeText("project.md", project)];
};
const listPair = (pair, ...args) => {
  const { status, out, err } = list(["--asset", "web-surface", ...args], pair);
  assert.equal(status, 0, out + err);
  return out;
};

test("a clash on a whole-page question, the vault's or the project's, reaches the founder until an answer is kept (#1006)", () => {
  for (const [vaultBy, projectBy] of [["whole-page", "code"], ["code", "whole-page"], ["whole-page", "whole-page"]]) {
    const vault = buildVaultRule({ id: "menu", answeredBy: vaultBy });
    const kept = buildKeptRule({ id: "menu", writes: "menu", against: "vault.menu", answeredBy: projectBy });
    const unanswered = kept.replace(/strength: .*/, "strength: client brief");
    const asked = listPair(buildPair(vault, unanswered));
    assert.match(clash(clashLines(asked), "vault.menu", "demo.menu"), /^- For the founder \(the project's rule departs from domain evidence/);
    assert.match(asked, /\n {2}The evidence: a made-up rule/);
    assert.match(clash(clashLines(listPair(buildPair(vault, kept))), "vault.menu", "demo.menu"), /^- Settled by precedence \(a recorded answer.*; demo\.menu stands\.$/);
  }
});

test("a kept answer stands whichever question's yields-to names the other (#1006)", () => {
  for (const [vaultYields, projectYields] of [["level 2", "level 1"], ["level 1", "level 3"], ["level 1", "level 1, vault.menu"]]) {
    const pair = buildPair(buildVaultRule({ id: "menu", answeredBy: "look", yieldsTo: vaultYields }), buildKeptRule({ id: "menu", writes: "menu", against: "vault.menu", yieldsTo: projectYields }));
    assert.match(clash(clashLines(listPair(pair)), "vault.menu", "demo.menu"), /a recorded answer .* and one yields to the other; demo\.menu stands\.$/);
  }
});

test("every reader's list marks a vault question a recorded answer overrules, with the rule that stands (#1006)", () => {
  const mark = /\n {3}Overruled, .* kept rule demo\.menu: Does demo\.menu hold\?/;
  const named = "- script: check-style.py <page>\n";
  for (const [answeredBy, script, args] of [
    ["whole-page", "", ["--reader", "whole-page"]],
    ["builder", "", ["--reader", "builder", "--stage", "direction"]],
    ["script", named, ["--reader", "script"]],
    ["script", named, ["--reader", "builder", "--stage", "finish"]],
  ]) {
    const vault = buildVaultRule({ id: "menu", answeredBy, script });
    const kept = buildKeptRule({ id: "menu", writes: "menu", against: "vault.menu" });
    assert.match(listPair(buildPair(vault, kept), ...args), mark, args.join(" "));
    assert.doesNotMatch(listPair(buildPair(vault, kept.replace(/strength: .*/, "strength: client brief")), ...args), /Overruled/);
  }
});

test("a law or WCAG vault question stands against the project's, and against another vault question", () => {
  const lines = fixtureClashes();
  assert.equal(clash(lines, "demo.contrast", "vault.contrast"),
    "- Settled by precedence (within one step, law and WCAG beat every other rule): N. demo.contrast and N. vault.contrast both write contrast and neither yields to the other; vault.contrast stands.");
  assert.match(clash(lines, "vault.law-grid", "vault.house-grid"), /^- Settled by precedence \(within one step, law and WCAG beat every other rule\): .*; vault\.law-grid stands\.$/);
});

test("the sweep's reflow question stands at level 1, against the project, and its first-screen question below level 2 (#218)", () => {
  const lines = clashLines(list(["--asset", "web-surface", "--fact", "has-cta"], [VAULT_GATE, path.join(FIXTURES, "layout-rivals.md")]).out);
  assert.equal(clash(lines, "vault.reflow", "demo.reflow"),
    "- Settled by precedence (within one step, law and WCAG beat every other rule): N. vault.reflow and N. demo.reflow both write reflow and neither yields to the other; vault.reflow stands.");
  assert.equal(clash(lines, "vault.layout", "demo.first-screen"),
    "- Settled by precedence (within one step, the project beats every vault question but law and WCAG, and domain evidence only on evidence of its own): N. vault.layout and N. demo.first-screen both write first screen and each yields to the other; demo.first-screen stands.");
});

test("two of one project's questions that clash go to the founder, whether neither yields or each does, or one is law", () => {
  const lines = fixtureClashes();
  assert.equal(clash(lines, "demo.tone-a", "demo.tone-b"), "- For the founder (both are demo's own): N. demo.tone-a and N. demo.tone-b both write tone and neither yields to the other.");
  assert.equal(clash(lines, "demo.voice-a", "demo.voice-b"), "- For the founder (both are demo's own): N. demo.voice-a and N. demo.voice-b both write voice and each yields to the other.");
  assert.equal(clash(lines, "demo.focus-a", "demo.focus-b"), "- For the founder (both are demo's own): N. demo.focus-a and N. demo.focus-b both write focus and neither yields to the other.");
});

test("a vault question and a project's that stand at one level go to the founder", () => {
  assert.equal(clash(fixtureClashes(), "vault.target", "demo.target"),
    "- For the founder (both at one precedence level): N. vault.target and N. demo.target both write target and neither yields to the other.");
});

test("two vault questions below law go to the founder, as the rule records do not rank them, one on domain evidence included", () => {
  const lines = fixtureClashes();
  assert.equal(clash(lines, "vault.house-grid", "vault.house-grid-b"),
    "- For the founder (both are vault questions below law, which the rule records do not rank): N. vault.house-grid and N. vault.house-grid-b both write grid and neither yields to the other.");
  assert.match(clash(lines, "vault.filters", "vault.filters-house"), /^- For the founder \(both are vault questions below law, which the rule records do not rank\): /);
});

test("a yield to level 3 to 5 against a vault question goes to the founder, and level 6 yields to every level", () => {
  const lines = fixtureClashes();
  assert.equal(clash(lines, "vault.ranked", "demo.unread"),
    "- For the founder (it turns on a vault level the rule records do not record): N. vault.ranked and N. demo.unread both write rank and whether one yields to the other is not read.");
  assert.ok(!lines.some((l) => l.includes("motto")), lines.join("\n"));
});

test("the fixtures' clashes are those, and no more", () => {
  assert.equal(fixtureClashes().length, 19, fixtureClashes().join("\n"));
});

test("a clash is reported only where both questions apply to the asset", () => {
  const lines = clashLines(list(["--asset", "brand-art"], FIXTURE_GATES).out);
  assert.ok(!lines.some((l) => l.includes("demo.tone-b") || l.includes("spacing")), lines.join("\n"));
});

test("the vault's own gate holds no clash for any asset", () => {
  const { ASSET_CLASSES, ASSET_FACTS } = require(FORM);
  for (const asset of ASSET_CLASSES) {
    const { status, out } = list(["--asset", asset, ...ASSET_FACTS.flatMap((f) => ["--fact", f])]);
    assert.equal(status, 0, out);
    assert.match(out, /Clashes, for the reveal or the look request:\n\nNone\.$/m, `${asset}:\n${out}`);
  }
});

test("list leaves out a staged record and every record the whole-page critic or the builder answers", () => {
  const { out } = list(["--asset", "web-surface"], [path.join(FIXTURES, "record-clean.md")]);
  assert.deepEqual(ids(out), ["vault.edge-look", "vault.edge-script"]);
});

test("the build stage gives the footer-ground record only for a candidate that declares an owner block (#892)", () => {
  const { writeText } = gateScratch("gate-list-");
  const given = (selector) => {
    const file = writeText("declared.json", JSON.stringify({ declared: { "owner-block": selector } }));
    const { status, out, err } = list(["--asset", "web-surface", "--reader", "builder", "--stage", "build", "--parts", file]);
    assert.equal(status, 0, out + err);
    return ids(out).includes("vault.footer-ground");
  };
  assert.equal(given(".legal"), true);
  assert.equal(given(null), false);
});

test("list refuses a malformed gate file with check's faults and exit 1", () => {
  const { status, out } = list(["--asset", "web-surface"], [VAULT_GATE, path.join(FIXTURES, "bad-era.md")]);
  assert.equal(status, 1);
  assert.match(out, /bad-era\.md:9: demo\.era has an era that is neither/);
  assert.doesNotMatch(out, /Gate list/);
});

test("list refuses bad usage with exit 2, saying why on stderr", () => {
  const refusals = [
    [["--asset", "web-surface"], [], /list takes the vault's gate and at most one project's, not 0 paths/],
    [["--asset", "web-surface"], [VAULT_GATE, VAULT_GATE, VAULT_GATE], /list takes the vault's gate and at most one project's, not 3 paths/],
    [[], [VAULT_GATE], /--asset is missing/],
    [["--asset", "page"], [VAULT_GATE], /--asset is page, not one of web-surface/],
    [["--asset", "web-surface", "--fact", "has-video"], [VAULT_GATE], /--fact has-video is not one of has-motion/],
    [["--asset", "motion"], [VAULT_GATE], /a motion asset needs --fact has-motion too/],
    [["--asset", "web-surface", "--fact", "has-motion-over-5s"], [VAULT_GATE], /has-motion-over-5s needs --fact has-motion too/],
    [["--asset", "web-surface", "--fact", "has-brand-motion"], [VAULT_GATE], /has-brand-motion needs --fact has-motion too/],
    [["--asset", "motion", "--fact", "has-motion"], [VAULT_GATE], /a motion asset needs --fact has-brand-motion too/],
    [["--asset", "web-surface", "--colour", "red"], [VAULT_GATE], /Unknown option '--colour'/],
  ];
  for (const [args, files, why] of refusals) {
    const r = list(args, files);
    assert.equal(r.status, 2, args.join(" "));
    assert.match(r.err, why);
    assert.match(r.err, /usage: node gate\.js check /);
  }
});

test("a project question writing what a vault builder record writes is still listed as a clash (#1016)", () => {
  const { writeText } = gateScratch("gate-list-builder-");
  const rule = ["### demo.action", "- applies-when: any; each view", "- question: Does demo.action hold?", "- answered-by: look",
    "- writes: primary action", "- yields-to: none", "- source: a made-up rule; strength: client brief", "- era: timeless", "- owner: demo"];
  const project = writeText("project.md", `# A project gate\n\n${rule.join("\n")}\n`);
  const { status, out } = list(["--asset", "web-surface", "--fact", "has-cta"], [VAULT_GATE, project]);
  assert.equal(status, 0, out);
  const found = clashLines(out).filter((l) => l.includes("vault.primary-action"));
  assert.equal(found.length, 1, clashLines(out).join("\n"));
  assert.match(found[0], /\d+\. demo\.action/);
});

test("a vault question writing what a vault builder record writes is no clash (#1016)", () => {
  const { writeText } = gateScratch("gate-list-vault-builder-");
  const rule = (id, by) => [`### ${id}`, "- applies-when: any; each view", `- question: Does ${id} hold?`, `- answered-by: ${by}`,
    "- writes: made-up property", "- yields-to: none", "- source: a made-up rule; strength: client brief", "- era: timeless", "- owner: vault",
    "- stage: treatment", `- target: Build to ${id}.`, "- reasons: design-critique/references/house-principles.md#the-function-walk", "- ledger: none", "- status: live"].join("\n");
  const file = writeText("vault.md", `# Vault records\n\n${rule("vault.asked", "look")}\n\n${rule("vault.built", "builder")}\n`);
  const { status, out } = list(["--asset", "web-surface"], [file]);
  assert.equal(status, 0, out);
  assert.deepEqual(clashLines(out).filter((l) => l.includes("vault.built")), [], out);
});
