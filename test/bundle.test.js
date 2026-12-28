"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { runInProcess } = require("./core-run-in-process.js");
const runLocalGate = require("./run-local-gate.js");
const VALIDATOR_FILES = require("./validator-files.js");

const ROOT = path.join(__dirname, "..");
const { writeBundle } = require(path.join(ROOT, "bundle.js"));
const read = (file) => fs.readFileSync(path.join(ROOT, file), "utf8");

const scratch = [];
after(() => {
  for (const dir of scratch) fs.rmSync(dir, { recursive: true, force: true });
});

function makeRepo(files) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "bundle-"));
  scratch.push(dir);
  const git = (...args) => execFileSync("git", ["-c", "core.hooksPath=/dev/null", "-c", "user.name=test", "-c", "user.email=test@example.com", ...args], { cwd: dir, encoding: "utf8" });
  git("init", "-q");
  for (const file of files) {
    fs.mkdirSync(path.join(dir, path.dirname(file)), { recursive: true });
    fs.copyFileSync(path.join(ROOT, file), path.join(dir, file));
  }
  fs.mkdirSync(path.join(dir, "data"));
  fs.mkdirSync(path.join(dir, "images"));
  fs.writeFileSync(path.join(dir, "data", "gallery.json"), '{"entries":[]}\n');
  fs.writeFileSync(path.join(dir, "data", "styles.json"), "[]\n");
  runInProcess(path.join(dir, "bundle.js"), [], { cwd: dir });
  git("add", "data");
  git("commit", "-q", "-m", "seed");
  const stage = (file, text) => {
    fs.writeFileSync(path.join(dir, file), text);
    git("add", file);
  };
  return { dir, git, stage };
}

function bundle(galleryText, stylesText) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "bundle-data-"));
  scratch.push(dir);
  fs.writeFileSync(path.join(dir, "gallery.json"), galleryText);
  fs.writeFileSync(path.join(dir, "styles.json"), stylesText);
  return fs.readFileSync(writeBundle(dir), "utf8");
}

const load = (text) => {
  const window = {};
  new Function("window", text)(window);
  return window.VAULT_DATA;
};

test("the bundle, run as a script, hands the page both files exactly as parsed", () => {
  const data = load(bundle(read("data/gallery.json"), read("data/styles.json")));
  assert.deepEqual(data.gallery, JSON.parse(read("data/gallery.json")));
  assert.deepEqual(data.styles, JSON.parse(read("data/styles.json")));
});

test("a byte-order mark is dropped, and a malformed file is refused by name rather than bundled", () => {
  assert.deepEqual(load(bundle('﻿{"a":1}', "[]")).gallery, { a: 1 });
  assert.throws(() => bundle('{"a":', "[]"), /data\/gallery\.json is not valid JSON/);
  assert.throws(() => bundle("{}", "[,]"), /data\/styles\.json is not valid JSON/);
});

test("the working tree's data/vault-data.js matches its gallery.json and styles.json", () => {
  assert.equal(read("data/vault-data.js"), bundle(read("data/gallery.json"), read("data/styles.json")), "run node bundle.js");
});

test("--staged refuses a commit whose bundle lags its JSON, and passes one that carries both (#32)", () => {
  const repo = makeRepo(["bundle.js", "git-read.js"]);
  const staged = () => runInProcess(path.join(repo.dir, "bundle.js"), ["--staged"], { cwd: repo.dir });
  assert.equal(staged().status, 0);

  repo.stage("data/gallery.json", '{"entries":[1]}\n');
  const stale = staged();
  assert.equal(stale.status, 1);
  assert.match(stale.stderr, /Run node bundle\.js/);

  runInProcess(path.join(repo.dir, "bundle.js"), [], { cwd: repo.dir });
  repo.git("add", "data/vault-data.js");
  assert.equal(staged().status, 0);
});

test("an unknown argument is refused by name", () => {
  for (const args of [["--stage"], ["--staged", "extra"]]) {
    const result = runInProcess(path.join(ROOT, "bundle.js"), args);
    assert.equal(result.status, 2);
    assert.match(result.stderr, new RegExp(`unknown argument "${args.at(-1)}"`));
  }
});

test("pre-commit.local refuses a stale bundle and a malformed gallery", () => {
  const repo = makeRepo(["bundle.js", ...VALIDATOR_FILES, ".husky/pre-commit.local"]);

  repo.stage("data/styles.json", "[1]\n");
  const stale = runLocalGate(repo.dir);
  assert.equal(stale.status, 1, "a stale bundle let the hook go on");
  assert.match(stale.stderr, /bundle\.js: the staged data\/vault-data\.js does not match/);
  assert.match(stale.stderr, /Run node bundle\.js, then commit data\/vault-data\.js/);
  repo.git("reset", "-q", "--", "data/styles.json");

  repo.stage("data/gallery.json", '{"broken":');
  const malformed = runLocalGate(repo.dir);
  assert.equal(malformed.status, 1, "a malformed gallery let the hook go on");
  assert.match(malformed.stderr, /validate\.js: the staged data\/gallery\.json refused\n\s+json: /);
  assert.match(malformed.stderr, /bundle\.js: data\/gallery\.json is not valid JSON/);
});

function stubbedGates() {
  const gates = [
    ["validate.js", "images/new.png"],
    ["bundle.js", "data/vault-data.js"],
    ["round-log.js", "data/round-log.jsonl"],
    ["corrections-log.js", "data/corrections-log.jsonl"],
    ["plain-critic-log.mts", "data/plain-critic-log.jsonl"],
    ["calibration-log.js", "data/calibration-log.jsonl"],
  ];
  const repo = makeRepo(["bundle.js", "git-read.js", ".husky/pre-commit.local"]);
  for (const [checker] of gates) fs.writeFileSync(path.join(repo.dir, checker), `console.error("${checker} ran");\nprocess.exit(Number(process.env.STUB_EXIT));\n`);
  return { gates, repo };
}

test("each pre-commit.local gate refuses with its checker's own code, beside \"refuses a stale bundle and a malformed gallery\" (#518)", () => {
  const { gates, repo } = stubbedGates();
  for (const [checker, file] of gates) {
    repo.stage(file, "x\n");
    for (const code of [2, 3]) assert.equal(runLocalGate(repo.dir, { STUB_EXIT: String(code) }).status, code, `${checker}'s gate did not pass exit ${code} on`);
    repo.git("reset", "-q", "--", file);
  }
});

test("one refused run of pre-commit.local reports every gate's fault, beside \"refuses a stale bundle and a malformed gallery\" (#911)", () => {
  const { gates, repo } = stubbedGates();
  for (const [, file] of gates) repo.stage(file, "x\n");
  const refused = runLocalGate(repo.dir, { STUB_EXIT: "3" });
  assert.equal(refused.status, 3);
  assert.deepEqual(refused.stderr.trim().split("\n"), gates.map(([checker]) => `${checker} ran`));
});

test("pre-commit.local refuses when git cannot read the staged paths, beside \"refuses a stale bundle and a malformed gallery\" (#911)", () => {
  const { repo } = stubbedGates();
  const refused = runLocalGate(repo.dir, { GIT_DIR: path.join(repo.dir, "gone") });
  assert.equal(refused.status, 1);
  assert.match(refused.stderr, /could not read this commit's staged paths from git — refusing/);
});
