#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { caught, commandFolders, FILE } from "./command-folders.mts";

const COMMITS = /\bgit\s+(?:(?:-[Cc]\s+\S+|--?[\w-]+(?:=\S+)?)\s+)*commit\b/;
const GIT_FOLDER = new RegExp(String.raw`\bgit\s+-C\s+${FILE}`, "g");
const METHOD = /^\W*Method\W+dual-agent.*$/gm;
const IDS = /\(A: ([\w-]+) · B: ([\w-]+)\)/;
const CITED = /[\w./~-]*impeccable\/[ab]\.md/g;

const git = (cwd: string, ...args: string[]) => execFileSync("git", ["-C", cwd, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).split("\0").filter(Boolean);

function rootOf(folder: string): string | null {
  try {
    return execFileSync("git", ["-C", folder, "rev-parse", "--show-toplevel"], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
  } catch {
    return null;
  }
}

function candidates(folder: string): string[] {
  const assessed = (at: string) => fs.existsSync(path.join(at, "impeccable"));
  if (assessed(folder)) return [folder];
  const round = path.join(folder, "gate", "gate-round.json");
  if (fs.existsSync(round)) return Object.keys(JSON.parse(fs.readFileSync(round, "utf8")).pages).map((name) => path.join(folder, name));
  const inside = fs.readdirSync(folder).map((name) => path.join(folder, name)).filter(assessed);
  return inside.length ? inside : [folder];
}

function faults(root: string, report: string, held: Set<string>): string[] {
  const text = fs.readFileSync(path.join(root, report), "utf8").replaceAll("`", "");
  const lines = text.match(METHOD);
  if (!lines) return [];
  const folder = path.dirname(path.join(root, report));
  const above = [folder];
  while (above.at(-1) !== root) above.push(path.dirname(above.at(-1)!));
  const has = (file: string) => held.has(path.relative(root, file));
  const found: string[] = [];
  if (!lines.every((line) => IDS.test(line))) found.push("its Method line does not read `Method: dual-agent (A: <id> · B: <id>)` with the ids impeccable/a.id and b.id hold");
  for (const cited of new Set(text.match(CITED))) if (!above.some((at) => has(path.resolve(at, cited)))) found.push(`it cites ${cited}, which the commit does not hold`);
  const owed = candidates(folder).flatMap((at) => ["a.md", "b.md"].map((name) => path.join(at, "impeccable", name))).filter((file) => !has(file));
  if (owed.length) found.push(`the commit does not hold ${owed.map((file) => path.relative(root, file)).join(" or ")}`);
  return found.map((fault) => `${report}: ${fault}`);
}

function refusals(root: string): string[] {
  const changed = git(root, "ls-files", "-z", "--modified", "--others", "--exclude-standard");
  const staged = git(root, "diff", "--cached", "--name-only", "-z");
  const held = new Set(git(root, "ls-files", "-z"));
  const reports = [...new Set([...changed, ...staged])].filter((file) => file.endsWith(".md") && !/(^|\/)gate\//.test(file) && fs.existsSync(path.join(root, file)));
  return reports.flatMap((report) => faults(root, report, held));
}

const payload = JSON.parse(fs.readFileSync(0, "utf8"));
const command: string = payload.tool_input?.command ?? "";
if (COMMITS.test(command)) {
  const { folders, expand } = commandFolders(command, payload.cwd ?? process.cwd());
  const named = caught(command, [GIT_FOLDER]).map((name) => path.resolve(folders.at(-1)!, expand(name)));
  const roots = new Set((named.length ? named : [folders.at(-1)!]).map(rootOf).filter((root) => root !== null));
  const why = [...roots].flatMap(refusals);
  if (why.length) console.log(`This round cannot be committed. ${why.join("; ")}. Keep both of impeccable's reports in the candidate's impeccable/ folder (design-round references/gate-check.md §3) and \`git add\` them in a command of their own before committing.`);
}
