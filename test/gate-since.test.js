"use strict";
require("./no-git-env");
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
const { KINDS, reaches, readChangesSince } = require(path.join(SCRIPTS, "change-kinds.js"));

const PAGE = `<html><head><style>
:root { --ink: #222; }
h1 { color: red; padding: 0; }
</style><script>let a = 1;</script></head><body><h1 class="t">Hi there</h1></body></html>
`;

const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "gate-since-kinds-"));
const runGit = (...args) => execFileSync("git", ["-c", "user.email=t@t", "-c", "user.name=t", ...args], { cwd: scratch, encoding: "utf8" });
runGit("init", "-q");
runGit("commit", "-q", "--allow-empty", "-m", "start");
process.on("exit", () => fs.rmSync(scratch, { recursive: true, force: true }));

function commitAndReadKinds(before, after, { others = {} } = {}) {
  fs.rmSync(path.join(scratch, "p"), { recursive: true, force: true });
  fs.mkdirSync(path.join(scratch, "p"));
  const write = (files) => {
    for (const [name, text] of Object.entries(files)) {
      const file = path.join(scratch, "p", name);
      if (text === null) fs.rmSync(file, { force: true });
      else fs.writeFileSync(file, text);
    }
  };
  write({ ...others, ...before });
  runGit("add", "-A", "p");
  runGit("commit", "-q", "--allow-empty", "-m", "before");
  write(after);
  return Object.fromEntries(readChangesSince("HEAD", ["p"], scratch).map((c) => [c.file.replace(/^p\//, ""), c.kinds]));
}
const readPageKinds = (after) => commitAndReadKinds({ "index.html": PAGE }, { "index.html": after })["index.html"] ?? [];
const readCssKinds = (before, after, others) => commitAndReadKinds({ "a.css": before }, { "a.css": after }, { others })["a.css"] ?? [];

test("a colour declaration or a colour token changed is colour alone (#837)", () => {
  assert.deepEqual(readPageKinds(PAGE.replace("color: red", "color: blue")), ["colour"]);
  assert.deepEqual(readPageKinds(PAGE.replace("--ink: #222", "--ink: oklch(40% 0.1 200)")), ["colour"]);
  assert.deepEqual(readCssKinds("a{border-left-color:#000;margin:0}", "a{border-left-color:#111;margin:0}"), ["colour"]);
  assert.deepEqual(readCssKinds("a{color:red}", "b{color:red}"), ["colour"]);
});

test("any other style change is layout: a style-queried token, a reorder beside a colour edit, a token with a tail, a string holding /* (#837)", () => {
  assert.deepEqual(readPageKinds(PAGE.replace("padding: 0", "padding: 4px")), ["layout"]);
  assert.deepEqual(readPageKinds(PAGE.replace("--ink: #222", "--ink: 2px")), ["colour", "layout"]);
  assert.deepEqual(readCssKinds(":root{--ink:#222}@container style(--ink: #222){p{margin:0}}", ":root{--ink:#333}@container style(--ink: #222){p{margin:0}}"), ["layout"]);
  assert.deepEqual(readCssKinds(":root{--ink:#222}", ":root{--ink:#333}", { "q.css": "@container style(--ink: #222){p{margin:0}}" }), ["layout"]);
  assert.deepEqual(readCssKinds("a{color:red}a{color:blue}", "a{color:blue}a{color:red}"), ["layout"]);
  assert.deepEqual(readCssKinds(".a{width:10px}.a{width:20px}.b{color:red}", ".a{width:20px}.a{width:10px}.b{color:blue}"), ["colour", "layout"]);
  assert.deepEqual(readCssKinds("a{--o:hsl(0 0% 0%) solid 1px}", "a{--o:hsl(0 0% 0%) solid 2px}"), ["layout"]);
  assert.deepEqual(readCssKinds('a{content:"/*";width:1px}', 'a{content:"/*";width:2px}'), ["layout"]);
  assert.deepEqual(readCssKinds("a{background:red}", "a{background:url(x.png)}"), ["layout"]);
  assert.deepEqual(readCssKinds("a{color:red}", "a{color:red}/* a note */"), []);
});

test("a page's text, tags and script are told apart, and a file of no known kind is every kind (#837)", () => {
  assert.deepEqual(readPageKinds(PAGE.replace("Hi there", "Hello there")), ["text"]);
  assert.deepEqual(readPageKinds(PAGE.replace('class="t"', 'class="u"')), ["markup"]);
  assert.deepEqual(readPageKinds(PAGE.replace("let a = 1", "let a = 2")), ["script"]);
  assert.deepEqual(commitAndReadKinds({ "app.js": "a" }, { "app.js": "b" })["app.js"], ["script"]);
  assert.deepEqual(commitAndReadKinds({}, { "hero.png": "x" })["hero.png"], KINDS);
  assert.deepEqual(commitAndReadKinds({ "a.css": "a{color:red}" }, { "a.css": null })["a.css"], ["colour"]);
});

test("each finish check reads its kinds: colour skips the sweep and --text but not --records or a project's own table (#837)", () => {
  assert.ok(!reaches("check-layout.py --text spacing", ["colour"]));
  assert.ok(!reaches("check-markup.py", ["colour"]));
  assert.ok(reaches("check-markup.py <page> --out <dir> --table <file>", ["colour"]));
  assert.ok(reaches("check-layout.py <page> --out <dir> --records --parts <declaration>", ["colour"]));
  assert.ok(reaches("check-state.py, its reveal line", ["colour"]));
  assert.ok(reaches("check-layout.py", ["text"]));
  assert.ok(reaches("a-project-script.sh", ["colour"]));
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

test("list --since a commit drops the checks a colour fix cannot reach, keeps the one layout sweep its records owe, and keeps every check for a text fix (#837, #846)", () => {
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
    const layout = run.filter((s) => s.startsWith("check-layout.py"));
    assert.equal(layout.length, 1);
    assert.match(layout[0], /--records\b.*--text spacing/);
    assert.ok(!run.some((s) => s.startsWith("check-text.py") || s.startsWith("check-markup.py")));
    assert.equal(run.length + colour.out.match(/^Not re-run, .*: (.+)\.$/m)[1].split("; ").length, listed(full.out).length);
    fs.writeFileSync(path.join(dir, "page", "index.html"), PAGE.replace("Hi there", "Hello there"));
    const text = since(dir);
    assert.deepEqual(listed(text.out), listed(full.out));
    const ranged = listed(since(dir, ["--since", "HEAD", "--page", "page", "--devices", "1332-1536"]).out).filter((s) => s.startsWith("check-layout.py"));
    assert.equal(ranged.length, 1);
    assert.match(ranged[0], / --devices 1332-1536$/);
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
    for (const lone of [["--since", "HEAD"], ["--page", "page"]]) {
      const r = since(dir, lone);
      assert.equal(r.status, 2);
      assert.match(r.err, /--since <commit> and --page <path> go together/);
    }
    const gateReader = spawnSync(process.execPath, [GATE, "list", "--asset", "web-surface", "--since", "HEAD", "--page", "page", VAULT_GATE], { cwd: dir, encoding: "utf8" });
    assert.equal(gateReader.status, 2);
    assert.match(gateReader.stderr, /finish stage's alone/);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
