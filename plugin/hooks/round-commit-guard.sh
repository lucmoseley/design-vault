#!/usr/bin/env bash
set -uo pipefail

payload="$(cat)"
[[ "$payload" == *commit* && ("$payload" == *git* || "$payload" == *commit-paths*) ]] || exit 0
# shellcheck source=plugin/hooks/guard-decision.sh
. "${BASH_SOURCE[0]%"${BASH_SOURCE[0]##*/}"}./guard-decision.sh"
guard_decide round-commit-guard PreToolUse "this commit" "$payload"
