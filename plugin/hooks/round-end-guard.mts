#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { ANSWER, isAnswered, owedFile, readLoggedRows } from "./round-record.mts";
import type { Row } from "./round-record.mts";

// guess, #986
const GH_MS = 10_000;
// guess, #986
const BLOCK_CAP = 5;

function readComments(ticket: string): string[] {
  const [repo, number] = ticket.split("#");
  const out = execFileSync(process.env.WFC_GH || "gh", ["api", `repos/${repo}/issues/${number}/comments`, "--paginate", "--jq", ".[].body | @json"], { encoding: "utf8", timeout: GH_MS });
  return out.split("\n").filter(Boolean).map((line) => JSON.parse(line).replace(/\r/g, ""));
}

function faultOf({ ticket, round, folder }: Row): string | null {
  const blocked = folder ? path.join(folder, "blocked.md") : "";
  if (blocked && fs.existsSync(blocked) && /^[ \t>*-]*\*{0,2}Answer\b[\s*:]*$/m.test(fs.readFileSync(blocked, "utf8"))) return null;
  const records = readComments(ticket).filter((body) => body.includes(`<!-- round-record: ${ticket} r${round}:`));
  if (!records.length) return `${ticket} round ${round} has no round record on its ticket`;
  if (!records.some((body) => ANSWER.test(body))) return `${ticket} round ${round}'s record has no Pick or Look line`;
  if (records.some(isAnswered) && !readLoggedRows("round-log.jsonl", ticket).some((row) => row.round === round))
    return `${ticket} round ${round} has his answer in its record and no row in data/round-log.jsonl`;
  return null;
}

function readOwed(file: string): Row[] {
  const rows = new Map<string, Row>();
  for (const line of fs.readFileSync(file, "utf8").split("\n").filter(Boolean)) {
    try {
      const row: Row = JSON.parse(line);
      const key = `${row.ticket} ${row.round}`;
      rows.set(key, { ...rows.get(key), ...row });
    } catch {
      console.error(`round-end-guard: ${file} holds a line that is not JSON`);
    }
  }
  return [...rows.values()];
}

const payload = JSON.parse(fs.readFileSync(0, "utf8"));
const file = owedFile(payload.session_id);
const gaveUp = /^failed:/m.test(payload.last_assistant_message ?? "");
const running = (payload.background_tasks ?? []).some((task: { type?: string; command?: string }) => task.type !== "shell" || /critic/.test(task.command ?? ""));
if (fs.existsSync(file) && !gaveUp && !running) {
  const kept: Row[] = [];
  const why: string[] = [];
  for (const row of readOwed(file)) {
    let fault: string | null;
    try {
      fault = faultOf(row);
    } catch (error) {
      fault = `${row.ticket} round ${row.round} could not be checked: ${(error as Error).message.split("\n")[0]}`;
    }
    const blocks = (row.blocks ?? 0) + 1;
    if (!fault) continue;
    if (blocks > BLOCK_CAP) {
      console.error(`round-end-guard: letting go after ${BLOCK_CAP} blocks: ${fault}`);
      continue;
    }
    why.push(fault);
    kept.push({ ...row, blocks });
  }
  if (kept.length) fs.writeFileSync(file, kept.map((row) => `${JSON.stringify(row)}\n`).join(""));
  else fs.rmSync(file);
  if (why.length)
    console.log(`Critics ran on a design round in this session, so it cannot end yet: ${why.join("; ")}. Post the round record on the ticket as design-round §3 gives it, with the round-record line plain-critic.py log prints; once his answer is in it, append the round's row to data/round-log.jsonl in a worktree of ~/design-vault (§3 step 5). Where neither can be done, end with a line that opens \`failed:\` saying why.`);
}
