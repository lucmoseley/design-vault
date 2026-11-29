"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { runInProcess } = require("./core-run-in-process.js");

const ROOT = path.join(__dirname, "..");
const SCRIPT = path.join(ROOT, "plugin-deps.js");
const INSTALL = "npm ci --ignore-scripts --prefix plugin";

const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "plugin-deps-"));
after(() => fs.rmSync(scratch, { recursive: true, force: true }));

const LOCK = { lockfileVersion: 3, packages: { "": { dependencies: { parse5: "8.1.1" } }, "node_modules/parse5": { version: "8.1.1" } } };

const NPM = path.join(scratch, "npm-stub.js");
fs.writeFileSync(
  NPM,
  `#!/usr/bin/env node
const fs = require("fs"), path = require("path");
fs.appendFileSync(process.env.STUB_LOG, JSON.stringify({ argv: process.argv.slice(2), cwd: process.cwd() }) + "\\n");
if (process.env.STUB_FAIL) { console.error("npm error code E404"); console.error(process.env.STUB_FAIL); process.exit(1); }
const at = path.join("plugin", "node_modules", "parse5");
fs.mkdirSync(at, { recursive: true });
fs.writeFileSync(path.join(at, "package.json"), JSON.stringify({ version: "8.1.1" }));
fs.writeFileSync(path.join(at, "index.js"), "module.exports = {};");
`,
);
fs.chmodSync(NPM, 0o755);

let trees = 0;
function tree({ lock = LOCK, parse5 } = {}) {
  const root = path.join(scratch, `tree-${++trees}`);
  fs.mkdirSync(path.join(root, "plugin"), { recursive: true });
  if (lock) fs.writeFileSync(path.join(root, "plugin", "package-lock.json"), JSON.stringify(lock));
  if (parse5) writeParse5(path.join(root, "plugin", "node_modules"), parse5);
  return root;
}

function writeParse5(modules, { version, body = "module.exports = {};" }) {
  const at = path.join(modules, "parse5");
  fs.mkdirSync(at, { recursive: true });
  fs.writeFileSync(path.join(at, "package.json"), JSON.stringify({ version }));
  fs.writeFileSync(path.join(at, "index.js"), body);
}

function run(root, args = [], env = {}) {
  const log = path.join(root, "npm.log");
  const r = runInProcess(SCRIPT, ["--root", root, ...args], { env: { ...process.env, VAULT_NPM: NPM, STUB_LOG: log, ...env } });
  const calls = fs.existsSync(log) ? fs.readFileSync(log, "utf8").trim().split("\n").map((line) => JSON.parse(line)) : [];
  return { ...r, calls };
}

test("packages at the lockfile's versions that load: nothing installed, nothing printed", () => {
  const r = run(tree({ parse5: { version: "8.1.1" } }));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, "");
  assert.deepEqual(r.calls, []);
});

for (const [why, parse5] of [
  ["no plugin/node_modules", undefined],
  ["a parse5 at another version than the lockfile's", { version: "8.1.0" }],
  ["a parse5 at the lockfile's version that will not load", { version: "8.1.1", body: "throw new Error('truncated');" }],
]) {
  test(`#707: ${why} is installed from the lockfile in the checkout, and then stands`, () => {
    const root = tree({ parse5 });
    assert.equal(run(root, ["--check"]).status, 1);
    const r = run(root);
    assert.equal(r.status, 0, r.stderr);
    assert.deepEqual(r.calls, [{ argv: ["ci", "--ignore-scripts", "--prefix", "plugin"], cwd: fs.realpathSync(root) }]);
    assert.match(r.stdout, /^design-vault plugin packages: installed plugin\/node_modules from plugin\/package-lock\.json\n$/);
    assert.equal(run(root, ["--check"]).status, 0);
  });
}

test("#707: a plugin/node_modules linking to a checkout that lacks the packages is replaced by a real install", () => {
  const root = tree();
  fs.symlinkSync(path.join(scratch, "gone", "node_modules"), path.join(root, "plugin", "node_modules"), "dir");
  const r = run(root);
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.calls.length, 1);
  assert.equal(fs.lstatSync(path.join(root, "plugin", "node_modules")).isSymbolicLink(), false);
  assert.equal(run(root, ["--check"]).status, 0);
});

test("#707: a stale link is replaced, never written through to the checkout it names", () => {
  const other = path.join(scratch, `other-${trees}`, "node_modules");
  writeParse5(other, { version: "8.1.0" });
  const root = tree();
  fs.symlinkSync(other, path.join(root, "plugin", "node_modules"), "dir");
  assert.equal(run(root).status, 0);
  assert.equal(JSON.parse(fs.readFileSync(path.join(other, "parse5", "package.json"), "utf8")).version, "8.1.0");
  assert.equal(fs.lstatSync(path.join(root, "plugin", "node_modules")).isSymbolicLink(), false);
});

test("#707: a failed install names npm's last line and the install to run, and still exits 0", () => {
  const r = run(tree(), [], { STUB_FAIL: "npm error 404 Not Found - GET https://registry.npmjs.org/parse5" });
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.calls.length, 1);
  assert.equal(r.stdout, `design-vault plugin packages: could not install them (npm error 404 Not Found - GET https://registry.npmjs.org/parse5) — run ${INSTALL}\n`);
});

test("a checkout with no plugin/package-lock.json needs no packages", () => {
  const root = tree({ lock: null });
  for (const args of [[], ["--check"]]) {
    const r = run(root, args);
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, "");
    assert.deepEqual(r.calls, []);
  }
});

test("an unreadable lockfile fails the check, and install mode names the install and exits 0", () => {
  const root = tree({ lock: null });
  fs.writeFileSync(path.join(root, "plugin", "package-lock.json"), "{ not json");
  assert.equal(run(root, ["--check"]).status, 1);
  const r = run(root);
  assert.equal(r.status, 0);
  assert.match(r.stdout, new RegExp(`could not read plugin/package-lock\\.json .* — run ${INSTALL}`));
  assert.deepEqual(r.calls, []);
});

test("an unknown argument is a usage error", () => {
  const r = run(tree(), ["--frobnicate"]);
  assert.equal(r.status, 2);
  assert.match(r.stderr, /usage: node plugin-deps\.js/);
});

test("#707: every session starts by running plugin-deps.js from the checkout it opens in", () => {
  const settings = JSON.parse(fs.readFileSync(path.join(ROOT, ".claude", "settings.json"), "utf8"));
  const commands = settings.hooks.SessionStart.flatMap((entry) => entry.hooks.map((hook) => hook.command));
  assert.ok(commands.includes('node "$CLAUDE_PROJECT_DIR/plugin-deps.js"'), commands.join("\n"));
});
