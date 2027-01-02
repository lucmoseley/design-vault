#!/usr/bin/env bash
# Usage:
#   bash test/all.sh                          every suite; inside a commit, only the suites its staged files can break
#   VAULT_ALL_SUITES=1 bash test/all.sh       every suite, inside a commit too
#   bash test/all.sh [--plan] <test file>…    only those files: a .test.js one under node --test, any other by its suite
#   bash test/all.sh [--plan] --shard=k/n     the kth of n shares of the list, evened by test/suite-seconds.json, a long suite cut into parts
#   In an Actions job, a long suite named after its --shard run reds runs only the parts red there.
#   --plan prints what would run and runs nothing. A red prints `FAIL <path>` per failing file.
#   A missing tool fails the run naming its install step.

set -u
# #491
vault="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 1
cd "$vault" || exit 1
export DESIGN_VAULT_NO_BROWSER_WAIT=1                    # #923
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}" # #974
# code-edges loads: failed-files.js
registry='node --test --test-reporter=./test/failed-files.js
bash test/design-round-pointer.test.sh
python3 test/cutout.test.py	images
python3 test/check-render.test.py	images
python3 test/check-logo.test.py	images chromium
python3 test/check-clip.test.py
python3 test/detect-page.test.py	chromium
python3 test/check-flow.test.py	chromium
python3 test/page-reading.test.py	chromium
python3 test/revealed-text.test.py	chromium
python3 test/runner.test.py	chromium
python3 test/planted-faults-runner.test.py
python3 test/planted-faults-score.test.py
python3 test/recall.test.py
python3 test/recall-scoring.test.py
python3 test/recall-due.test.py
python3 test/plain-critic.test.py
python3 test/round-owed.test.py
python3 test/gate-critics.test.py
python3 test/critic-facts.test.py	images chromium
python3 test/check-flow-records.test.py	images chromium
python3 test/check-frames.test.py	chromium
python3 test/check-overlay.test.py	images chromium
python3 test/check-measure.test.py	chromium
python3 test/face-profile.test.py	images chromium
python3 test/contact-sheet.test.py	images chromium
python3 test/check-layout.test.py	chromium
python3 test/layout-loads.test.py	chromium
python3 test/layout-spacing.test.py	chromium
python3 test/access-offview.test.py	chromium
python3 test/check-access.test.py	images chromium
python3 test/lane-width.test.py
python3 test/check-access-contrast.test.py	images chromium
python3 test/check-access-pointer.test.py	images chromium
python3 test/check-access-schemes.test.py	images chromium
python3 test/page-clock.test.py	chromium
python3 test/palette.test.py
python3 test/colour-space.test.py	images
python3 test/rule-table.test.py
python3 test/answers-file.test.py
python3 test/siblings.test.py	images
python3 test/progress.test.py
python3 test/crash-exit.test.py	images
python3 test/browser-room.test.py	images chromium
python3 test/child.test.py	chromium
python3 test/localhost.test.py
python3 test/probe.test.py	chromium
python3 test/page-shot.test.py	images chromium
python3 test/page-slices.test.py	images chromium
python3 test/parts-map.test.py	images chromium
python3 test/look.test.py	images chromium
python3 test/check-load.test.py	chromium
python3 test/check-load-files.test.py	chromium
python3 test/check-load-vitals.test.py	chromium
python3 test/drive-overlay.test.py	chromium openssl
python3 test/conditions.test.py	chromium
python3 test/web-face.test.py	images chromium
python3 test/page-date.test.py	images chromium npm
python3 test/look-renders.test.py	images chromium npm
python3 test/check-seams.test.py	images chromium npm
python3 test/drive-form.test.py	chromium
python3 test/check-cross.test.py	chromium
python3 test/check-dom.test.py	images chromium
python3 test/check-markup.test.py	chromium
python3 test/check-style.test.py	images chromium
python3 test/type-sizes.test.py	images chromium
python3 test/check-state.test.py	images chromium
python3 test/check-state-controls.test.py	images chromium
python3 test/check-state-leaving.test.py	images chromium
python3 test/check-state-own-changes.test.py	images chromium
python3 test/check-state-part-changes.test.py	images chromium
python3 test/check-text.test.py	chromium
python3 test/load-timeout.test.py	images chromium
python3 test/drive-pointer.test.py	chromium
python3 test/video-sheet.test.py	images video'
# #718
node_file_needs='test/check-curves.test.js	npm'
PIP_INSTALL='python3 -m pip install --only-binary :all: -r plugin/requirements.txt'
install_images() {
  local module
  for module in numpy PIL scipy; do
    need "the Python package $module, for $1" "$PIP_INSTALL" python3 -c "import $module"
  done
}
install_chromium() {
  need "the Python package playwright, for $1" "$PIP_INSTALL && python3 -m playwright install chromium" \
    python3 -c 'import playwright.sync_api'
  python3 -c 'import playwright.sync_api' 2>/dev/null &&
    need "Playwright's Chromium, for $1" 'python3 -m playwright install chromium' \
      python3 -c 'from playwright.sync_api import sync_playwright
with sync_playwright() as p: p.chromium.launch().close()'
}
install_openssl() {
  need "the openssl command, for $1" 'sudo apt install openssl' command -v openssl
}
install_video() {
  need "the Python package av, for $1" "$PIP_INSTALL" python3 -c "import av"
}
install_npm() {
  [ -f plugin/package.json ] || return 0
  node "$vault/plugin-deps.js"
  need "the plugin's npm packages at plugin/package-lock.json's versions, for $1" 'npm ci --ignore-scripts --prefix plugin' \
    node "$vault/plugin-deps.js" --check
}
known_needs=(images chromium openssl video npm)
for word in "${known_needs[@]}"; do
  declare -F "install_$word" >/dev/null || { echo "test/all.sh: known_needs holds '$word', which has no install_$word check" >&2 && exit 2; }
