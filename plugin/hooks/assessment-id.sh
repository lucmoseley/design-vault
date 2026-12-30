#!/usr/bin/env bash
set -uo pipefail

payload="$(cat)"
[[ "$payload" == *impeccable/[ab].md* ]] || exit 0
command -v jq >/dev/null 2>&1 || {
  echo "assessment-id: no jq on PATH, so no id is written" >&2
  exit 0
}
id="$(jq -r '.agent_id // empty' <<<"$payload")"
file="$(jq -r '.tool_input.file_path // empty' <<<"$payload")"
[[ -n "$id" && "$file" == */impeccable/[ab].md ]] || exit 0
printf '%s\n' "$id" >"${file%.md}.id"
