"use strict";
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");
const { MAX_BUFFER } = require("../git-read.js");

const ROOT = path.join(__dirname, "..");
const SELF = "test/select-suites.js";
const GIT_ABBREV = 7;
const RUNNER = new Set(["test/all.sh", "test/select-suites.js", "package.json", "package-lock.json"]);
const MUST_BE_READ = /^(test\/|plugin\/(.+\/)?scripts\/)/;
const PART = String.raw`(?:"[\w.@+/-]+"|'[\w.@+/-]+')`;
const RUN_OF_PARTS = new RegExp(String.raw`${PART}(?:\s*,\s*${PART})*`, "g");
const PY_IMPORT = /^(?:import|from)\s+(\w+)/gm;
// #1029
const SCANNED = new Map([["python3 test/siblings.test.py", /^test\/.+\.py$/]]);

const isCode = (rel) => /\.(py|js|sh)$/.test(rel);

const posixUnder = (dir, rels) => rels.map((rel) => path.posix.join(dir, rel.split(path.sep).join("/")));
const WORK_TREE = {
  isPath: (rel) => fs.existsSync(path.join(ROOT, rel)),
  isFile: (rel) => WORK_TREE.isPath(rel) && fs.statSync(path.join(ROOT, rel)).isFile(),
  read: (rel) => fs.readFileSync(path.join(ROOT, rel), "utf8"),
  filesUnder: (dir) => posixUnder(dir, fs.readdirSync(path.join(ROOT, dir), { recursive: true })),
  testFiles: () => posixUnder("test", fs.readdirSync(path.join(ROOT, "test"), { recursive: true })),
};

function readCommitTree(rev) {
  const git = (args, input) => execFileSync("git", args, { cwd: ROOT, input, maxBuffer: MAX_BUFFER });
  const blobs = git(["ls-tree", "-r", "-z", "--full-tree", rev]).toString("utf8").split("\0")
    .map((entry) => entry.match(/^\d+ blob (\w+)\t(.+)$/s)).filter(Boolean).map(([, sha, rel]) => ({ sha, rel }));
  const files = blobs.map((b) => b.rel);
  const fileSet = new Set(files);
  const dirs = new Set(files.flatMap((f) => f.split("/").slice(0, -1).map((_, i, parts) => parts.slice(0, i + 1).join("/"))));
  const code = blobs.filter((b) => isCode(b.rel));
  const batch = git(["cat-file", "--batch"], code.map((b) => `${b.sha}\n`).join(""));
  const texts = new Map();
  let at = 0;
  for (const { rel: f } of code) {
    const eol = batch.indexOf(10, at);
    const size = Number(batch.toString("utf8", at, eol).split(" ")[2]);
    texts.set(f, batch.toString("utf8", eol + 1, eol + 1 + size));
    at = eol + 1 + size + 1;
  }
  const filesUnder = (dir) => files.filter((f) => f.startsWith(`${dir}/`));
  return {
    isPath: (rel) => fileSet.has(rel) || dirs.has(rel),
    isFile: (rel) => fileSet.has(rel),
    read: (rel) => texts.get(rel),
    filesUnder,
    testFiles: () => filesUnder("test"),
  };
}

function pathsNamedIn(tree, file) {
  const out = [];
  const text = tree.read(file);
  if (file.endsWith(".py")) {
    for (const [, name] of text.matchAll(PY_IMPORT)) {
      const beside = path.posix.join(path.posix.dirname(file), name);
      const rel = `${beside}.py`;
      if (rel !== file && tree.isFile(rel)) out.push({ rel, lone: false });
      if (tree.isFile(`${beside}/__init__.py`)) out.push({ rel: beside, lone: false });
    }
  }
  for (const [run] of text.matchAll(RUN_OF_PARTS)) {
    const parts = [...run.matchAll(/["']([^"']+)["']/g)].map((m) => m[1]);
    const lone = parts.length === 1 && !parts[0].includes("/");
    const bases = [path.posix.dirname(file), "."];
    for (const base of bases) {
      const rel = path.posix.join(base, ...parts).replace(/\/+$/, "");
      if (rel === "." || rel.startsWith("..") || file.startsWith(`${rel}/`) || !tree.isPath(rel)) continue;
      if (lone && base === "." && !tree.isFile(rel)) continue;
      out.push({ rel, lone });
      break;
    }
  }
  return out;
}

function reads(tree, namedIn, entries) {
  const seen = new Set(entries);
  const followed = new Set();
  const queue = [...entries];
  while (queue.length) {
    const file = queue.shift();
    if (file === SELF || followed.has(file) || !tree.isPath(file)) continue;
    followed.add(file);
    if (!tree.isFile(file)) {
      queue.push(...tree.filesUnder(file).filter(isCode));
      continue;
    }
    if (!isCode(file)) continue;
    for (const { rel, lone } of namedIn(file)) {
      if (seen.has(rel)) continue;
      seen.add(rel);
      if (!lone || tree.isFile(rel)) queue.push(rel);
    }
  }
  return seen;
}

