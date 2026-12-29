#!/usr/bin/env bash
# Usage: printf '%s' "$hook_payload_json" | bash round-end-guard.sh
#   Stop: where the session's critics ran on a design round, hands the payload to round-end-guard.mts and blocks the stop
#   with the reason it prints; with no owed file for any session it exits 0 with no node started. With no node or jq it
#   says so on stderr and allows.

set -uo pipefail

compgen -G "${HOME-}/.claude/design-round-owed/*.jsonl" >/dev/null || exit 0
payload="$(cat)"
for tool in node jq; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "round-end-guard: no $tool on PATH, so this round goes unchecked" >&2
    exit 0
  }
done
why="$(printf '%s' "$payload" | node "$(dirname "${BASH_SOURCE[0]}")/round-end-guard.mts")" || exit 1
[[ -n "$why" ]] || exit 0
jq -cn --arg why "$why" '{decision: "block", reason: $why}'