done
known_need() {
  [[ " ${known_needs[*]} " == *" $2 "* ]] || { echo "test/all.sh: $1 needs '$2', which is none of ${known_needs[*]}" >&2 && exit 2; }
}
add_need() {
  [[ " ${!1} " == *" $2 "* ]] || printf -v "$1" '%s' "${!1} $2"
}
suites=()
declare -A needs=()
while IFS=$'\t' read -r suite need; do
  for word in ${need:-}; do known_need "$suite" "$word"; done
  suites+=("$suite")
  needs[$suite]=${need:-}
  [[ $suite == 'node '* ]] && node_suite=$suite
done <<<"$registry"
declare -A node_needs=()
node_suite_need=${needs[$node_suite]}
while IFS=$'\t' read -r file need; do
  [[ -n $file ]] || continue
  for word in ${need:-}; do
    known_need "$file" "$word"
    add_need node_suite_need "$word"
  done
  node_needs[$file]=${need:-}
done <<<"$node_file_needs"
needs[$node_suite]=$node_suite_need
plan_only=0
shard=''
while [[ ${1:-} == --plan || ${1:-} == --shard=* ]]; do
  if [[ $1 == --plan ]]; then
    plan_only=1
  else
    shard=${1#--shard=}
    if ! [[ $shard =~ ^([1-9][0-9]*)/([1-9][0-9]*)$ ]] || ((BASH_REMATCH[1] > BASH_REMATCH[2])); then
      echo "test/all.sh: --shard wants k/n with 1 <= k <= n — got '$shard'" >&2 && exit 2
    fi
  fi
  shift
done
[[ -n $shard ]] && (($#)) && { echo "test/all.sh: --shard takes no test files" >&2 && exit 2; }
named=()
node_files=()
for file in "$@"; do
  file=${file#./}
  suite=''
  if [[ $file == *.test.js ]]; then
    [[ -f $file ]] || { echo "test/all.sh: no $file — name a test file on disk" >&2 && exit 2; }
    file="$(realpath -m --relative-to="$vault" "$file")"
    [[ " ${node_files[*]} " == *" $file "* ]] || node_files+=("$file")
    continue
  fi
  for listed in "${suites[@]}"; do [[ ${listed##* } == "$file" ]] && suite=$listed; done
  if [[ -z $suite ]]; then
    [[ -f $file ]] || { echo "test/all.sh: no $file — name a .test.js file or a suite file this list runs" >&2 && exit 2; }
    echo "SKIP $file — no suite lists it"
    continue
  fi
  [[ " ${named[*]} " == *" $suite "* ]] || named+=("$suite")
done
if ((${#node_files[@]})); then
  named=("$node_suite ${node_files[*]}" "${named[@]}")
  node_files_need=''
  for file in "${node_files[@]}"; do
    for word in ${node_needs[$file]:-}; do add_need node_files_need "$word"; done
  done
  needs["$node_suite ${node_files[*]}"]=$node_files_need
fi
if (($#)) && ((!${#named[@]})); then
  echo "no named file has a suite to run"
  exit 0
fi
# #1077
red_suites_file=${RUNNER_TEMP:+$RUNNER_TEMP/vault-red-suites}
if (($#)) && [[ -s $red_suites_file ]]; then
  parts=()
  for suite in "${named[@]}"; do
    mapfile -t red < <(grep -F -- "$suite --part=" "$red_suites_file")
    if ((${#red[@]})); then parts+=("${red[@]}"); else parts+=("$suite"); fi
  done
  named=("${parts[@]}")
fi
in_commit=0
if ((!$#)) && [[ (-n ${GIT_INDEX_FILE:-} || -n ${WFC_GATE_SEAT:-}) && -z ${VAULT_ALL_SUITES:-} ]] &&
  staged="$(git diff --cached --name-only --no-renames)"; then
  in_commit=1
fi
copies="$(mktemp -d)"
trap 'rm -rf "$copies"' EXIT
sides=()
if ((in_commit)); then
  if [[ -v WFC_MERGE_PARENTS ]]; then
    parents=$WFC_MERGE_PARENTS
    [[ $parents == 'unread: '* ]] && echo "merge parents unread, so judged against HEAD alone: ${parents#unread: }" && parents=''
  else
    parents="$(cat "$(git rev-parse --path-format=absolute --git-path MERGE_HEAD)" 2>/dev/null)"
    [[ -n $parents ]] || parents="$(compgen -e | sed -n 's/^GITHEAD_//p')"
  fi
  printf '%s\n' "$staged" >"$copies/HEAD.paths"
  git diff --cached --name-only --no-renames --diff-filter=D >"$copies/HEAD.gone"
  git show HEAD:test/all.sh >"$copies/HEAD.head" 2>/dev/null || rm -f "$copies/HEAD.head"
  sides=(HEAD)
  for parent in $parents; do
    side="$copies/$parent"
    if [[ $parent =~ ^[0-9a-f]{40}([0-9a-f]{24})?$ ]] && git diff --cached --name-only --no-renames "$parent" >"$side.paths" 2>/dev/null &&
      git diff --cached --name-only --no-renames --diff-filter=D "$parent" >"$side.gone" 2>/dev/null; then
      git show "$parent:test/all.sh" >"$side.head" 2>/dev/null || rm -f "$side.head"
      sides+=("$parent")
    else
      echo "merge parent $parent will not read, so the commit is not judged against it"
    fi
  done
  git show :test/all.sh >"$copies/staged" 2>/dev/null || rm -f "$copies/staged"
fi
[[ -n ${VAULT_SUITE_TIMES:-} ]] || ! common="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ||
  export VAULT_SUITE_TIMES="$common/vault-suite-times"
mapfile -t local_env < <(git rev-parse --local-env-vars)
unset "${local_env[@]}"

run=("${suites[@]}")
(($#)) && run=("${named[@]}")
if ((in_commit)); then
  if plan="$(VAULT_SIDES_DIR="$copies" VAULT_SIDES="${sides[*]}" VAULT_RUNNER_STAGED="$copies/staged" \
    node "$vault/test/select-suites.js" --select "${suites[@]}")" && [[ -n $plan ]]; then
    selected=()
    everything=0
    while IFS=$'\t' read -r verdict suite why; do
      case $verdict in
        all) echo "all suites: $suite" && everything=1 ;;
        run) selected+=("$suite") ;;
        skip) echo "SKIP $suite — $why" ;;
      esac
    done <<<"$plan"
    ((everything)) || run=("${selected[@]}")
  else
    echo "all suites: test/select-suites.js could not choose"
  fi
fi
if [[ -n $shard ]]; then
  plan="$(node "$vault/test/plan-shard.js" "${shard%/*}" "${shard#*/}" "${run[@]}")" || exit 1
  [[ -n $plan ]] || { echo "shard $shard holds no suite" && exit 0; }
  mapfile -t run <<<"$plan"
fi
if ((plan_only)); then
  printf 'RUN %s\n' "${run[@]}"
  exit 0
fi

missing=0
need() {
  local what="$1" install="$2"
  shift 2
  if ! "$@" >/dev/null 2>&1; then
    echo "MISSING $what — install: $install" >&2
    missing=$((missing + 1))
  fi
}

need node 'Node, from nodejs.org or nvm' command -v node
need jq 'sudo apt install jq' command -v jq
suites_needing() {
  local suite whole list=()
  for suite in "${run[@]}"; do
    whole=${suite% --part=*}
    [[ $whole =~ ^(.*)\ --test-shard=[0-9]+/[0-9]+(.*)$ ]] && whole=${BASH_REMATCH[1]}${BASH_REMATCH[2]}
    [[ " ${needs[$whole]:-} " == *" $1 "* ]] && list+=("${suite#python3 }")
  done
  ((${#list[@]})) || return 1
  local out=${list[0]} i
  for ((i = 1; i < ${#list[@]}; i++)); do
    if ((i == ${#list[@]} - 1)); then out+=" and ${list[i]}"; else out+=", ${list[i]}"; fi
  done
  printf '%s' "$out"
}
[[ " ${run[*]} " == *" python3 "* ]] && need python3 'Python 3, from miniforge (the machine-wide Python)' command -v python3
for word in "${known_needs[@]}"; do
  if for_word="$(suites_needing "$word")"; then "install_$word" "$for_word"; fi
done
if ((missing)); then
  echo "test/all.sh: $missing missing — no suite was run." >&2
  exit 1
fi

if [[ (-n ${WFC_GATE_SEAT:-} || in_commit -eq 1) && -z ${VAULT_SUITE_BUDGET:-} ]]; then
  if ceiling_ms="$(node -e 'const core = require(process.argv[1]).resolveCore();
process.stdout.write(String(require(`${core}/scripts/lib/suite-ceiling.js`).ceilingMs()))' "$vault/scripts/lib/resolve-core.js")" &&
    [[ $ceiling_ms =~ ^[0-9]+$ ]] && ((ceiling_ms / 1000 > SECONDS)); then
    export VAULT_SUITE_BUDGET=$((ceiling_ms / 1000 - SECONDS))
  else
    echo "the suite ceiling will not read from workflow-core or is already spent, so this run is not judged against it before it starts"
  fi
fi
[[ -n $shard ]] || red_suites_file=''
VAULT_RED_SUITES=$red_suites_file bash "$vault/test/run-lanes.sh" "${run[@]}" || exit 1
if (($#)); then echo "${#run[@]} named suite(s) passed"; elif [[ -n $shard ]]; then echo "${#run[@]} suites of shard $shard passed"; else echo "${#run[@]} of ${#suites[@]} suites passed"; fi
