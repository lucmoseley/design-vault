#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

type Git = (...args: string[]) => string;
type Commit = { folder: string; adds: { folder: string; args: string[] }[]; all: boolean; paths: string[]; takesUntracked: boolean };

const HEREDOC = /<<-?[ \t]*["']?(\w+)["']?([^\n]*)\n[\s\S]*?\n[ \t]*\1\b/g;
const TOKEN = /"(?:[^"\\]|\\.)*"|'[^']*'|&&|\|\||[;|&()\n]|(?:[^\s;|&()"'\\]|\\.)+/g;
const BREAK = /^(?:&&|\|\||[;|&()\n])$/;
const TAKES_VALUE = /^--(?:message|file|author|date|template|fixup|squash|reuse-message|reedit-message|trailer)$/;
const METHOD = /^\W*Method\b.*(?:dual-agent|impeccable).*$/gm;
const IDS = /\(A: ([\w-]+) · B: ([\w-]+)\)/;
const CITED = /[\w./~-]*impeccable\/[ab]\.md/g;

function segments(command: string): string[][] {
  const found: string[][] = [[]];
  for (const token of command.replace(HEREDOC, "$2").match(TOKEN) ?? []) {
    if (BREAK.test(token)) found.push([]);
    else found.at(-1)!.push(token.replace(/^(["'])([\s\S]*)\1$/, "$2"));
  }
  return found;
}

function commitArgs(args: string[]) {
  const paths: string[] = [];
  let all = false;
  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg === "--") return { all, paths: [...paths, ...args.slice(i + 1)] };
    if (arg === "--all") all = true;
    else if (TAKES_VALUE.test(arg)) i++;
    else if (/^-[^-]/.test(arg)) {
      const [, flags, value, attached] = arg.match(/^-([^mFCct]*)([mFCct]?)(.*)$/)!;
      all ||= flags.includes("a");
      if (value && !attached) i++;
    } else if (!arg.startsWith("-") && !/^\d*[<>]/.test(arg)) paths.push(arg);
  }
  return { all, paths };
}

function commitsIn(command: string, cwd: string): Commit[] {
  const set = new Map([["HOME", os.homedir()]]);
  const expand = (text: string) => text.replace(/^~(?=\/|$)/, os.homedir()).replace(/\$\{?(\w+)\}?/g, (all, name) => set.get(name) ?? all);
  const commits: Commit[] = [];
  const adds: Commit["adds"] = [];
  let folder = cwd;
  for (const words of segments(command)) {
    for (let assigned; (assigned = words[0]?.match(/^([A-Za-z_]\w*)=(.*)$/s)); words.shift()) set.set(assigned[1], expand(assigned[2].replace(/^(["'])([\s\S]*)\1$/, "$2")));
    if (words[0] === "timeout") words.splice(0, 2);
    const [program, ...rest] = words.map(expand);
    if (program === "cd" && rest[0]) folder = path.resolve(folder, rest[0]);
    else if (program === "node" && rest[0]?.endsWith("commit-paths.js") && rest.includes("--"))
      commits.push({ folder, adds: [...adds], all: false, paths: rest.slice(rest.indexOf("--") + 1), takesUntracked: true });
    else if (program === "git") {
      let at = folder;
      while (rest[0]?.startsWith("-")) {
        const option = rest.shift();
        if (option === "-C") at = path.resolve(at, rest.shift() ?? ".");
        else if (option === "-c") rest.shift();
      }
      const [verb, ...args] = rest;
      if (verb === "add") adds.push({ folder: at, args });
      if (verb === "commit") commits.push({ folder: at, adds: [...adds], ...commitArgs(args), takesUntracked: false });
    }
  }
  return commits;
}

function gitIn(folder: string, index?: string): Git {
  const env = index ? { ...process.env, GIT_INDEX_FILE: index } : process.env;
  return (...args) => execFileSync("git", ["-C", folder, ...args], { env, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
}

const names = (out: string) => out.split("\0").filter(Boolean);

function wouldCommit({ folder, adds, all, paths, takesUntracked }: Commit, scratch: string) {
  const git = gitIn(folder);
  const root = git("rev-parse", "--show-toplevel").trim();
  const index = path.join(scratch, "index");
  const real = path.resolve(folder, git("rev-parse", "--git-path", "index").trim());
  fs.rmSync(index, { force: true });
  if (fs.existsSync(real)) fs.copyFileSync(real, index);
  const staged = gitIn(folder, index);
  const attempt = (run: Git, ...args: string[]) => {
    try {
      run(...args);
    } catch {
      console.error(`round-commit-guard: \`git ${args.join(" ")}\` would fail, so what it adds goes unchecked`);
    }
  };
  for (const add of adds) if (gitIn(add.folder)("rev-parse", "--show-toplevel").trim() === root) attempt(gitIn(add.folder, index), "add", ...add.args);
  if (all) staged("add", "-u");
  let head: string;
  try {
    head = git("rev-parse", "--verify", "HEAD^{tree}").trim();
  } catch {
    head = git("hash-object", "-t", "tree", "/dev/null").trim();
  }
  if (paths.length) {
    if (takesUntracked) attempt(staged, "add", "--", ...paths);
    const taken = names(staged("ls-files", "-z", "--full-name", "--", ...paths));
    staged("read-tree", head);
    if (taken.length) attempt(gitIn(root, index), "add", "-A", "--", ...taken);
  }
  return { root, head, tree: staged("write-tree").trim() };
}

function readCandidateFolders(folder: string): string[] {
  const assessed = (at: string) => fs.existsSync(path.join(at, "impeccable"));
  if (assessed(folder)) return [folder];
  const round = path.join(folder, "gate", "gate-round.json");
  if (fs.existsSync(round)) {
    try {
      return Object.keys(JSON.parse(fs.readFileSync(round, "utf8")).pages).map((name) => path.join(folder, name));
    } catch {
      console.error(`round-commit-guard: ${round} will not read, so candidates come from the folders`);
    }
  }
  return fs.readdirSync(folder).map((name) => path.join(folder, name)).filter(assessed);
}

function faults(commit: Commit, scratch: string): string[] {
  const { root, head, tree } = wouldCommit(commit, scratch);
  const git = gitIn(root);
  const held = new Set(names(git("ls-tree", "-r", "-z", "--name-only", tree)));
  const changed = names(git("diff-tree", "-r", "-z", "--name-only", "--diff-filter=d", head, tree)).filter((file) => !/(^|\/)(gate|\.impeccable)\//.test(file));
  const has = (file: string) => held.has(path.relative(root, file));
  const missing = (folders: string[]) => folders.flatMap((at) => ["a.md", "b.md"].map((name) => path.join(at, "impeccable", name))).filter((file) => !has(file));
  const found: string[] = [];
  const owed = new Set(missing(changed.filter((file) => /(^|\/)impeccable\/[ab]\.md$/.test(file)).map((file) => path.resolve(root, file, "../.."))));
  for (const report of changed.filter((file) => file.endsWith(".md"))) {
    const text = git("show", `${tree}:${report}`).replaceAll("`", "");
    const lines = text.match(METHOD);
    const folder = path.dirname(path.join(root, report));
    if (!lines && !path.basename(report).startsWith("whole-page")) continue;
    const candidates = fs.existsSync(folder) ? readCandidateFolders(folder) : [];
    if (!lines && !candidates.some((at) => fs.existsSync(path.join(at, "impeccable")))) continue;
    for (const file of missing(candidates.length ? candidates : [folder])) owed.add(file);
    if (!lines) continue;
    const pairs = lines.map((line) => line.match(IDS));
    if (pairs.includes(null)) found.push(`${report}: its Method line does not read \`Method: dual-agent (A: <id> · B: <id>)\` with the ids impeccable/a.id and b.id hold`);
    for (const [side, group] of [["a", 1], ["b", 2]] as const) {
      const recorded = candidates.map((at) => path.join(at, "impeccable", `${side}.id`)).filter((file) => fs.existsSync(file)).map((file) => fs.readFileSync(file, "utf8").trim());
      for (const pair of pairs) if (pair && recorded.length && !recorded.includes(pair[group])) found.push(`${report}: ${pair[group]} is not the id impeccable/${side}.id holds`);
    }
    const above = [folder];
    while (above.at(-1) !== root) above.push(path.dirname(above.at(-1)!));
    for (const cited of new Set(text.match(CITED))) if (!above.some((at) => has(path.resolve(at, cited)))) found.push(`${report}: it cites ${cited}, which the commit does not hold`);
  }
  if (owed.size) found.push(`the commit does not hold ${[...owed].map((file) => path.relative(root, file)).join(" or ")}`);
  return found;
}

function judge(input: string): void {
  let payload: { cwd?: string; tool_input?: { command?: string } };
  try {
    payload = JSON.parse(input);
  } catch {
    console.error("round-commit-guard: the payload will not read, so this commit goes unchecked");
    return;
  }
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "round-commit-guard-"));
  try {
    const why = commitsIn(payload.tool_input?.command ?? "", payload.cwd ?? process.cwd()).flatMap((commit) => {
      try {
        return faults(commit, scratch);
      } catch (error) {
        console.error(`round-commit-guard: the commit in ${commit.folder} goes unchecked: ${(error as Error).message.split("\n")[0]}`);
        return [];
      }
    });
    if (why.length) console.log(`This round cannot be committed. ${[...new Set(why)].join("; ")}. Keep both of impeccable's reports in the candidate's impeccable/ folder (design-round references/gate-check.md §3) and commit them with the merged report.`);
  } finally {
    fs.rmSync(scratch, { recursive: true, force: true });
  }
}

judge(fs.readFileSync(0, "utf8"));
