#!/usr/bin/env bash
# Usage: printf '%s' "$hook_payload_json" | bash round-record-guard.sh
#   PreToolUse, matcher Bash: hands a command that names gh and a comment to round-record-guard.js, whose answer it
#   prints; any other command exits 0 with no node started.

set -uo pipefail

payload="$(cat)"
[[ "$payload" == *gh* && "$payload" == *comment* ]] || exit 0
command -v node >/dev/null 2>&1 || exit 0
printf '%s' "$payload" | node "$(dirname "${BASH_SOURCE[0]}")/round-record-guard.js"
