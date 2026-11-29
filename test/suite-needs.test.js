"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");

const ROOT = path.join(__dirname, "..");
const source = fs.readFileSync(path.join(ROOT, "test", "all.sh"), "utf8");
const declared = source.match(/^known_needs=\(([^)]*)\)$/m);
assert.ok(declared, "test/all.sh holds no known_needs=(…) line");
const known = declared[1];
assert.match(` ${known} `, / chromium /, "known_needs lost a word every Chromium suite needs");
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "suite-needs-"));
after(() => fs.rmSync(dir, { recursive: true, force: true }));

const runWithNeed = (word) => {
  const root = fs.mkdtempSync(path.join(dir, "repo-"));
  fs.mkdirSync(path.join(root, "test"));
  fs.writeFileSync(path.join(root, "test", "all.sh"),
    source.replace(/^registry='/m, `registry='python3 test/planted.test.py\t${word}\n`));
  return spawnSync("bash", ["test/all.sh", "--plan"], { cwd: root, encoding: "utf8" });
};

for (const word of ["gpu", "image", "chromium2"]) {
  test(`a suite needing '${word}', no word known_needs holds, is refused with exit 2 naming every known word (#609)`, () => {
    const r = runWithNeed(word);
    assert.equal(r.status, 2, r.stderr + r.stdout);
    assert.equal(r.stderr,
      `test/all.sh: python3 test/planted.test.py needs '${word}', which is none of ${known}\n`);
  });
}

test("a known_needs word with no install_<word> check is refused with exit 2 naming the word (#682)", () => {
  const root = fs.mkdtempSync(path.join(dir, "repo-"));
  fs.mkdirSync(path.join(root, "test"));
  fs.writeFileSync(path.join(root, "test", "all.sh"),
    source.replace(/^known_needs=\(/m, "known_needs=(gpu "));
  const r = spawnSync("bash", ["test/all.sh", "--plan"], { cwd: root, encoding: "utf8" });
  assert.equal(r.status, 2, r.stderr + r.stdout);
  assert.equal(r.stderr, "test/all.sh: known_needs holds 'gpu', which has no install_gpu check\n");
});

test("every known_needs word as shipped has its install check, so --plan runs (#682)", () => {
  const r = spawnSync("bash", ["test/all.sh", "--plan"], { cwd: ROOT, encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr + r.stdout);
});

test("the install dispatch hands each needed word's check the suites needing it, and a missing tool stops the run (#682)", () => {
  const root = fs.mkdtempSync(path.join(dir, "repo-"));
  fs.mkdirSync(path.join(root, "test"));
  fs.writeFileSync(path.join(root, "test", "all.sh"),
    source
      .replace(/^registry='/m, "registry='python3 test/planted.test.py\tgpu\n")
      .replace(/^known_needs=\(/m, "install_gpu() {\n  need \"the gpu, for $1\" 'fit a gpu' false\n}\nknown_needs=(gpu "));
  const r = spawnSync("bash", ["test/all.sh", "test/planted.test.py"], { cwd: root, encoding: "utf8" });
  assert.equal(r.status, 1, r.stderr + r.stdout);
  assert.match(r.stderr, /^MISSING the gpu, for test\/planted\.test\.py — install: fit a gpu$/m);
  assert.match(r.stderr, /1 missing — no suite was run\./);
});
