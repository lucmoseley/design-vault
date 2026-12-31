# shellcheck shell=bash
# The round guards' one tail, sourced. guard_decide <guard> <PreToolUse|Stop> <noun> <payload> runs <guard>.mts from this
# directory with the payload on stdin and prints any reason it gives as the event's refusal. With no node or jq it says
# the noun goes unchecked and allows; a failed .mts returns 1.

guard_decide() {
  local guard="$1" event="$2" noun="$3" payload="$4" shape tool why
  case "$event" in
    PreToolUse) shape='{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $why}}' ;;
    Stop) shape='{decision: "block", reason: $why}' ;;
    *)
      echo "$guard: no refusal shape for $event" >&2
      return 1
      ;;
  esac
  for tool in node jq; do
    command -v "$tool" >/dev/null 2>&1 || {
      echo "$guard: no $tool on PATH, so $noun goes unchecked" >&2
      return 0
    }
  done
  why="$(printf '%s' "$payload" | node "${BASH_SOURCE[0]%/*}/$guard.mts")" || return 1
  [[ -n "$why" ]] || return 0
  jq -cn --arg why "$why" "$shape"
}
