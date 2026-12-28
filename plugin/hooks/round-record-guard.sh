#!/usr/bin/env bash
# Usage: printf '%s' "$hook_payload_json" | bash round-record-guard.sh
#   PreToolUse, matcher Bash: hands a command that names gh and a comment to round-record-guard.mts and denies the
#   command with the reason it prints; any other command exits 0 with no node started. With no node or jq it says so on
#   stderr and allows. A crash, as on a log row for the round's ticket that is not JSON, or a timeout refuses: hooks.json's onFailure.

set -uo pipefail

payload="$(cat)"
[[ "$payload" == *gh* && "$payload" == *comment* ]] || exit 0
for tool in node jq; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "round-record-guard: no $tool on PATH, so this comment goes unchecked" >&2
    exit 0
  }
done
why="$(printf '%s' "$payload" | node "$(dirname "${BASH_SOURCE[0]}")/round-record-guard.mts")" || exit 1
[[ -n "$why" ]] || exit 0
jq -cn --arg why "$why" '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $why}}'
