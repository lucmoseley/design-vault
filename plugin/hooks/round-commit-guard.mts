#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

type Git = (...args: string[]) => string;
type Commit = { folder: string; steps: { folder: string; args: string[] }[]; all: boolean; paths: string[]; takesUntracked: boolean };

const HEREDOC = /<<-?[ \t]*["']?(\w+)["']?([^\n]*)\n[\s\S]*?\n[ \t]*\1\b/g;
const WORD = String.raw`(?:"(?:[^"\\]|\\[\s\S])*"|'[^']*'|\\.|[^\s;|&()<>"'\\])+`;
const TOKEN = new RegExp(String.raw`(?<![^\s;&|(])#[^\n]*|\d*(?:&>>?|>>|>\||<<<|>|<)&?[ \t]*(?:${WORD})?|&&|\|\||[;|&()\n]|${WORD}`, "g");
const BREAK = /^(?:&&|\|\||[;|&\n])$/;
const DROPPED = /^(?:#|\d*[<>]|&>)/;
const WRAPPER = /^(?:then|do|else|\{|!|time|env|timeout|\d+[smhd]?|-.*)$/;
const TAKES_VALUE = /^--(?:message|file|author|date|template|fixup|squash|reuse-message|reedit-message|trailer)$/;
const METHOD = /^\W*Method\W+dual-agent.*$/gm;
const METHOD_PATH = /^\W*Method\b.*impeccable\/.*$/gm;
const IDS = /\(A: ([\w-]+) · B: ([\w-]+)\)/;
const CITED = /[\w./~-]*impeccable\/[ab]\.md/g;
const UNRESOLVED = /[$`]/;

const unquote = (word: string) => word.replace(/"((?:[^"\\]|\\[\s\S])*)"|'([^']*)'|\\([\s\S])/g, (_, double, single, escaped) => double?.replace(/\\(["\\$`])/g, "$1") ?? single ?? escaped);

function segments(command: string): string[][] {
  const found: string[][] = [[]];
  for (const token of command.replace(/\\\n/g, "").replace(HEREDOC, "$2").match(TOKEN) ?? []) {
    if (token === "(" || token === ")") found.push([token], []);
    else if (BREAK.test(token)) found.push([]);
    else if (!DROPPED.test(token)) found.at(-1)!.push(token);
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
    } else if (!arg.startsWith("-")) paths.push(arg);
  }
  return { all, paths };
}

function indexStep(verb: string, args: string[]): string[] | null {
  if (verb === "add") return ["add", ...args];
  if (verb === "rm" && args.includes("--cached")) return ["rm", ...args];
  if (verb === "restore" && (args.includes("--staged") || args.includes("-S")) && !args.includes("--worktree") && !args.includes("-W")) return ["restore", ...args];
  if (verb !== "reset" || args.some((arg) => /^--(?:hard|soft|merge|keep)$/.test(arg))) return null;
  const paths = args.filter((arg) => arg !== "-q" && arg !== "--" && arg !== "HEAD");
  return ["restore", "--staged", "--", ...(paths.length ? paths : ["."])];
}

function commitsIn(command: string, cwd: string): Commit[] {
  const set = new Map([["HOME", os.homedir()]]);
  const expand = (word: string) => {
    if (/^'[^']*'$/.test(word)) return unquote(word);
    const bare = unquote(word).replace(/\$\{?(\w+)\}?/g, (all, name) => set.get(name) ?? all);
    return word.startsWith("~") ? bare.replace(/^~(?=\/|$)/, os.homedir()) : bare;
  };
  const commits: Commit[] = [];
  const steps: Commit["steps"] = [];
  const outer: string[] = [];
  let folder = cwd;
  for (const words of segments(command)) {
    if (words[0] === "(") outer.push(folder);
    if (words[0] === ")") folder = outer.pop() ?? folder;
    for (let assigned; (assigned = words[0]?.match(/^([A-Za-z_]\w*)=(.*)$/s)); words.shift()) set.set(assigned[1], expand(assigned[2]));
    while (words.length && WRAPPER.test(words[0])) words.shift();
    const [program, ...rest] = words.map(expand);
    if (program === "cd" && rest[0] && !UNRESOLVED.test(rest[0])) folder = path.resolve(folder, rest[0]);
    else if (program === "node" && rest[0]?.endsWith("commit-paths.js") && rest.includes("--"))
      commits.push({ folder, steps: [...steps], all: false, paths: rest.slice(rest.indexOf("--") + 1), takesUntracked: true });
    else if (program === "git") {
      let at = folder;
      while (rest[0]?.startsWith("-")) {
        const option = rest.shift();
        if (option === "-C") at = path.resolve(at, rest.shift() ?? ".");
        else if (option === "-c") rest.shift();
      }
      const [verb, ...args] = rest;
      const step = indexStep(verb, args);
      if (step) steps.push({ folder: at, args: step });
      if (verb === "commit" && !args.includes("--dry-run")) commits.push({ folder: at, steps: [...steps], ...commitArgs(args), takesUntracked: false });
    }
  }
  return commits;
}

