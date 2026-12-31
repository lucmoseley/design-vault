#!/usr/bin/env bash
# Usage: printf '%s' "$hook_payload_json" | bash round-record-guard.sh
#   PreToolUse, matcher Bash: hands a command that names gh and a comment to round-record-guard.mts and denies the
#   command with the reason it prints; any other command exits 0 with no node started. With no node or jq it says so on
#   stderr and allows. A crash, as on a log row for the round's ticket that is not JSON, or a timeout refuses: hooks.json's onFailure.

set -uo pipefail

payload="$(cat)"
[[ "$payload" == *gh* && "$payload" == *comment* ]] || exit 0
# shellcheck source=plugin/hooks/guard-decision.sh
. "${BASH_SOURCE[0]%"${BASH_SOURCE[0]##*/}"}./guard-decision.sh"
guard_decide round-record-guard PreToolUse "this comment" "$payload"
