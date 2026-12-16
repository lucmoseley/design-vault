"use strict";
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const KINDS = ["markup", "text", "colour", "layout", "script"];
const NO_COLOUR = KINDS.filter((k) => k !== "colour");

const READS = {
  "check-style.py": KINDS,
  "check-dom.py": KINDS,
  "check-layout.py": NO_COLOUR,
  "check-layout.py --records": KINDS,
  "check-text.py": NO_COLOUR,
  "check-access.py": KINDS,
  "check-load.py": KINDS,
  "check-flow.py": KINDS,
  "check-markup.py": NO_COLOUR,
  "check-cross.py": NO_COLOUR,
  "check-state.py": KINDS,
  "parts-map.py": KINDS,
  "check-logo.py": KINDS,
  "check-render.py": KINDS,
  "check-clip.py": KINDS,
  "check-curves.js": KINDS,
  "check-seams.py": KINDS,
  "check-frames.py": KINDS,
  "fall.js": KINDS,
};

function readsKey(scriptField) {
  const name = scriptField.trim().split(/[\s,]/)[0];
  const records = `${name} --records`;
  return /(^|\s)--records\b/.test(scriptField) && records in READS ? records : name;
}

const readsOf = (scriptField) => (/\s--[\w-]*table\b/.test(scriptField) ? KINDS : (READS[readsKey(scriptField)] ?? KINDS));
const reaches = (scriptField, kinds) => readsOf(scriptField).some((k) => kinds.includes(k));

