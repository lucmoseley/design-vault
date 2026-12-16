"use strict";
const assert = require("node:assert/strict");
const { spawnSync, execFileSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");

const ROOT = path.join(__dirname, "..");
const SCRIPTS = path.join(ROOT, "plugin", "skills", "design-round", "scripts");
const GATE = path.join(SCRIPTS, "gate.js");
const VAULT_GATE = path.join(ROOT, "plugin", "skills", "design-critique", "rules");
const { READS, readsKey, reaches, cssKinds, fileKinds } = require(path.join(SCRIPTS, "change-kinds.js"));

const PAGE = `<html><head><style>
:root { --ink: #222; }
h1 { color: red; padding: 0; }
</style><script>let a = 1;</script></head><body><h1 class="t">Hi there</h1></body></html>
`;
const kindsOf = (after, before = PAGE, file = "page/index.html") => fileKinds(file, before, after);

test("a colour declaration or a colour token changed is colour alone (#837)", () => {
  assert.deepEqual(kindsOf(PAGE.replace("color: red", "color: blue")), ["colour"]);
  assert.deepEqual(kindsOf(PAGE.replace("--ink: #222", "--ink: oklch(40% 0.1 200)")), ["colour"]);
  assert.deepEqual(fileKinds("a.css", "a{border-left-color:#000;margin:0}", "a{border-left-color:#111;margin:0}"), ["colour"]);
  assert.deepEqual(fileKinds("a.css", "a{color:red}", "b{color:red}"), ["colour"]);
});

test("any other style change is layout, a custom property read by a style query and a reorder included (#837)", () => {
  assert.deepEqual(kindsOf(PAGE.replace("padding: 0", "padding: 4px")), ["layout"]);
  assert.deepEqual(kindsOf(PAGE.replace("--ink: #222", "--ink: 2px")), ["colour", "layout"]);
  assert.deepEqual([...cssKinds(":root{--ink:#222}@container style(--ink: #222){p{margin:0}}", ":root{--ink:#333}@container style(--ink: #222){p{margin:0}}")], ["layout"]);
  assert.deepEqual([...cssKinds("a{color:red}a{color:blue}", "a{color:blue}a{color:red}")], ["layout"]);
  assert.deepEqual([...cssKinds("a{background:red}", "a{background:url(x.png)}")], ["layout"]);
  assert.deepEqual([...cssKinds("a{color:red}", "a{color:red}/* a note */")], []);
});

test("a page's text, tags and script are told apart, and a file of no known kind is every kind (#837)", () => {
  assert.deepEqual(kindsOf(PAGE.replace("Hi there", "Hello there")), ["text"]);
  assert.deepEqual(kindsOf(PAGE.replace('class="t"', 'class="u"')), ["markup"]);
  assert.deepEqual(kindsOf(PAGE.replace("let a = 1", "let a = 2")), ["script"]);
  assert.deepEqual(fileKinds("app.js", "a", "b"), ["script"]);
  assert.deepEqual(fileKinds("hero.png", null, "x"), ["markup", "text", "colour", "layout", "script"]);
  assert.deepEqual(fileKinds("a.css", "a{color:red}", null), ["colour"]);
});

test("each finish check reads its kinds: colour skips the sweep and --text but not --records (#837)", () => {
  assert.equal(readsKey("check-layout.py <page> --out <dir> --records --parts <declaration>"), "check-layout.py --records");
  assert.equal(readsKey("check-layout.py --text spacing"), "check-layout.py");
  assert.equal(readsKey("check-state.py, its reveal line"), "check-state.py");
  assert.ok(!reaches("check-layout.py --text spacing", ["colour"]));
  assert.ok(reaches("check-layout.py <page> --out <dir> --records", ["colour"]));
  assert.ok(reaches("check-layout.py", ["text"]));
  assert.ok(reaches("a-project-script.sh", ["colour"]));
  for (const [key, kinds] of Object.entries(READS)) if (kinds.includes("colour")) assert.ok(kinds.includes("layout"), `${key} reads colour but not layout`);
});

test("every script the vault's finish records name has a READS entry (#837)", () => {
  const names = new Set();
  for (const f of fs.readdirSync(VAULT_GATE).filter((n) => n.endsWith(".md"))) {
    for (const [, field] of fs.readFileSync(path.join(VAULT_GATE, f), "utf8").matchAll(/^- script: (.+)$/gm)) if (field !== "owed") names.add(readsKey(field));
  }
  const missing = [...names].filter((n) => !(n in READS));
  assert.deepEqual(missing, []);
});

function repo() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "gate-since-"));
  const git = (...args) => execFileSync("git", ["-c", "user.email=t@t", "-c", "user.name=t", ...args], { cwd: dir, encoding: "utf8" });
  git("init", "-q");
  fs.mkdirSync(path.join(dir, "page"));
  fs.writeFileSync(path.join(dir, "page", "index.html"), PAGE);
  fs.writeFileSync(path.join(dir, "notes.md"), "a");
  git("add", "-A");
  git("commit", "-q", "-m", "page");
  return dir;
}
const since = (dir, args = ["--since", "HEAD", "--page", "page"]) => {
  const r = spawnSync(process.execPath, [GATE, "list", "--asset", "web-surface", "--reader", "builder", "--stage", "finish", ...args, VAULT_GATE], { cwd: dir, encoding: "utf8" });
  return { status: r.status, out: r.stdout, err: r.stderr };
};
const listed = (out) => [...out.matchAll(/^\d+\. (.+)$/gm)].map((m) => m[1]);

