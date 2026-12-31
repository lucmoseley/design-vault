#!/usr/bin/env node
/**
 * Prints how many commits touching plugin/ `origin/main` holds past the sha
 * the lucmoseley marketplace pins, fetching it first.
 *
 * Usage:
 *   node release-check.js               reads the pin from lucmoseley/claude-plugins with gh, or $WFC_GH
 *   node release-check.js --pin <sha>   counts past that sha instead
 *   node release-check.js --repo <dir>  counts in that checkout instead of this one
 *
 * It reports and never refuses: every outcome, a failed pin read included,
 * exits 0.
 */
"use strict";

const { execFileSync } = require("child_process");

const MARKETPLACE_API = "repos/lucmoseley/claude-plugins/contents/.claude-plugin/marketplace.json";

const report = (line) => console.log(`design-vault release check: ${line}`);

const reason = (err) => (String(err.stderr || "").trim() || err.message).split("\n")[0];

function parsePin(marketplace) {
  const entry = (marketplace.plugins || []).find((p) => p.name === "design-vault");
  return entry?.source?.sha || null;
}

// guess, #501
function readPin() {
  const content = execFileSync(process.env.WFC_GH || "gh", ["api", MARKETPLACE_API, "--jq", ".content"], { encoding: "utf8", timeout: 10000, stdio: ["ignore", "pipe", "pipe"] });
  return parsePin(JSON.parse(Buffer.from(content, "base64").toString("utf8")));
}

const REMOTE_MAIN = "refs/remotes/origin/main";
// guess, #674
const FETCH_TIMEOUT_MS = 8000;

function readUnreleased(repo, pin) {
  const git = (args, options = {}) => execFileSync("git", ["-C", repo, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"], ...options });
  const hasCommit = (rev) => {
    try {
      git(["cat-file", "-e", `${rev}^{commit}`]);
      return true;
    } catch {
      return false;
    }
  };
  git(["rev-parse", "--git-dir"]);
  let fetchError = null;
  try {
    git(["fetch", "--quiet", "origin", `+refs/heads/main:${REMOTE_MAIN}`], { timeout: FETCH_TIMEOUT_MS, env: { ...process.env, GIT_TERMINAL_PROMPT: "0" } });
  } catch (err) {
    fetchError = reason(err);
  }
  if (!hasCommit(REMOTE_MAIN)) return { status: "no-remote-main", fetchError };
  if (!hasCommit(pin)) return { status: "no-pin", fetchError };
  return { status: "counted", fetchError, count: Number(git(["rev-list", "--count", `${pin}..${REMOTE_MAIN}`, "--", "plugin/"]).trim()) };
}

function main(argv) {
  const arg = (name) => {
    const i = argv.indexOf(name);
    return i === -1 ? undefined : argv[i + 1];
  };
  const repo = arg("--repo") || __dirname;
  let pin = arg("--pin");
  if (!pin) {
    try {
      pin = readPin();
    } catch (err) {
      return report(`could not read the marketplace pin (${reason(err)}); unreleased plugin/ commits unknown`);
    }
    if (!pin) return report("the marketplace carries no design-vault sha; unreleased plugin/ commits unknown");
  }
  const short = pin.slice(0, 7);
  let result;
  try {
    result = readUnreleased(repo, pin);
  } catch (err) {
    return report(`could not count past pin ${short} (${reason(err)})`);
  }
  const { status, fetchError, count } = result;
  if (status === "no-remote-main") return report(`no ${REMOTE_MAIN} in this checkout${fetchError ? ` (fetch failed: ${fetchError})` : ""}; unreleased plugin/ commits past pin ${short} unknown`);
  const caveat = fetchError ? ` (fetch failed: ${fetchError}; counted origin/main as last fetched)` : "";
  if (status === "no-pin") report(`pin ${short} is not in this checkout ${fetchError ? `(fetch failed: ${fetchError})` : "after fetching origin main"}`);
  else if (count === 0) report(`0 unreleased plugin/ commits on origin/main past pin ${short}${caveat}`);
  else report(`${count} unreleased plugin/ commits on origin/main past pin ${short}${caveat} — release them by README §Releasing a plugin change`);
}

if (require.main === module) main(process.argv.slice(2));
