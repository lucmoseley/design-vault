#!/usr/bin/env node
/**
 * Usage:
 *   node plugin-deps.js                installs plugin/node_modules from plugin/package-lock.json where they do not stand,
 *                                      and prints nothing where they do
 *   node plugin-deps.js --check        installs nothing; exits 1 where they do not stand
 *   node plugin-deps.js --root <dir>   reads that checkout instead of this one
 *
 * They stand where every package npm ci installs from the lockfile is there at the lockfile's version and each
 * dependency plugin/package.json names loads. A checkout with no plugin/package-lock.json needs none.
 *
 * The install runs `npm ci --ignore-scripts --prefix plugin`, or $VAULT_NPM in place of npm, and replaces a
 * plugin/node_modules that is a link rather than writing through it. It reports and never refuses: every outcome
 * exits 0. Either mode exits 2 on a usage error.
 */
"use strict";

const { spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const INSTALL = "npm ci --ignore-scripts --prefix plugin";
// guess, #707
const INSTALL_TIMEOUT_MS = 90_000;

const report = (line) => console.log(`design-vault plugin packages: ${line}`);

function readLock(root) {
  try {
    return JSON.parse(fs.readFileSync(path.join(root, "plugin", "package-lock.json"), "utf8"));
  } catch (err) {
    if (err.code === "ENOENT") return null;
    throw err;
  }
}

function installedVersion(root, at) {
  try {
    return JSON.parse(fs.readFileSync(path.join(root, "plugin", at, "package.json"), "utf8")).version;
  } catch {
    return null;
  }
}

function loads(root, name) {
  try {
    require(path.join(root, "plugin", "node_modules", name));
    return true;
  } catch {
    return false;
  }
}

function standing(root, lock) {
  const packages = lock.packages || {};
  for (const [at, entry] of Object.entries(packages))
    if (at && !entry.link && !entry.optional && !entry.dev && installedVersion(root, at) !== entry.version) return false;
  return Object.keys(packages[""]?.dependencies || {}).every((name) => loads(root, name));
}

function install(root) {
  const modules = path.join(root, "plugin", "node_modules");
  if (fs.lstatSync(modules, { throwIfNoEntry: false })?.isSymbolicLink()) fs.unlinkSync(modules);
  const r = spawnSync(process.env.VAULT_NPM || "npm", ["ci", "--ignore-scripts", "--prefix", "plugin"], {
    cwd: root,
    encoding: "utf8",
    timeout: INSTALL_TIMEOUT_MS,
    stdio: ["ignore", "pipe", "pipe"],
  });
  if (r.status === 0) return null;
  if (r.error) return r.error.message;
  const said = (r.stderr || r.stdout || "").trim().split("\n").filter(Boolean).pop();
  return said || `exit ${r.status ?? r.signal}`;
}

function main(argv) {
  let check = false;
  let root = __dirname;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--check") check = true;
    else if (argv[i] === "--root" && argv[i + 1]) root = path.resolve(argv[++i]);
    else {
      console.error(`plugin-deps.js: unknown argument ${argv[i]} — usage: node plugin-deps.js [--check] [--root <dir>]`);
      return 2;
    }
  }
  let lock;
  try {
    lock = readLock(root);
  } catch (err) {
    if (check) return 1;
    report(`could not read plugin/package-lock.json (${err.message}) — run ${INSTALL}`);
    return 0;
  }
  if (lock === null || standing(root, lock)) return 0;
  if (check) return 1;
  const fault = install(root);
  report(fault === null ? `installed plugin/node_modules from plugin/package-lock.json` : `could not install them (${fault}) — run ${INSTALL}`);
  return 0;
}

if (require.main === module) process.exitCode = main(process.argv.slice(2));

module.exports = { main, standing };
