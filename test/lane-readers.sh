# shellcheck shell=bash
meminfo=${VAULT_MEMINFO:-/proc/meminfo}
ps_bin=${VAULT_PS:-ps}

suite_line='^([^ ]*/)?(python3?( [^ ]+)* [^ ]*\.test\.py|node( [^ ]+)* --test|pytest|py\.test|python3? -m (pytest|unittest)|(node( [^ ]+)* )?[^ ]*[.]bin/vitest)( |$)'

others() {
  local out pid ppid args p n=0
  local -A parent=() suite=()
  out="$("$ps_bin" -eo pid=,ppid=,args= 2>/dev/null)" || return 1
  while read -r pid ppid args; do
    [[ $pid =~ ^[0-9]+$ ]] || continue
    parent[$pid]=$ppid
    [[ ! $args =~ [.]bin/vitest\ list( |$) && $args =~ $suite_line ]] && suite[$pid]=1
  done <<<"$out"
  for pid in "${!suite[@]}"; do
    p=${parent[$pid]}
    while ((p > 1 && p != $$)) && [[ -z ${suite[$p]:-} ]]; do p=${parent[$p]:-0}; done
    ((p <= 1)) && n=$((n + 1))
  done
  echo "$n"
}

available_mb() {
  local line
  line="$(grep -m1 '^MemAvailable:' "$meminfo" 2>/dev/null)" && [[ $line =~ ([0-9]+)\ kB ]] || return 1
  echo $((BASH_REMATCH[1] / 1024))
}

ppid_from() {
  # comm may hold spaces and parentheses: https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html
  read -r _ REPLY _ <<<"${1##*) }"
}

pss_mb() {
  local f stat pid p kb swapped key val proc=${VAULT_PROC:-/proc}
  local -A parent=() root=() pss=() swap=()
  for p in "$@"; do root[$p]=1; done
  for f in "$proc"/[0-9]*/stat; do
    read -r stat 2>/dev/null <"$f" || continue
    pid=${f#"$proc"/} pid=${pid%/stat}
    ppid_from "$stat"
    parent[$pid]=$REPLY
  done
  for pid in "${!parent[@]}"; do
    p=$pid
    while ((p > 1)) && [[ -z ${root[$p]:-} ]]; do p=${parent[$p]:-0}; done
    [[ -n ${root[$p]:-} ]] || continue
    kb=0 swapped=0
    # Pss leaves out swapped pages; SwapPss counts them, shmem objects' aside: https://www.kernel.org/doc/html/latest/filesystems/proc.html
    while read -r key val _; do
      case $key in
        Pss:) kb=$val ;;
        SwapPss:) swapped=$val ;;
      esac
    done 2>/dev/null <"$proc/$pid/smaps_rollup"
    pss[$p]=$((${pss[$p]:-0} + kb))
    swap[$p]=$((${swap[$p]:-0} + swapped))
  done
  for p in "$@"; do echo "$p $(((${pss[$p]:-0} + ${swap[$p]:-0}) / 1024)) $((${pss[$p]:-0} / 1024))"; done
}