function gitIn(folder: string, index?: string): Git {
  const env = { ...process.env, GIT_GLOB_PATHSPECS: "1", ...(index && { GIT_INDEX_FILE: index }) };
  return (...args) => execFileSync("git", ["-C", folder, ...args], { env, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
}

const names = (out: string) => out.split("\0").filter(Boolean);

function wouldCommit({ folder, steps, all, paths, takesUntracked }: Commit, scratch: string) {
  const git = gitIn(folder);
  const root = git("rev-parse", "--show-toplevel").trim();
  const index = path.join(scratch, "index");
  const real = path.resolve(folder, git("rev-parse", "--git-path", "index").trim());
  fs.rmSync(index, { force: true });
  if (fs.existsSync(real)) fs.copyFileSync(real, index);
  const staged = gitIn(folder, index);
  const attempt = (run: Git, args: string[]) => {
    try {
      run(...args);
    } catch {
      console.error(`round-commit-guard: \`git ${args.join(" ")}\` would fail, so what it stages goes unchecked`);
    }
  };
  if ([...paths, ...steps.flatMap((step) => step.args)].some((arg) => UNRESOLVED.test(arg))) throw new Error("it stages a name only the shell can resolve");
  for (const step of steps) if (gitIn(step.folder)("rev-parse", "--show-toplevel").trim() === root) attempt(gitIn(step.folder, index), step.args);
  if (all) staged("add", "-u");
  const resolve = (name: string) => {
    try {
      return git("rev-parse", "--verify", "-q", name).trim();
    } catch {
      return null;
    }
  };
  const head = resolve("HEAD^{tree}") ?? git("hash-object", "-t", "tree", "/dev/null").trim();
  if (paths.length) {
    if (takesUntracked) attempt(staged, ["add", "--", ...paths]);
    const taken = names(staged("ls-files", "-z", "--full-name", "--", ...paths));
    staged("read-tree", head);
    if (taken.length) attempt(gitIn(root, index), ["add", "-A", "--", ...taken]);
  }
  return { root, bases: [head, resolve("MERGE_HEAD^{tree}")].filter((base) => base !== null), tree: staged("write-tree").trim() };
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

function idFaults(report: string, lines: string[], candidates: string[]): string[] {
  const pairs = lines.map((line) => line.match(IDS));
  if (pairs.includes(null)) return [`${report}: its Method line does not read \`Method: dual-agent (A: <id> · B: <id>)\` with the ids impeccable/a.id and b.id hold`];
  return (["a", "b"] as const).flatMap((side, at) => {
    const recorded = candidates.map((folder) => path.join(folder, "impeccable", `${side}.id`)).filter((file) => fs.existsSync(file)).map((file) => fs.readFileSync(file, "utf8").trim());
    const wrong = recorded.length ? pairs.map((pair) => pair![at + 1]).filter((id) => !recorded.includes(id)) : [];
    return wrong.map((id) => `${report}: ${id} is not the id impeccable/${side}.id holds`);
  });
}

function citedFaults(root: string, report: string, text: string, has: (file: string) => boolean): string[] {
  const above = [path.dirname(path.join(root, report))];
  while (above.at(-1) !== root) above.push(path.dirname(above.at(-1)!));
  const lost = [...new Set(text.match(CITED))].filter((cited) => !above.some((at) => has(path.resolve(at, cited))));
  return lost.map((cited) => `${report}: it cites ${cited}, which the commit does not hold`);
}

function faults(commit: Commit, scratch: string): string[] {
  const { root, bases, tree } = wouldCommit(commit, scratch);
  const git = gitIn(root);
  const held = new Set(names(git("ls-tree", "-r", "-z", "--name-only", tree)));
  const differ = bases.map((base) => names(git("diff-tree", "-r", "-z", "--name-only", base, tree)));
  const changed = differ[0].filter((file) => differ.every((from) => from.includes(file)) && !/(^|\/)(gate|\.impeccable)\//.test(file));
  const has = (file: string) => held.has(path.relative(root, file));
  const pair = (folder: string) => ["a.md", "b.md"].map((name) => path.join(folder, "impeccable", name));
  const missing = (folders: string[]) => folders.flatMap(pair).filter((file) => !has(file));
  const halves = changed.filter((file) => /(^|\/)impeccable\/[ab]\.md$/.test(file)).map((file) => path.resolve(root, file, "../.."));
  const owed = new Set(missing(halves.filter((folder) => pair(folder).some(has))));
  const found: string[] = [];
  for (const report of changed.filter((file) => file.endsWith(".md") && held.has(file))) {
    const text = git("show", `${tree}:${report}`).replaceAll("`", "");
    const wholePage = path.basename(report).startsWith("whole-page");
    const lines = text.match(METHOD) ?? (wholePage ? text.match(METHOD_PATH) : null);
    if (!lines && !wholePage) continue;
    found.push(...citedFaults(root, report, text, has));
    const folder = path.dirname(path.join(root, report));
    const candidates = fs.existsSync(folder) ? readCandidateFolders(folder) : [];
    if (!lines && !candidates.some((at) => fs.existsSync(path.join(at, "impeccable")))) continue;
    for (const file of missing(candidates.length ? candidates : [folder])) owed.add(file);
    if (lines) found.push(...idFaults(report, [...lines], candidates));
  }
  if (owed.size) found.push(`the commit does not hold ${[...owed].map((file) => path.relative(root, file)).join(" or ")}`);
  return found;
}

function judge(input: string): void {
  const payload = JSON.parse(input);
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
    if (why.length) console.log(`This round cannot be committed. ${[...new Set(why)].join("; ")}. Keep both of impeccable's reports in the candidate's impeccable/ folder (design-round references/gate-check.md §3) and commit them with the merged report. Where an earlier step of this command makes those files, run it first, then commit.`);
  } finally {
    fs.rmSync(scratch, { recursive: true, force: true });
  }
}

try {
  judge(fs.readFileSync(0, "utf8"));
} catch (error) {
  console.error(`round-commit-guard: this commit goes unchecked: ${(error as Error).message.split("\n")[0]}`);
}