test("list --since a commit drops the checks a colour fix cannot reach, and keeps every check for a text fix (#837)", () => {
  const dir = repo();
  try {
    const full = since(dir, []);
    assert.equal(full.status, 0, full.err);
    fs.writeFileSync(path.join(dir, "notes.md"), "b");
    fs.writeFileSync(path.join(dir, "page", "index.html"), PAGE.replace("color: red", "color: blue"));
    const colour = since(dir);
    assert.equal(colour.status, 0, colour.err);
    assert.match(colour.out, /^- page\/index\.html: colour$/m);
    assert.doesNotMatch(colour.out, /notes\.md/);
    const run = listed(colour.out);
    assert.ok(run.includes("check-layout.py <page> --out <dir> --records"));
    assert.ok(!run.includes("check-layout.py --text spacing"));
    assert.ok(!run.some((s) => s.startsWith("check-text.py") || s.startsWith("check-markup.py")));
    assert.match(colour.out, /^The sweep, check-layout\.py without --records: not owed by these changes\.$/m);
    assert.equal(run.length + colour.out.match(/^Not re-run, .*: (.+)\.$/m)[1].split("; ").length, listed(full.out).length);
    fs.writeFileSync(path.join(dir, "page", "index.html"), PAGE.replace("Hi there", "Hello there"));
    const text = since(dir);
    assert.deepEqual(listed(text.out), listed(full.out));
    assert.match(text.out, /^The sweep, check-layout\.py without --records: re-run\.$/m);
    fs.writeFileSync(path.join(dir, "page", "index.html"), PAGE);
    fs.writeFileSync(path.join(dir, "page", "new.css"), "p{color:red}");
    assert.match(since(dir).out, /^- page\/new\.css: colour$/m);
    fs.rmSync(path.join(dir, "page", "new.css"));
    assert.match(since(dir).out, /: 0 of \d+ script\(s\)\.\n\nNone\./);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("list --since refuses a missing commit and a lone --since or --page (#837)", () => {
  const dir = repo();
  try {
    const bad = since(dir, ["--since", "no-such-ref", "--page", "page"]);
    assert.equal(bad.status, 2);
    assert.match(bad.err, /--since no-such-ref is not a commit/);
    assert.equal(since(dir, ["--since", "HEAD"]).status, 2);
    assert.equal(since(dir, ["--page", "page"]).status, 2);
    const gateReader = spawnSync(process.execPath, [GATE, "list", "--asset", "web-surface", "--since", "HEAD", "--page", "page", VAULT_GATE], { cwd: dir, encoding: "utf8" });
    assert.equal(gateReader.status, 2);
    assert.match(gateReader.stderr, /finish stage's alone/);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
