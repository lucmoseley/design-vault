import os from "node:os";
import path from "node:path";

export const FILE = String.raw`["']?([^\s"';|&)<>=]+)`;
const SETS = /(?:^|[\s;&(])([A-Za-z_]\w*)=["']?([^\s"';|&)]+)/g;
const MOVES = new RegExp(String.raw`(?:^|[\s;&(])cd\s+${FILE}`, "g");

export const caught = (command: string, forms: RegExp[]) => forms.flatMap((form) => [...command.matchAll(form)].map(([, name]) => name));

export function commandFolders(command: string, cwd: string) {
  const home = os.homedir();
  const set = new Map([["HOME", home]]);
  const expand = (text: string) => text.replace(/^~(?=\/|$)/, home).replace(/\$\{?(\w+)\}?/g, (all, name) => set.get(name) ?? all);
  for (const [, name, value] of command.matchAll(SETS)) set.set(name, expand(value));
  const folders = [cwd];
  for (const folder of caught(command, [MOVES])) folders.push(path.resolve(folders.at(-1)!, expand(folder)));
  return { folders, expand };
}
