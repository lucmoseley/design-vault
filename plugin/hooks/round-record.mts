import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";

export type Row = { ticket: string; round: number; candidate?: string; folder?: string; blocks?: number };

export const HOME = os.homedir();
export const VAULT = path.join(HOME, "design-vault");
export const EMPTY_ANSWER = /^[ \t>|*-]*\*\*(?:Pick|Look)\b[ \t]*:?\*\*[ \t|:—–-]*(?:[_(*]+[^)_*\n]*[_)*]+)?[ \t|.]*["']?$/m;
export const ANSWER = /^[ \t>|*-]*\*\*(?:Pick|Look)\b/m;
export const isAnswered = (body: string) => ANSWER.test(body) && !EMPTY_ANSWER.test(body);
export const MARKER = /<!-- round-record: ([\w.-]+\/[\w.-]+#\d+) r(\d+): ([^>]*?) -->/;

export function readLoggedRows(name: string, ticket: string): Row[] {
  const trees = path.join(VAULT, ".claude", "worktrees");
  const vaults = [VAULT, ...(fs.existsSync(trees) ? fs.readdirSync(trees).map((tree) => path.join(trees, tree)) : [])];
  const logs = vaults.map((vault) => path.join(vault, "data", name)).filter((log) => fs.existsSync(log));
  let landed = "";
  try {
    // #986
    landed = execFileSync("git", ["-C", VAULT, "show", `origin/main:data/${name}`], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
  } catch {}
  const lines = [landed, ...logs.map((log) => fs.readFileSync(log, "utf8"))].flatMap((text) => text.split("\n"));
  return lines.filter((line) => line.includes(JSON.stringify(ticket))).map((line) => JSON.parse(line));
}

export const owedFile = (session: string) => path.join(HOME, ".claude", "design-round-owed", `${session.replace(/[^\w-]/g, "_")}.jsonl`);

export function owe(session: string, ticket: string, round: number): void {
  const file = owedFile(session);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.appendFileSync(file, `${JSON.stringify({ ticket, round })}\n`);
}
