#!/usr/bin/env bash

set -uo pipefail

compgen -G "${HOME-}/.claude/design-round-owed/*.jsonl" >/dev/null || exit 0
payload="$(cat)"
session="$(printf '%s' "$payload" | jq -r '.session_id // ""' 2>/dev/null)"
[[ -z "$session" || -f "${HOME-}/.claude/design-round-owed/${session//[^A-Za-z0-9_-]/_}.jsonl" ]] || exit 0
for tool in node jq; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "round-end-guard: no $tool on PATH, so this round goes unchecked" >&2
    exit 0
  }
done
why="$(printf '%s' "$payload" | node "$(dirname "${BASH_SOURCE[0]}")/round-end-guard.mts")" || exit 1
[[ -n "$why" ]] || exit 0
jq -cn --arg why "$why" '{decision: "block", reason: $why}'
