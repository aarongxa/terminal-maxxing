#!/usr/bin/env bash
#-------------------------------------------------
# Purpose: Cluster SSH Script — tiled, synchronized tmux panes, one per host
# Updated: 05 NOV 2026 — gotoaws/SSM support (replaces claws.sh / clgotoaws.sh)
#
# Usage:  clssh.sh [-s] host1 host2 ...      (Ctrl+e in tmux prompts for hosts)
#         clssh.sh docker-lab                preset group
#
# Each host can be an ssh alias (prod_acct.redis1), Name tag, instance ID or IP.
# A host uses gotoaws (SSM Session Manager) instead of ssh when:
#   * ssh-config-gen marked it SSM-only (profiles in ~/.config/ec2-fzf/ssm-profiles), or
#   * the current AWS profile is in that file (bare Name tags like prod-redis1), or
#   * -s is given (force gotoaws with the current profile/region)
#---------------------------------------------------------
SSM_PROFILES="${EC2_SSM_PROFILES:-$HOME/.config/ec2-fzf/ssm-profiles}"

# Execute script ONLY if tmux is running
if [ -z "$TMUX" ]; then
  echo "Must be run from within an active tmux session" 1>&2
  exit 1
fi

FORCE_SSM=""
[ "$1" = "-s" ] && { FORCE_SSM=1; shift; }

# Profile/region: this shell's, else what asp/asr published to tmux (Ctrl+e
# runs in a fresh window that doesn't inherit your shell's exports)
tmux_env() { tmux show-environment -g "$1" 2>/dev/null | sed -n "s/^$1=//p"; }
PROFILE="${AWS_PROFILE:-$(tmux_env AWS_PROFILE_STATUS)}"
REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-$(tmux_env AWS_REGION_STATUS)}}"

is_ssm_profile() {
  local pat
  [ -n "$1" ] && [ -f "$SSM_PROFILES" ] || return 1
  while read -r pat; do
    case "$pat" in ''|'#'*) continue ;; esac
    # shellcheck disable=SC2254
    case "$1" in $pat) return 0 ;; esac
  done <"$SSM_PROFILES"
  return 1
}
PROFILE_SSM=""
{ [ -n "$FORCE_SSM" ] || is_ssm_profile "$PROFILE"; } && PROFILE_SSM=1

# User Input - Ex. Inputting docker-lab will connect to its (5) hosts
if [ "$1" = 'docker-lab' ]; then
  HOSTS="control lb01 app01 app02 db01"
  TITLE="Docker Lab"
else
  HOSTS="$*"   # Ctrl+e passes everything as one string
  TITLE="Cluster"
fi
[ -n "$HOSTS" ] || { echo "usage: clssh.sh [-s] host1 host2 ..." >&2; exit 1; }

# Command for one host
host_cmd() {
  local h="$1" ssm=() p
  # Marked SSM-only by ssh-config-gen? (carries its own id/profile/region)
  read -r -a ssm < <(ssh -G "$h" 2>/dev/null |
    awk '$1 == "proxycommand" && $2 ~ /ec2-ssm-only$/ { print $3, $4, $5; exit }')
  if [ ${#ssm[@]} -eq 3 ]; then
    printf 'gotoaws ec2 session -t %q --profile %q --region %q' "${ssm[0]}" "${ssm[1]}" "${ssm[2]}"
  elif [ -n "$PROFILE_SSM" ]; then
    printf 'gotoaws ec2 session -t %q' "$h"
    [ -n "$PROFILE" ] && printf ' --profile %q' "$PROFILE"
    [ -n "$REGION" ] && printf ' --region %q' "$REGION"
  else
    printf 'ssh %q' "$h"
  fi
  # keep the pane open on failure so the error is readable
  printf '; rc=$?; [ $rc -ne 0 ] && { echo; echo "exited with $rc"; read -rsn1 -p "press any key to close"; }'
}

# One new window, a tiled pane per host
set -f   # host names are literal, not globs
win="" n=0 kinds=""
for h in $HOSTS; do
  cmd="$(host_cmd "$h")"
  case "$cmd" in gotoaws*) kinds="$kinds ssm" ;; *) kinds="$kinds ssh" ;; esac
  if [ -z "$win" ]; then
    pane="$(tmux new-window -P -F '#{pane_id}' -n "$TITLE" "$cmd")"
    win="$(tmux display -p -t "$pane" '#{window_id}')"
  else
    pane="$(tmux split-window -P -F '#{pane_id}' -t "$win" "$cmd")"
  fi
  tmux select-pane -t "$pane" -T "$h"
  tmux select-layout -t "$win" tiled >/dev/null
  n=$((n + 1))
done

case "$kinds" in *ssm*) tmux rename-window -t "$win" "[SSM] $TITLE($n)" ;; *) tmux rename-window -t "$win" "$TITLE($n)" ;; esac
tmux set -w -t "$win" pane-border-status top \; \
     set -w -t "$win" pane-border-format ' #{?pane_active,#[bold],}#{pane_title} ' \; \
     set -w -t "$win" synchronize-panes on \; \
     display-message "Cluster: $n host(s)${PROFILE:+ · $PROFILE}${REGION:+ $REGION} · prefix a toggles sync"
