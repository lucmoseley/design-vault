#!/usr/bin/env bash

set -uo pipefail

compgen -G "${HOME-}/.claude/design-round-owed/*.jsonl" >/dev/null || exit 0
payload="$(cat)"
session="$(printf '%s' "$payload" | jq -r '.session_id // ""' 2>/dev/null)"
[[ -z "$session" || -f "${HOME-}/.claude/design-round-owed/${session//[^A-Za-z0-9_-]/_}.jsonl" ]] || exit 0
# shellcheck source=plugin/hooks/guard-decision.sh
. "${BASH_SOURCE[0]%"${BASH_SOURCE[0]##*/}"}./guard-decision.sh"
guard_decide round-end-guard Stop "this round" "$payload"
