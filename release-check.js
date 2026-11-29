#!/usr/bin/env node
/**
 * Prints how many commits touching plugin/ `origin/main` holds past the sha
 * the lucmoseley marketplace pins, fetching it first. A checkout with no
 * `origin/main` counts its local `main`.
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

function unreleased(repo, pin) {
  const git = (...args) => execFileSync("git", ["-C", repo, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  git("rev-parse", "--git-dir");
  let fetchFailed = null;
  try {
    // guess, #674: beside readPin's 10 s, inside the session-start hook's 20 s
    execFileSync("git", ["-C", repo, "fetch", "--quiet", "origin", `+refs/heads/main:${REMOTE_MAIN}`], { stdio: ["ignore", "ignore", "pipe"], timeout: 5000 });
  } catch (err) {
    fetchFailed = reason(err);
  }
  let ref = "main";
  try {
    git("rev-parse", "--verify", "--quiet", `${REMOTE_MAIN}^{commit}`);
    ref = "origin/main";
  } catch {}
  const stale = fetchFailed && ref === "origin/main" ? fetchFailed : null;
  try {
    git("cat-file", "-e", `${pin}^{commit}`);
  } catch {
    return { count: null, ref, stale };
  }
  return { count: Number(git("rev-list", "--count", `${pin}..${ref}`, "--", "plugin/").trim()), ref, stale };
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
    result = unreleased(repo, pin);
  } catch (err) {
    return report(`could not count past pin ${short} (${reason(err)})`);
  }
  const { count, ref, stale } = result;
  const caveat = stale ? ` (fetch failed: ${stale}; ${ref} may be behind GitHub)` : "";
  if (count === null) report(`pin ${short} is not in this checkout; run git fetch, then count again${caveat}`);
  else if (count === 0) report(`0 unreleased plugin/ commits on ${ref} past pin ${short}${caveat}`);
  else report(`${count} unreleased plugin/ commits on ${ref} past pin ${short}${caveat} — release them by README §Releasing a plugin change`);
}

if (require.main === module) main(process.argv.slice(2));
