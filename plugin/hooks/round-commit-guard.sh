#!/usr/bin/env bash
set -uo pipefail

payload="$(cat)"
[[ "$payload" == *commit* && ( "$payload" == *git* || "$payload" == *commit-paths* ) ]] || exit 0
for tool in node jq; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "round-commit-guard: no $tool on PATH, so this commit goes unchecked" >&2
    exit 0
  }
done
why="$(printf '%s' "$payload" | node "$(dirname "${BASH_SOURCE[0]}")/round-commit-guard.mts")" || exit 1
[[ -n "$why" ]] || exit 0
jq -cn --arg why "$why" '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $why}}'