const COLOUR_PROPERTIES = new Set(
  ("color background-color border-color border-top-color border-right-color border-bottom-color border-left-color " +
    "border-block-color border-block-start-color border-block-end-color border-inline-color border-inline-start-color " +
    "border-inline-end-color outline-color text-decoration-color text-emphasis-color caret-color accent-color " +
    "column-rule-color fill stroke stop-color flood-color lighting-color scrollbar-color -webkit-text-fill-color " +
    "-webkit-text-stroke-color -webkit-tap-highlight-color").split(" "),
);
const NAMED_COLOURS = new Set(
  ("transparent currentcolor aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue " +
    "blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue " +
    "darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid " +
    "darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink " +
    "deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold " +
    "goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush " +
    "lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey " +
    "lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime " +
    "limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen " +
    "mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin " +
    "navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise " +
    "palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue " +
    "saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow " +
    "springgreen steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen").split(" "),
);
const COLOUR_FUNCTION = /^(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark)\(/;
const STYLE_QUERY = /\bstyle\s*\(/;
const GIT_MAX_BUFFER = 1 << 30; // guess, #837: room for a page's largest file read whole

function isOneColourCall(v) {
  if (!COLOUR_FUNCTION.test(v) || /url\(/.test(v)) return false;
  let depth = 0;
  for (let i = 0; i < v.length; i++) {
    if (v[i] === "(") depth++;
    else if (v[i] === ")" && --depth === 0) return i === v.length - 1;
  }
  return false;
}

function isColourValue(value) {
  const v = value.replace(/!\s*important\s*$/i, "").trim().toLowerCase();
  return /^#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/.test(v) || NAMED_COLOURS.has(v) || isOneColourCall(v);
}

function parseCssEntries(text) {
  const entries = [];
  const stack = [];
  let piece = "";
  let depth = 0;
  let quote = null;
  const take = () => {
    const p = piece.replace(/\s+/g, " ").trim();
    piece = "";
    return p;
  };
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quote) {
      piece += c;
      if (c === "\\") piece += text[++i] ?? "";
      else if (c === quote) quote = null;
      continue;
    }
    if (c === "/" && text[i + 1] === "*") {
      const end = text.indexOf("*/", i + 2);
      i = end < 0 ? text.length : end + 1;
      piece += " ";
      continue;
    }
    if (c === '"' || c === "'") quote = c;
    else if (c === "(") depth++;
    else if (c === ")") depth = Math.max(0, depth - 1);
    else if (depth === 0 && c === "{") {
      stack.push(take());
      continue;
    } else if (depth === 0 && (c === "}" || c === ";")) {
      const p = take();
      if (p) entries.push([stack.join(" > "), p]);
      if (c === "}") stack.pop();
      continue;
    }
    piece += c;
  }
  const rest = take();
  if (rest) entries.push([stack.join(" > "), rest]);
  return entries.map(([context, statement]) => ({ key: `${context}\u0000${statement}`, statement }));
}

function entryKind(statement, styleQueries) {
  const m = statement.match(/^(--[^:\s]+|-?[a-zA-Z][a-zA-Z-]*)\s*:\s*([\s\S]*)$/);
  if (!m) return "layout";
  const [, property, value] = m;
  if (COLOUR_PROPERTIES.has(property.toLowerCase())) return "colour";
  if (property.startsWith("--") && !styleQueries && isColourValue(value)) return "colour";
  return "layout";
}

function splitKept(entries, others) {
  const counts = new Map();
  for (const e of others) counts.set(e.key, (counts.get(e.key) ?? 0) + 1);
  const kept = [];
  const changed = [];
  for (const e of entries) {
    const left = counts.get(e.key) ?? 0;
    if (left) {
      counts.set(e.key, left - 1);
      kept.push(e.key);
    } else changed.push(e);
  }
  return { kept, changed };
}

function cssKinds(before, after, styleQueries) {
  const [was, now] = [parseCssEntries(before), parseCssEntries(after)];
  const [gone, come] = [splitKept(was, now), splitKept(now, was)];
  const kinds = new Set([...gone.changed, ...come.changed].map((e) => entryKind(e.statement, styleQueries)));
  if (gone.kept.join("\n") !== come.kept.join("\n")) kinds.add("layout");
  return kinds;
}

function parseHtmlParts(text) {
  const parts = { css: [], js: [], tags: [], words: [] };
  const token = /<!--[\s\S]*?(?:-->|$)|<(style|script)\b([^>]*)>([\s\S]*?)(?:<\/\1\s*>|$)|<[^>]*>|[^<]+|</gi;
  for (const [whole, block, attrs, body] of text.matchAll(token)) {
    if (whole.startsWith("<!--")) continue;
    if (block) {
      parts.tags.push(`<${block.toLowerCase()}${attrs}>`);
      parts[block.toLowerCase() === "style" ? "css" : "js"].push(body);
    } else if (whole.startsWith("<") && whole.length > 1) parts.tags.push(whole);
    else parts.words.push(`${parts.tags.length}\u0000${whole}`);
  }
  return parts;
}

function htmlKinds(before, after, styleQueries) {
  const [was, now] = [parseHtmlParts(before), parseHtmlParts(after)];
  const differ = (k) => was[k].join("\u0001") !== now[k].join("\u0001");
  const kinds = cssKinds(was.css.join("\n"), now.css.join("\n"), styleQueries);
  if (differ("js")) kinds.add("script");
  if (differ("tags")) kinds.add("markup");
  if (differ("words")) kinds.add("text");
  return kinds;
}

const isStyled = (file) => [".css", ".html", ".htm"].includes(path.extname(file).toLowerCase());

function fileKinds(file, before, after, styleQueries) {
  const ext = path.extname(file).toLowerCase();
  const [was, now] = [before ?? "", after ?? ""];
  if (was === now && before !== null && after !== null) return [];
  let kinds;
  if (ext === ".css") kinds = cssKinds(was, now, styleQueries);
  else if (ext === ".html" || ext === ".htm") kinds = htmlKinds(was, now, styleQueries);
  else if ([".js", ".mjs", ".cjs"].includes(ext)) kinds = new Set(["script"]);
  else kinds = new Set(KINDS);
  return KINDS.filter((k) => kinds.has(k));
}

const readGit = (cwd, args) => execFileSync("git", args, { cwd, encoding: "utf8", maxBuffer: GIT_MAX_BUFFER, stdio: ["ignore", "pipe", "pipe"] });

function readChangesSince(ref, pages, cwd = process.cwd()) {
  try {
    readGit(cwd, ["rev-parse", "--verify", `${ref}^{commit}`]);
  } catch (err) {
    throw new Error(`--since ${ref} is not a commit git can read in ${cwd}: ${String(err.stderr ?? err.message).trim()}`);
  }
  const top = readGit(cwd, ["rev-parse", "--show-toplevel"]).trim();
  const readPaths = (args) => readGit(cwd, [...args, "--", ...pages]).split("\0").filter(Boolean);
  const untracked = readPaths(["ls-files", "--others", "--exclude-standard", "--full-name", "-z"]);
  const atRef = new Set(readPaths(["ls-tree", "-r", "--name-only", "--full-name", "-z", ref]));
  const onDisk = new Set([...readPaths(["ls-files", "--cached", "--full-name", "-z"]), ...untracked].filter((f) => fs.existsSync(path.join(top, f))));
  const readBefore = (file) => (atRef.has(file) ? readGit(top, ["show", `${ref}:${file}`]) : null);
  const readNow = (file) => (onDisk.has(file) ? fs.readFileSync(path.join(top, file), "utf8") : null);
  const styleQueries = [...atRef].filter(isStyled).some((f) => STYLE_QUERY.test(readBefore(f))) || [...onDisk].filter(isStyled).some((f) => STYLE_QUERY.test(readNow(f)));
  const files = [...readPaths(["diff", "--name-only", "--no-renames", "-z", ref]), ...untracked];
  return files.map((file) => ({ file, kinds: fileKinds(file, readBefore(file), readNow(file), styleQueries) })).filter((c) => c.kinds.length);
}

module.exports = { KINDS, reaches, readChangesSince };
