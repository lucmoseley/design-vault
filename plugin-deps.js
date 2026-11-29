#!/usr/bin/env node
/**
 * Usage:
 *   node plugin-deps.js                installs plugin/node_modules from plugin/package-lock.json where they do not stand,
 *                                      and prints nothing where they do
 *   node plugin-deps.js --check        installs nothing; exits 1 where they do not stand
 *   node plugin-deps.js --root <dir>   works on that checkout instead of this one
 *
 * They stand where every lockfile package that is not a link, optional or dev is there at the lockfile's version and each
 * dependency the lockfile's root package names loads. A checkout with no plugin/package.json needs none; one with a
 * plugin/package.json and no readable lockfile does not stand.
 *
 * The install runs `npm ci --ignore-scripts --prefix plugin`, or $WFC_NPM in place of npm, under
 * plugin/node_modules.lock, so two runs in one checkout install once. It replaces a plugin/node_modules that is a link
 * rather than writing through it. Install mode reports and never refuses: it exits 0. Either mode exits 2 on a usage
 * error.
 */
"use strict";

const { spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const { parseArgs } = require("util");

const INSTALL = "npm ci --ignore-scripts --prefix plugin";
// guess, #707
const INSTALL_TIMEOUT_MS = 90_000;
// guess, #707
const LOCK_POLL_MS = 500;

const report = (line) => console.log(`design-vault plugin packages: ${line}`);
const sleep = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);

function readLock(root) {
  return JSON.parse(fs.readFileSync(path.join(root, "plugin", "package-lock.json"), "utf8"));
}

function readInstalledVersion(root, at) {
  try {
    return JSON.parse(fs.readFileSync(path.join(root, "plugin", at, "package.json"), "utf8")).version;
  } catch {
    return null;
  }
}

function isLoadable(root, name) {
  try {
    require(path.join(root, "plugin", "node_modules", name));
    return true;
  } catch {
    return false;
  }
}

function isStanding(root) {
  if (!fs.existsSync(path.join(root, "plugin", "package.json"))) return true;
  let packages;
  try {
    packages = readLock(root).packages;
  } catch {
    return false;
  }
  if (packages === null || typeof packages !== "object") return false;
  for (const [at, entry] of Object.entries(packages))
    if (at && !entry?.link && !entry?.optional && !entry?.dev && readInstalledVersion(root, at) !== entry?.version) return false;
  return Object.keys(packages[""]?.dependencies || {}).every((name) => isLoadable(root, name));
}

function isAlive(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch (err) {
    return err.code === "EPERM";
  }
}

function takeLock(lock) {
  const deadline = Date.now() + INSTALL_TIMEOUT_MS;
  for (;;) {
    try {
      fs.writeFileSync(lock, `${process.pid}\n`, { flag: "wx" });
      return null;
    } catch (err) {
      if (err.code !== "EEXIST") throw err;
    }
    const holder = Number(fs.readFileSync(lock, "utf8").trim()) || 0;
    if (!(holder > 0) || !isAlive(holder)) fs.rmSync(lock, { force: true });
    else if (Date.now() > deadline) return `pid ${holder} has held ${lock} past ${INSTALL_TIMEOUT_MS / 1000} s`;
    else sleep(LOCK_POLL_MS);
  }
}

function runInstall(root) {
  const modules = path.join(root, "plugin", "node_modules");
  if (fs.lstatSync(modules, { throwIfNoEntry: false })?.isSymbolicLink()) fs.unlinkSync(modules);
  const r = spawnSync(process.env.WFC_NPM || "npm", ["ci", "--ignore-scripts", "--prefix", "plugin"], {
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

function install(root) {
  const lock = path.join(root, "plugin", "node_modules.lock");
  const held = takeLock(lock);
  if (held !== null) return held;
  try {
    return isStanding(root) ? undefined : runInstall(root);
  } finally {
    fs.rmSync(lock, { force: true });
  }
}

function main(argv) {
  let values;
  try {
    ({ values } = parseArgs({ args: argv, strict: true, options: { check: { type: "boolean" }, root: { type: "string" } } }));
  } catch (err) {
    console.error(`plugin-deps.js: ${err.message} — usage: node plugin-deps.js [--check] [--root <dir>]`);
    return 2;
  }
  const root = values.root ? path.resolve(values.root) : __dirname;
  if (values.check) return isStanding(root) ? 0 : 1;
  try {
    if (isStanding(root)) return 0;
    const fault = install(root);
    if (fault === null) report("installed plugin/node_modules from plugin/package-lock.json");
    else if (fault !== undefined) report(`could not install them (${fault}) — run ${INSTALL}`);
  } catch (err) {
    report(`could not install them (${err.message}) — run ${INSTALL}`);
  }
  return 0;
}

if (require.main === module) process.exitCode = main(process.argv.slice(2));

module.exports = { INSTALL_TIMEOUT_MS, main };
