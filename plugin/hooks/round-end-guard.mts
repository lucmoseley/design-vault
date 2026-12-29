#!/usr/bin/env node
/**
 * Usage: printf '%s' "$hook_payload_json" | node round-end-guard.mts
 *
 * Prints why a session may not end its turn, or nothing where it may. The session owes each round its owed file names
 * (round-record.mts): a comment on the round's ticket carrying `<!-- round-record: <owner>/<repo>#<n> r<n>: … -->`, and,
 * once that record's Pick or Look line is filled, a row for the round in data/round-log.jsonl. It lets the turn end
 * while a background task runs, and on a final message with a line that opens `failed:`.
 */
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { ANSWER, EMPTY_ANSWER, loggedRows, owedFile } from "./round-record.mts";
import type { Row } from "./round-record.mts";

function commentsOf(ticket: string): string[] {
  const [repo, number] = ticket.split("#");
  // guess, #986: one slow page of comments
  const out = execFileSync("gh", ["api", `repos/${repo}/issues/${number}/comments`, "--paginate", "--jq", ".[].body | @json"], { encoding: "utf8", timeout: 30_000 });
  return out.split("\n").filter(Boolean).map((line) => JSON.parse(line).replace(/\r/g, ""));
}

function owes({ ticket, round }: Row): string | null {
  const records = commentsOf(ticket).filter((body) => body.includes(`<!-- round-record: ${ticket} r${round}:`));
  if (!records.length) return `${ticket} round ${round} has no round record on its ticket`;
  const answered = records.some((body) => ANSWER.test(body) && !EMPTY_ANSWER.test(body));
  if (answered && !loggedRows("round-log.jsonl", ticket).some((row) => row.round === round))
    return `${ticket} round ${round} has his answer in its record and no row in data/round-log.jsonl`;
  return null;
}

const payload = JSON.parse(fs.readFileSync(0, "utf8"));
const file = owedFile(payload.session_id);
const gaveUp = /^failed:/m.test(payload.last_assistant_message ?? "");
if (fs.existsSync(file) && !gaveUp && !payload.background_tasks?.length) {
  const owed: Row[] = fs.readFileSync(file, "utf8").split("\n").filter(Boolean).map((line) => JSON.parse(line));
  const rounds = [...new Map(owed.map((row) => [`${row.ticket} ${row.round}`, row])).values()];
  const faults = rounds.map((row) => {
    try {
      return owes(row);
    } catch (error) {
      return `${row.ticket} round ${row.round} could not be checked: ${(error as Error).message.split("\n")[0]}`;
    }
  });
  const why = faults.filter(Boolean);
  if (why.length)
    console.log(`Critics ran on a design round in this session, so it cannot end yet: ${why.join("; ")}. Post the round record on the ticket as design-round §3 gives it, with the round-record line plain-critic.py log prints; once his answer is in it, append the round's row to data/round-log.jsonl in a worktree of ~/design-vault (§3 step 5). Where neither can be done, end with a line that opens \`failed:\` saying why.`);
}
