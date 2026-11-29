"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { runInProcess } = require("./core-run-in-process.js");
const { INSTALL_TIMEOUT_MS } = require("../plugin-deps.js");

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
function buildTree({ lock = LOCK, parse5, manifest = true } = {}) {
  const root = path.join(scratch, `tree-${++trees}`);
  fs.mkdirSync(path.join(root, "plugin"), { recursive: true });
  if (manifest) fs.writeFileSync(path.join(root, "plugin", "package.json"), JSON.stringify({ private: true, dependencies: { parse5: "8.1.1" } }));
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
  const r = runInProcess(SCRIPT, ["--root", root, ...args], { env: { ...process.env, WFC_NPM: NPM, STUB_LOG: log, ...env } });
  const calls = fs.existsSync(log) ? fs.readFileSync(log, "utf8").trim().split("\n").map((line) => JSON.parse(line)) : [];
  return { ...r, calls };
}

test("packages at the lockfile's versions that load: nothing installed, nothing printed", () => {
  const r = run(buildTree({ parse5: { version: "8.1.1" } }));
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
    const root = buildTree({ parse5 });
    assert.equal(run(root, ["--check"]).status, 1);
    const r = run(root);
    assert.equal(r.status, 0, r.stderr);
    assert.deepEqual(r.calls, [{ argv: ["ci", "--ignore-scripts", "--prefix", "plugin"], cwd: fs.realpathSync(root) }]);
    assert.match(r.stdout, /^design-vault plugin packages: installed plugin\/node_modules from plugin\/package-lock\.json\n$/);
    assert.equal(run(root, ["--check"]).status, 0);
  });
}

test("#707: a plugin/node_modules linking to a checkout that lacks the packages is replaced by a real install", () => {
  const root = buildTree();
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
  const root = buildTree();
  fs.symlinkSync(other, path.join(root, "plugin", "node_modules"), "dir");
  assert.equal(run(root).status, 0);
  assert.equal(JSON.parse(fs.readFileSync(path.join(other, "parse5", "package.json"), "utf8")).version, "8.1.0");
  assert.equal(fs.lstatSync(path.join(root, "plugin", "node_modules")).isSymbolicLink(), false);
});

test("#707: a failed install names npm's last line and the install to run, and still exits 0", () => {
  const r = run(buildTree(), [], { STUB_FAIL: "npm error 404 Not Found - GET https://registry.npmjs.org/parse5" });
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.calls.length, 1);
  assert.equal(r.stdout, `design-vault plugin packages: could not install them (npm error 404 Not Found - GET https://registry.npmjs.org/parse5) — run ${INSTALL}\n`);
});

test("a checkout with no plugin/package.json needs no packages", () => {
  const root = buildTree({ lock: null, manifest: false });
  for (const args of [[], ["--check"]]) {
    const r = run(root, args);
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, "");
    assert.deepEqual(r.calls, []);
  }
});

for (const [why, body] of [
  ["no plugin/package-lock.json", null],
  ["a lockfile that is not JSON", "{ not json"],
  ["a lockfile with no packages", "{}"],
]) {
  test(`#707: a plugin/package.json beside ${why} does not stand, and install mode runs the install and exits 0`, () => {
    const root = buildTree({ lock: null });
    if (body !== null) fs.writeFileSync(path.join(root, "plugin", "package-lock.json"), body);
    assert.equal(run(root, ["--check"]).status, 1);
    const r = run(root, [], { STUB_FAIL: "npm error code EUSAGE" });
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.calls.length, 1);
    assert.match(r.stdout, new RegExp(`could not install them \\(npm error code EUSAGE\\) — run ${INSTALL}`));
  });
}

test("#707: a lockfile entry that is not an object fails the check, and install mode still exits 0", () => {
  const root = buildTree({ lock: { lockfileVersion: 3, packages: { "": {}, "node_modules/parse5": null } } });
  assert.equal(run(root, ["--check"]).status, 1);
  assert.equal(run(root, [], { STUB_FAIL: "x" }).status, 0);
});

test("#707: an npm that cannot be started is named, and the run exits 0", () => {
  const r = run(buildTree(), [], { WFC_NPM: path.join(scratch, "no-such-npm") });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, new RegExp(`could not install them \\(.*ENOENT.*\\) — run ${INSTALL}`));
});

test("#707: a fault the install meets on the way is named, and the run exits 0", () => {
  const root = buildTree();
  fs.mkdirSync(path.join(root, "plugin", "node_modules.lock"));
  const r = run(root);
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, new RegExp(`could not install them \\(EISDIR.*\\) — run ${INSTALL}`));
  assert.deepEqual(r.calls, []);
});

test("#707: a lock left by a dead process is cleared, the install runs once, and the lock is gone after", () => {
  const root = buildTree();
  const lock = path.join(root, "plugin", "node_modules.lock");
  fs.writeFileSync(lock, "0\n");
  const r = run(root);
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.calls.length, 1);
  assert.equal(fs.existsSync(lock), false);
  assert.equal(run(root, ["--check"]).status, 0);
});

for (const args of [["--frobnicate"], ["--root"]])
  test(`${args.join(" ")} is a usage error`, () => {
    const r = runInProcess(SCRIPT, args);
    assert.equal(r.status, 2);
    assert.match(r.stderr, /usage: node plugin-deps\.js/);
  });

test("#707: every session starts by running plugin-deps.js from the checkout it opens in, given time to wait out a neighbour's install and run its own", () => {
  const settings = JSON.parse(fs.readFileSync(path.join(ROOT, ".claude", "settings.json"), "utf8"));
  const hook = settings.hooks.SessionStart.flatMap((entry) => entry.hooks).find((h) => h.command === 'node "$CLAUDE_PROJECT_DIR/plugin-deps.js"');
  assert.ok(hook, "no SessionStart hook runs plugin-deps.js");
  assert.ok(hook.timeout > (2 * INSTALL_TIMEOUT_MS) / 1000, `timeout ${hook.timeout} s`);
});