const isCoveredBy = (read, p) => [...read].some((r) => p === r || p.startsWith(`${r}/`));
const isPlacedBy = (read, p) => read.has(p) || [...read].some((r) => r.startsWith("test/") && p.startsWith(`${r}/`));

function entries(tree, suite) {
  const words = suite.split(/\s+/).filter(tree.isFile);
  if (words.length) return words;
  return tree.testFiles().filter((rel) => rel.endsWith(".js"));
}

const REGISTRY = /^registry='([^']*)'$/m;
const registryLines = (text) => text.match(REGISTRY)[1].split("\n");
const suiteOf = (line) => line.split("\t")[0];

function registryChange(before, after) {
  if (before == null || after == null || !REGISTRY.test(before) || !REGISTRY.test(after)) return null;
  if (before.replace(REGISTRY, "") !== after.replace(REGISTRY, "")) return null;
  const had = new Set(registryLines(before));
  return registryLines(after).filter((l) => !had.has(l)).map(suiteOf);
}

const readingOnce = (tree) => {
  const named = new Map();
  return (file) => named.get(file) ?? named.set(file, pathsNamedIn(tree, file)).get(file);
};

function plan(suites, staged, side = {}, namedNow = readingOnce(WORK_TREE)) {
  const changed = staged.filter((p) => RUNNER.has(p));
  const relisted = changed.length === 1 && changed[0] === "test/all.sh" ? registryChange(side.before, side.after) : null;
  if (changed.length && !relisted) return { all: `${changed[0]} is staged, and it decides which suites run` };
  const readIn = (tree, namedIn, listed) => new Map(listed.map((s) => [s, reads(tree, namedIn, entries(tree, s))]));
  const readToday = readIn(WORK_TREE, namedNow, suites);
  const gone = new Set(side.gone ?? []);
  const sideSuites = side.before != null && REGISTRY.test(side.before) ? registryLines(side.before).map(suiteOf) : [];
  const treeAtSide = gone.size ? readCommitTree(side.rev) : null;
  const readAtSide = treeAtSide && readIn(treeAtSide, readingOnce(treeAtSide), sideSuites);
  const readFor = (p) => (gone.has(p) ? readAtSide : readToday);
  const stray = staged.find((p) => MUST_BE_READ.test(p) && ![...readFor(p).values()].some((r) => isPlacedBy(r, p)));
  if (stray) return { all: `${stray} is staged, and no suite is known to read it` };
  return {
    suites: suites.map((suite) => ({
      suite,
      why: !suite.startsWith("python3 ") || relisted?.includes(suite) || staged.some((p) => SCANNED.get(suite)?.test(p) || isCoveredBy(readFor(p).get(suite) ?? new Set(), p))
        ? null
        : `none of the ${staged.length} staged file(s) is one it reads`,
    })),
  };
}

function planSides(suites, sides, after) {
  const namedNow = readingOnce(WORK_TREE);
  const plans = sides.map((side) => ({ label: side.label, ...plan(suites, side.staged, { ...side, after }, namedNow) }));
  const choosing = plans.filter((p) => !p.all);
  if (!choosing.length) return { all: plans[0].all };
  return {
    suites: suites.map((suite, i) => {
      const skipped = choosing.find((p) => p.suites[i].why);
      return { suite, why: skipped ? (plans.length > 1 ? `against ${skipped.label}, ${skipped.suites[i].why}` : skipped.suites[i].why) : null };
    }),
  };
}

if (process.argv[2] === "--select") {
  const readCopy = (file) => (file && fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null);
  const dir = process.env.VAULT_SIDES_DIR ?? "";
  const sides = (process.env.VAULT_SIDES ?? "").split(" ").filter(Boolean).map((name) => ({
    label: name === "HEAD" ? name : name.slice(0, GIT_ABBREV),
    rev: name,
    staged: fs.readFileSync(path.join(dir, `${name}.paths`), "utf8").split("\n").filter(Boolean),
    gone: fs.readFileSync(path.join(dir, `${name}.gone`), "utf8").split("\n").filter(Boolean),
    before: readCopy(path.join(dir, `${name}.head`)),
  }));
  if (!sides.length) throw new Error("select-suites.js: VAULT_SIDES names no side to judge the commit against");
  const p = planSides(process.argv.slice(3), sides, readCopy(process.env.VAULT_RUNNER_STAGED));
  if (p.all) console.log(`all\t${p.all}`);
  else for (const { suite, why } of p.suites) console.log(why ? `skip\t${suite}\t${why}` : `run\t${suite}`);
}

module.exports = { plan, planSides };
