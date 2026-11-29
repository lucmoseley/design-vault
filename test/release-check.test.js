"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { runInProcess } = require("./core-run-in-process.js");

const ROOT = path.join(__dirname, "..");
const SCRIPT = path.join(ROOT, "release-check.js");

const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "release-check-"));
after(() => fs.rmSync(scratch, { recursive: true, force: true }));

const gitIn = (dir, ...args) => execFileSync("git", ["-C", dir, "-c", "core.hooksPath=/dev/null", "-c", "user.name=test", "-c", "user.email=test@example.com", ...args], { encoding: "utf8" }).trim();

function commitFiles(dir, files) {
  return files.map((file) => {
    fs.mkdirSync(path.join(dir, path.dirname(file)), { recursive: true });
    fs.writeFileSync(path.join(dir, file), file);
    gitIn(dir, "add", file);
    gitIn(dir, "commit", "-q", "-m", file);
    return gitIn(dir, "rev-parse", "HEAD");
  });
}

const upstream = path.join(scratch, "upstream");
fs.mkdirSync(upstream);
gitIn(upstream, "init", "-q", "-b", "main");
const shas = commitFiles(upstream, ["plugin/a", "plugin/b", "docs/c", "plugin/d"]);

function cloneOf(name, source = upstream) {
  const dir = path.join(scratch, name);
  gitIn(scratch, "clone", "-q", "-b", "main", source, dir);
  return dir;
}

const clone = cloneOf("clone");
const run = (...args) => runInProcess(SCRIPT, ["--repo", clone, ...args]);

function runWithGh(body) {
  const bin = fs.mkdtempSync(path.join(scratch, "bin-"));
  fs.writeFileSync(path.join(bin, "gh"), `#!/bin/sh\n${body}\n`, { mode: 0o755 });
  return runInProcess(SCRIPT, ["--repo", clone], { env: { ...process.env, WFC_GH: path.join(bin, "gh") } });
}

const runWithMarketplace = (marketplace) => runWithGh(`echo ${Buffer.from(JSON.stringify(marketplace)).toString("base64")}`);

test("a pin on the newest plugin/ commit counts nothing unreleased (#58)", () => {
  const result = run("--pin", shas[3]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /: 0 unreleased plugin\/ commits/);
});

test("a pin moved back counts only the plugin/ commits past it", () => {
  for (const [pin, count] of [[shas[1], 1], [shas[0], 2]]) {
    const result = run("--pin", pin);
    assert.equal(result.status, 0);
    assert.match(result.stdout, new RegExp(`: ${count} unreleased plugin/ commits on origin/main`));
  }
});

test("a pin this checkout does not hold after the fetch is reported, and the check still exits 0", () => {
  const missing = "0".repeat(40);
  const result = run("--pin", missing);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /pin 0000000 is not in this checkout after fetching origin main/);
});

test("a pin only on the remote is found by the fetch and counted past (#674)", () => {
  const remote = cloneOf("pin-ahead-upstream");
  const ahead = cloneOf("pin-ahead", remote);
  const [onlyRemote] = commitFiles(remote, ["plugin/e"]);
  const result = runInProcess(SCRIPT, ["--repo", ahead, "--pin", onlyRemote]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /: 0 unreleased plugin\/ commits on origin\/main past pin /);
});


test("a failed pin read names gh's reason, and the check still exits 0", () => {
  const result = runWithGh('echo "gh: Not Found (HTTP 404)" >&2; exit 1');
  assert.equal(result.status, 0);
  assert.match(result.stdout, /could not read the marketplace pin \(gh: Not Found \(HTTP 404\)\)/);
});

test("a marketplace with no design-vault sha is reported, and the check still exits 0", () => {
  for (const marketplace of [{ plugins: [] }, { plugins: [{ name: "other", source: { sha: shas[1] } }] }]) {
    const result = runWithMarketplace(marketplace);
    assert.equal(result.status, 0);
    assert.match(result.stdout, /carries no design-vault sha/);
  }
});

test("the pin read from gh is the design-vault entry's sha, and is the one counted past", () => {
  const marketplace = { plugins: [{ name: "other", source: { sha: shas[0] } }, { name: "design-vault", source: { sha: shas[1] } }] };
  const result = runWithMarketplace(marketplace);
  assert.equal(result.status, 0);
  assert.match(result.stdout, new RegExp(`: 1 unreleased plugin/ commits on origin/main past pin ${shas[1].slice(0, 7)} `));
});

test("a --repo that is not a checkout is reported as uncountable, not as a missing pin", () => {
  const result = runInProcess(SCRIPT, ["--repo", os.tmpdir(), "--pin", shas[0]]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /could not count past pin .*not a git repository/);
});

test("a local main behind its remote counts the remote's plugin/ commits (#674)", () => {
  const behind = cloneOf("behind");
  gitIn(behind, "reset", "-q", "--hard", shas[0]);
  gitIn(behind, "update-ref", "refs/remotes/origin/main", shas[0]);
  const result = runInProcess(SCRIPT, ["--repo", behind, "--pin", shas[0]]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /: 2 unreleased plugin\/ commits on origin\/main past pin \w+ — /);
  assert.doesNotMatch(result.stdout, /fetch failed/);
});

function offlineClone() {
  const remote = path.join(scratch, "gone.git");
  if (!fs.existsSync(path.join(scratch, "offline"))) {
    gitIn(scratch, "clone", "-q", "--bare", upstream, remote);
    const offline = cloneOf("offline", remote);
    gitIn(offline, "reset", "-q", "--hard", shas[0]);
    fs.rmSync(remote, { recursive: true, force: true });
  }
  return path.join(scratch, "offline");
}

test("a failed fetch counts origin/main as last fetched, names the failure, and exits 0", () => {
  const result = runInProcess(SCRIPT, ["--repo", offlineClone(), "--pin", shas[0]]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /: 2 unreleased plugin\/ commits on origin\/main past pin \w+ \(fetch failed: .+; counted origin\/main as last fetched\)/);
});

test("a failed fetch with a pin the checkout lacks names the failure, and exits 0", () => {
  const result = runInProcess(SCRIPT, ["--repo", offlineClone(), "--pin", "0".repeat(40)]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /pin 0000000 is not in this checkout \(fetch failed: .+\)/);
});

test("a checkout with no origin/main is reported uncountable, not counted on its local main (#674)", () => {
  const lone = path.join(scratch, "lone");
  fs.mkdirSync(lone);
  gitIn(lone, "init", "-q", "-b", "main");
  const [first] = commitFiles(lone, ["plugin/a", "plugin/b"]);
  const result = runInProcess(SCRIPT, ["--repo", lone, "--pin", first]);
  assert.equal(result.status, 0);
  assert.match(result.stdout, /no refs\/remotes\/origin\/main in this checkout \(fetch failed: .+\); unreleased plugin\/ commits past pin \w+ unknown/);
  assert.doesNotMatch(result.stdout, /\d+ unreleased/);
});
