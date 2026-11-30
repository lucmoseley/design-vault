"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { allShEnv, buildScratchVault } = require("./scratch-vault");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "npm-preflight-"));
after(() => fs.rmSync(dir, { recursive: true, force: true }));

const INSTALL = "npm ci --ignore-scripts --prefix plugin";
const MISSING = new RegExp(`MISSING the plugin's npm packages at plugin/package-lock.json's versions.*install: ${INSTALL}`);
const LOADS = "module.exports = {};";
const NPM_FAILS = path.join(dir, "npm-fails.sh");
fs.writeFileSync(NPM_FAILS, "#!/bin/sh\necho 'npm error network' >&2\nexit 1\n");
fs.chmodSync(NPM_FAILS, 0o755);
const NPM_INSTALLS = path.join(dir, "npm-installs.sh");
fs.writeFileSync(
  NPM_INSTALLS,
  `#!/bin/sh\nmkdir -p plugin/node_modules/parse5\necho '{"version":"8.1.1"}' > plugin/node_modules/parse5/package.json\necho '${LOADS}' > plugin/node_modules/parse5/index.js\n`,
);
fs.chmodSync(NPM_INSTALLS, 0o755);
const lockfile = (extra = {}) => ({
  lockfileVersion: 3,
  packages: { "": { dependencies: { parse5: "8.1.1" } }, "node_modules/parse5": { version: "8.1.1" }, ...extra },
});

let vaults = 0;
function runAllShIn({ lock, parse5, npm = NPM_FAILS, files = ["test/check-curves.test.js"], fileNeeds } = {}) {
  const root = buildScratchVault(path.join(dir, String(++vaults)), {
    "run-lanes.sh": "echo lanes\n",
    "select-suites.js": "",
    "check-curves.test.js": "",
    "named.test.js": "",
  });
  if (fileNeeds !== undefined) {
    const allSh = path.join(root, "test", "all.sh");
    fs.writeFileSync(allSh, fs.readFileSync(allSh, "utf8").replace(/^node_file_needs='[^']*'$/m, `node_file_needs='${fileNeeds}'`));
  }
  if (lock) {
    fs.mkdirSync(path.join(root, "plugin"));
    fs.writeFileSync(path.join(root, "plugin", "package.json"), JSON.stringify({ private: true, dependencies: { parse5: "8.1.1" } }));
    fs.writeFileSync(path.join(root, "plugin", "package-lock.json"), JSON.stringify(lock));
  }
  if (parse5) {
    const at = path.join(root, "plugin", "node_modules", "parse5");
    fs.mkdirSync(at, { recursive: true });
    fs.writeFileSync(path.join(at, "package.json"), JSON.stringify({ version: parse5.version }));
    fs.writeFileSync(path.join(at, "index.js"), parse5.body);
  }
  return spawnSync("bash", ["test/all.sh", ...files.map((file) => file.replace(/^ROOT\//, `${root}/`))], { cwd: root, encoding: "utf8", env: allShEnv({ WFC_NPM: npm }) });
}

const passes = (r) => {
  assert.equal(r.status, 0, r.stderr + r.stdout);
  assert.match(r.stdout, /^lanes$/m);
};

test("a tree with no plugin/package.json runs its node suites with no npm check", () => {
  passes(runAllShIn());
});

for (const [why, parse5] of [
  ["no plugin/node_modules", undefined],
  ["a parse5 at another version than the lockfile's", { version: "8.1.0", body: LOADS }],
  ["a parse5 at the lockfile's version that will not load", { version: "8.1.1", body: "throw new Error('truncated');" }],
]) {
  test(`${why} fails before any suite runs, naming the install`, () => {
    const r = runAllShIn({ lock: lockfile(), parse5 });
    assert.notEqual(r.status, 0, r.stdout);
    assert.doesNotMatch(r.stdout, /^lanes$/m);
    assert.match(r.stderr, MISSING);
  });
}

test("#718: a .test.js file that loads no plugin package runs with none installed", () => {
  const r = runAllShIn({ lock: lockfile(), files: ["test/named.test.js"] });
  passes(r);
  assert.doesNotMatch(r.stderr, MISSING);
});

test("#718: the whole node suite runs check-curves.test.js, so it still checks the packages", () => {
  const r = runAllShIn({ lock: lockfile(), files: [] });
  assert.notEqual(r.status, 0, r.stdout);
  assert.match(r.stderr, /MISSING the plugin's npm packages at plugin\/package-lock\.json's versions, for node --test .*install: npm ci/);
});

test("#718: check-curves.test.js named by an absolute or a dotted path is still checked", () => {
  for (const file of ["ROOT/test/check-curves.test.js", "test/../test/check-curves.test.js"]) {
    const r = runAllShIn({ lock: lockfile(), files: [file] });
    assert.notEqual(r.status, 0, file + r.stdout);
    assert.match(r.stderr, MISSING, file);
  }
});

test("#718: a node_file_needs need that names no known check refuses the run", () => {
  const r = runAllShIn({ lock: lockfile(), fileNeeds: "test/named.test.js\tnmp" });
  assert.equal(r.status, 2, r.stdout);
  assert.match(r.stderr, /test\/named\.test\.js needs 'nmp', which is none of/);
});

test("#718: an empty node_file_needs runs the named file with no npm check", () => {
  const r = runAllShIn({ lock: lockfile(), fileNeeds: "" });
  passes(r);
  assert.equal(r.stderr, "");
});

test("#718: every file node_file_needs names is a test file in this repo", () => {
  const table = fs.readFileSync(path.join(__dirname, "all.sh"), "utf8").match(/^node_file_needs='([^']*)'$/m)[1];
  for (const row of table.split("\n")) assert.ok(fs.existsSync(path.join(__dirname, "..", row.split("\t")[0])), row);
});

test("#707: packages missing where test/all.sh runs are installed there before the check, which then passes", () => {
  const r = runAllShIn({ lock: lockfile(), npm: NPM_INSTALLS });
  passes(r);
  assert.match(r.stdout, /installed plugin\/node_modules from plugin\/package-lock\.json/);
});

test("the lockfile's versions installed, and loading, pass the check", () => {
  passes(runAllShIn({ lock: lockfile(), parse5: { version: "8.1.1", body: LOADS } }));
});

test("a lockfile entry npm ci never installs here (a link, an optional or a dev package) is not asked for", () => {
  const extra = {
    "node_modules/linked": { resolved: "../linked", link: true },
    "node_modules/other-os": { version: "1.0.0", optional: true },
    "node_modules/tooling": { version: "1.0.0", dev: true },
  };
  passes(runAllShIn({ lock: lockfile(extra), parse5: { version: "8.1.1", body: LOADS } }));
});
