#!/usr/bin/env node
/**
 * Usage: printf '%s' "$hook_payload_json" | node round-record-guard.mts
 *
 * Prints why a `gh` command may not post its body, or nothing where it may. It refuses a round record, blind or a round
 * of one's, while a candidate in it has no row in data/plain-critic-log.jsonl, in ~/design-vault or in a worktree under
 * its .claude/worktrees/, where a row waits to land. A round record is a body
 * with an empty **Pick** or **Look** line, or with the line plain-critic.py log prints,
 * `<!-- round-record: <owner>/<repo>#<n> r<n>: <candidate>, … -->`; without that line it is refused too. Its candidates
 * are those the line names and those that open a row of a table whose first column is Candidate or Name, save one marked
 * `(round <n>)` for another round.
 *
 * The body is the command's own text and each file it names after --body-file, -F, --input or body=@, or reads by
 * `$(cat <file>)`, `cat <file> | gh` or `< <file>`. A name may hold ~, $HOME or a variable the command sets, and is
 * looked for in the session's folder and each folder the command moves to. Where a file it names is in none of them, it
 * says so on stderr and judges the rest.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

type Row = { ticket: string; round: number; candidate: string };

const HOME = os.homedir();
const VAULT = path.join(HOME, "design-vault");
const FILE = String.raw`["']?([^\s"';|&)<>=]+)`;
const POSTS = /\bgh\s+(?:-\S+\s+\S+\s+)?(?:(?:issue|pr)\s+comment\b|api\b(?=[\s\S]*\/comments\b)(?=[\s\S]*(?:\bbody=|--input\b)))/;
const SETS = /(?:^|[\s;&(])([A-Za-z_]\w*)=["']?([^\s"';|&)]+)/g;
const MOVES = new RegExp(String.raw`(?:^|[\s;&(])cd\s+${FILE}`, "g");
const NAMED = [new RegExp(String.raw`(?:--body-file|--input|\s-F)[= ]?\s*${FILE}(?!=)(?=["'\s;|&)]|$)`, "g"), new RegExp(String.raw`\bbody=@${FILE}`, "g")];
const PIPED = [new RegExp(String.raw`\$\(\s*(?:cat\s+|<\s*)${FILE}`, "g"), new RegExp(String.raw`\bcat\s+${FILE}["']?\s*\|\s*gh\b`, "g"), new RegExp(String.raw`(?<![<\w])<\s*${FILE}`, "g")];
const EMPTY_ANSWER = /^[ \t>|*-]*\*\*(?:Pick|Look)\b[ \t]*:?\*\*[ \t|:—–-]*(?:[_(*]+[^)_*\n]*[_)*]+)?[ \t|.]*["']?$/m;
const MARKER = /<!-- round-record: ([\w.-]+\/[\w.-]+#\d+) r(\d+): ([^>]*?) -->/;
const TABLE_HEAD = /^\s*\|[\s*`]*(?:candidate|name)\b/i;
const TABLE_NAME = /^\s*\|[\s*`[]*(v[1-9]\d*-[\w-]+)([^|]*)/;

const caught = (command: string, forms: RegExp[]) => forms.flatMap((form) => [...command.matchAll(form)].map(([, name]) => name));

function bodyOf(command: string, cwd: string): string {
  const set = new Map([["HOME", HOME]]);
  const expand = (text: string) => text.replace(/^~(?=\/|$)/, HOME).replace(/\$\{?(\w+)\}?/g, (all, name) => set.get(name) ?? all);
  for (const [, name, value] of command.matchAll(SETS)) set.set(name, expand(value));
  const folders = [cwd];
  for (const folder of caught(command, [MOVES])) folders.push(path.resolve(folders.at(-1)!, expand(folder)));
  const find = (name: string) => folders.map((folder) => path.resolve(folder, expand(name))).filter((file) => fs.statSync(file, { throwIfNoEntry: false })?.isFile());
  const named = caught(command, NAMED).filter((name) => name !== "-");
  for (const name of named) if (!find(name).length) console.error(`round-record-guard: ${name} is not there to read, so its text goes unchecked`);
  const files = new Set([...named, ...caught(command, PIPED)].flatMap(find));
  return [command, ...[...files].map((file) => fs.readFileSync(file, "utf8"))].join("\n").replace(/\r/g, "");
}

function tableNames(body: string, round: number): string[] {
  const names: string[] = [];
  let ours = false;
  let inside = false;
  for (const line of body.split("\n")) {
    const isRow = /^\s*\|/.test(line);
    if (isRow && !inside) ours = TABLE_HEAD.test(line);
    inside = isRow;
    const [, name, rest] = (ours && line.match(TABLE_NAME)) || [];
    const other = rest?.match(/\(r(?:ound )?(\d+)\)/i);
    if (name && (!other || Number(other[1]) === round)) names.push(name);
  }
  return names;
}

function loggedRows(ticket: string): Row[] {
  const trees = path.join(VAULT, ".claude", "worktrees");
  const vaults = [VAULT, ...(fs.existsSync(trees) ? fs.readdirSync(trees).map((name) => path.join(trees, name)) : [])];
  const logs = vaults.map((vault) => path.join(vault, "data", "plain-critic-log.jsonl")).filter((log) => fs.existsSync(log));
  const lines = logs.flatMap((log) => fs.readFileSync(log, "utf8").split("\n"));
  return lines.filter((line) => line.includes(JSON.stringify(ticket))).map((line) => JSON.parse(line));
}

function fault(body: string): string | null {
  const marker = body.match(MARKER);
  if (!marker) return EMPTY_ANSWER.test(body) ? "it has no `<!-- round-record: … -->` line" : null;
  const [, ticket, tag, listed] = marker;
  const round = Number(tag);
  const names = new Set([...listed.split(",").map((name) => name.trim()).filter(Boolean), ...tableNames(body, round)]);
  if (!names.size) return "its round-record line names no candidate";
  const rows = loggedRows(ticket);
  const owed = [...names].filter((name) => !rows.some((row) => row.ticket === ticket && row.round === round && row.candidate === name));
  return owed.length ? `${ticket} round ${round} has no plain-critic row for ${owed.join(", ")}` : null;
}

function vaultStep(): string {
  if (!fs.existsSync(VAULT)) return " This machine has no ~/design-vault: clone lucmoseley/design-vault there first.";
  if (!fs.existsSync(path.join(VAULT, "plain-critic.py"))) return " ~/design-vault is behind and has no plain-critic.py: bring it up to origin/main first.";
  return "";
}

const payload = JSON.parse(fs.readFileSync(0, "utf8"));
const command: string = payload.tool_input?.command ?? "";
const why = POSTS.test(command) ? fault(bodyOf(command, payload.cwd ?? process.cwd())) : null;
if (why)
  console.log(`This round record cannot post: ${why}. Every candidate gets one blind plain critic a round, matched and logged first (design-round references/gate-check.md §4a): python3 ~/design-vault/plain-critic.py run, then match, on the round folder, then log from a worktree of the vault. log prints the round-record line to paste.${vaultStep()}`);
