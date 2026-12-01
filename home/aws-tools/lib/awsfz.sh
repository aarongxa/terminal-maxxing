# shellcheck shell=bash
#-----------------------------------------------------------------------------
# awsfz.sh — shared library for the bin/aws-* tools (fzf + tmux + asp/asr).
#
# A tool sources this file, defines its functions and a main(), then ends with
#   awsfz_run "$@"
# fzf previews/reloads/bindings call back into the tool as
#   "$SELF" --_call <function> [args]
# reusing the exported environment (profile, region, temp dir).
#
# Common flags every tool accepts (parsed by awsfz_parse):
#   -p PROFILE   AWS profile   (default: $AWS_PROFILE, then what asp set in tmux)
#   -r REGION    AWS region    (default: $AWS_REGION,  then what asr set in tmux)
#   -l           plain table output, no fzf (automatic when stdout is a pipe)
#   -h           help
#-----------------------------------------------------------------------------
set -o pipefail

SELF="$(readlink -f "$0")"
TOOL="${SELF##*/}"
AWSFZ_LIB="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
AWSFZ_ROOT="$(dirname "$AWSFZ_LIB")"
AWSFZ_CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/aws-tools"
AWSFZ_REPORTS="${AWS_REPORTS_DIR:-$HOME/aws-reports}"
export AWS_PAGER="" AWS_CLI_AUTO_PROMPT=off

# Dracula
C_RST=$'\e[0m' C_B=$'\e[1m' C_DIM=$'\e[38;2;98;114;164m'
C_PINK=$'\e[38;2;255;121;198m' C_CYAN=$'\e[38;2;139;233;253m' C_GREEN=$'\e[38;2;80;250;123m'
C_YEL=$'\e[38;2;241;250;140m' C_ORA=$'\e[38;2;255;184;108m' C_RED=$'\e[38;2;255;85;85m'
C_PUR=$'\e[38;2;189;147;249m'
. "$HOME/.config/terminal-maxxing/palette.sh" 2>/dev/null   # theme colours (tm-theme) override the Dracula defaults above

die()  { printf '%s%s:%s %s\n' "$C_RED" "$TOOL" "$C_RST" "$*" >&2; exit 1; }
info() { printf '%s›%s %s\n' "$C_PUR" "$C_RST" "$*" >&2; }
warn() { printf '%s!%s %s\n' "$C_ORA" "$C_RST" "$*" >&2; }
ok()   { printf '%s✓%s %s\n' "$C_GREEN" "$C_RST" "$*" >&2; }

# --- Entry point ---------------------------------------------------------------
awsfz_run() {
    if [ "${1:-}" = "--_call" ]; then shift; "$@"; exit; fi
    main "$@"
}

# Strips the common flags; tool-specific args are left in REST[].
REST=() AWSFZ_PLAIN=""
awsfz_parse() {
    local orig=("$@")
    REST=()
    while [ $# -gt 0 ]; do
        case "$1" in
            -p) [ -n "${2:-}" ] || die "-p needs a profile"; export AWS_PROFILE="$2"; shift 2 ;;
            -r) [ -n "${2:-}" ] || die "-r needs a region"
                export AWS_REGION="$2" AWS_DEFAULT_REGION="$2"; shift 2 ;;
            -l|--list) AWSFZ_PLAIN=1; shift ;;
            -h|--help) awsfz_usage; exit 0 ;;
            --) shift; REST+=("$@"); break ;;
            *) REST+=("$1"); shift ;;
        esac
    done
    # Piped: plain table without colours. The tool re-runs itself into sed (not
    # exec > >(sed), which makes a bare `wait` in a tool hang on the filter).
    if [ ! -t 1 ]; then
        AWSFZ_PLAIN=1
        if [ -z "${AWSFZ_PIPED:-}" ]; then
            AWSFZ_PIPED=1 "$SELF" "${orig[@]}" | sed -u 's/\x1b\[[0-9;]*m//g'
            exit "${PIPESTATUS[0]}"
        fi
    fi
    export AWSFZ_PLAIN
}

# Prints the tool's header comment (lines after the shebang up to the first
# non-comment line) as its help.
awsfz_usage() {
    awk 'NR == 1 { next } /^#/ { sub(/^# ?/, ""); if ($0 !~ /^-+$/) print; next } { exit }' "$SELF"
    cat <<'EOF'

Common flags: -p PROFILE  -r REGION  -l (plain table)  -h (help)
In fzf: ? toggles the preview, ctrl-r refreshes, ctrl-y copies the id, esc goes back
EOF
}

# --- Profile / region ------------------------------------------------------------
tmux_env() { tmux show-environment -g "$1" 2>/dev/null | sed -n "s/^$1=//p"; }

# awsfz_init [global]   — "global" = the service has no region (IAM, Route 53...)
awsfz_init() {
    local scope="${1:-regional}" c
    for c in aws jq; do command -v "$c" >/dev/null || die "$c is not installed"; done
    [ -n "$AWSFZ_PLAIN" ] || command -v fzf >/dev/null || die "fzf is not installed"

    # The tmux popups run fresh shells: use what asp/asr published to tmux.
    if [ -n "${TMUX:-}" ]; then
        local p r
        [ -z "${AWS_PROFILE:-}" ] && p="$(tmux_env AWS_PROFILE_STATUS)" && [ -n "$p" ] && export AWS_PROFILE="$p"
        [ -z "${AWS_REGION:-}" ]  && r="$(tmux_env AWS_REGION_STATUS)"  && [ -n "$r" ] && export AWS_REGION="$r" AWS_DEFAULT_REGION="$r"
    fi

    # Still nothing? Run asp (and asr) like GetInstances does.
    if { [ -z "${AWS_PROFILE:-}" ] || { [ "$scope" != global ] && [ -z "${AWS_REGION:-}" ]; }; } \
       && [ -t 0 ] && [ -t 2 ] && [ -f "$HOME/asp_fzf_tmux.sh" ] && [ -z "${AWS_ACCESS_KEY_ID:-}" ]; then
        # shellcheck disable=SC1091
        . "$HOME/asp_fzf_tmux.sh" >&2
        if [ -z "${AWS_PROFILE:-}" ]; then asp >&2; elif [ -z "${AWS_REGION:-}" ]; then asr >&2; fi
        update_tmux_status 2>/dev/null
    fi
    [ -n "${AWS_PROFILE:-}${AWS_ACCESS_KEY_ID:-}" ] || die "no AWS profile selected (run asp, or pass -p PROFILE)"
    if [ -z "${AWS_REGION:-}" ]; then
        AWS_REGION="$(aws configure get region 2>/dev/null)"
        [ -n "$AWS_REGION" ] || { [ "$scope" = global ] && AWS_REGION=us-east-1; }
        [ -n "$AWS_REGION" ] || die "no AWS region selected (run asr, or pass -r REGION)"
        export AWS_REGION AWS_DEFAULT_REGION="$AWS_REGION"
    fi
    export AWS_PROFILE AWSFZ_SCOPE="$scope"

    AWSFZ_TMP="$(mktemp -d "${TMPDIR:-/tmp}/awsfz.XXXXXX")"
    export AWSFZ_TMP
    trap 'rm -rf "$AWSFZ_TMP"' EXIT
    mkdir -p "$AWSFZ_CACHE"
}

awsfz_where() {
    if [ "${AWSFZ_SCOPE:-}" = global ]; then printf '%s' "${AWS_PROFILE:-env}"
    else printf '%s · %s' "${AWS_PROFILE:-env}" "$AWS_REGION"; fi
}

# --- AWS calls -------------------------------------------------------------------
# awsj <aws args...>  → JSON on stdout; on error prints the AWS message (plus a
# hint for expired SSO sessions) and returns 1.
awsj() {
    local err="${AWSFZ_TMP:-/tmp}/.err.$$.$RANDOM" rc
    aws "$@" --output json --no-cli-pager 2>"$err"; rc=$?
    if [ $rc -ne 0 ]; then
        sed 's/^/  /' "$err" >&2
        if grep -qiE 'token has expired|sso session|ExpiredToken|InvalidClientTokenId|UnrecognizedClient|Unable to locate credentials' "$err"; then
            warn "credentials look expired/missing — try: aws sso login --profile ${AWS_PROFILE:-<profile>}"
        fi
    fi
    rm -f "$err"
    return $rc
}

# cached <key> <cmd...>  — memoise a command's stdout for this session
cached() {
    local f="$AWSFZ_TMP/c.$(printf '%s' "$1" | tr -c 'A-Za-z0-9._-' '_')"; shift
    if [ -s "$f" ]; then cat "$f"; return 0; fi
    "$@" >"$f.part" && mv "$f.part" "$f" && cat "$f"
}

# jq with lib/awsfz.jq helpers (tag, name, d, days, hb, kv, money...)
#   jqf [jq options] FILTER [files]
jqf() {
    local opts=()
    while [ $# -gt 0 ]; do
        case "$1" in
            --arg|--argjson|--slurpfile|--rawfile) opts+=("$1" "$2" "$3"); shift 3 ;;
            -*) opts+=("$1"); shift ;;
            *) break ;;
        esac
    done
    local f="$1"; shift
    jq -L "$AWSFZ_LIB" "${opts[@]}" "include \"awsfz\"; $f" "$@"
}

# Enabled regions for this account (cached a day)
awsfz_regions() {
    local f="$AWSFZ_CACHE/regions-${AWS_PROFILE:-env}"
    if [ -z "$(find "$f" -mmin -1440 2>/dev/null)" ]; then
        aws ec2 describe-regions --region us-east-1 --query 'Regions[].RegionName' --output text 2>/dev/null \
            | tr '\t' '\n' | sort >"$f.part" && [ -s "$f.part" ] && mv "$f.part" "$f"
    fi
    cat "$f" 2>/dev/null
}

# --- Output ---------------------------------------------------------------------
# Align TSV columns, ignoring ANSI colour codes when measuring.
#   awsfz_align [first-col-hidden=1]   (hidden first column = fzf id)
awsfz_align() {
    awk -F'\t' -v hid="${1:-1}" '
      { n[NR] = NF; for (i = 1; i <= NF; i++) { c[NR, i] = $i; s = $i
          gsub(/\033\[[0-9;]*m/, "", s); w[NR, i] = length(s)
          if (w[NR, i] > m[i]) m[i] = w[NR, i] } }
      END { for (r = 1; r <= NR; r++) { line = ""; start = 1
              if (hid) { line = c[r, 1] "\t"; start = 2 }
              for (i = start; i <= n[r]; i++) { line = line c[r, i]
                  if (i < n[r]) line = line sprintf("%" (m[i] - w[r, i] + 2) "s", "") }
              print line } }'
}
strip_ansi() { sed 's/\x1b\[[0-9;]*m//g'; }

# Preview / report helpers
section() { printf '\n%s%s▌ %s%s\n' "$C_PINK" "$C_B" "$*" "$C_RST"; }
# table "COL\tCOL" < tsv   — aligned table with a dim header
table() { { printf '%s\n' "$1" | sed "s/^/$C_DIM/; s/\$/$C_RST/"; cat; } | awsfz_align 0; }
kv() { jqf 'kv' -r; }          # object on stdin → coloured key/value lines

# Plain-text output of a source (for -l and pipes): header + rows, no id/colours
awsfz_plain() { # $1=header $2=source-fn
    { printf 'HDR\t%s\n' "$1"; "$2"; } | strip_ansi | awsfz_align 1 | cut -f2-
}

awsfz_page() {   # stdin → less (tty) or stdout
    if [ -t 1 ]; then less -R --prompt="q: back  /: search  (${TOOL})"; else cat; fi
}
awsfz_json() { jq -C "${1:-.}" | awsfz_page; }

# --- Interaction ----------------------------------------------------------------
awsfz_ask() {   # "Prompt" [default] → answer on stdout
    local a
    read -r -e -p "${C_CYAN}$1${C_RST} " ${2:+-i "$2"} a </dev/tty >&2 || return 1
    printf '%s' "$a"
}
awsfz_confirm() {  # "Question"  → y/N
    local a
    read -r -p "${C_YEL}$1 [y/N]${C_RST} " a </dev/tty >&2 || return 1
    [[ "$a" =~ ^[Yy]([Ee][Ss])?$ ]]
}
awsfz_confirm_typed() {  # "What happens" WORD  → must type WORD
    local a
    printf '%s%s%s\n' "$C_RED$C_B" "$1" "$C_RST" >&2
    read -r -p "Type ${C_B}$2${C_RST} to confirm: " a </dev/tty >&2 || return 1
    [ "$a" = "$2" ] || { warn "not confirmed"; return 1; }
}
awsfz_pause() { read -rsn1 -p "${C_DIM}press any key to go back${C_RST}" </dev/tty >&2; echo >&2; }

# Copy to the tmux buffer + local clipboard (OSC 52), or print outside tmux
awsfz_copy() {
    if [ -n "${TMUX:-}" ]; then
        printf '%s' "$1" | tmux load-buffer -w - 2>/dev/null || tmux set-buffer -- "$1"
        tmux display-message "copied: ${2:-$1}" 2>/dev/null
    else
        printf '%s\n' "$1"
    fi
}

# Run a command in a new tmux window (or inline outside tmux). The window keeps
# the profile/region and pauses when the command fails.
awsfz_window() {  # name cmd...
    local name="$1"; shift
    if [ -z "${TMUX:-}" ]; then "$@"; return; fi
    local cmd; cmd="$(printf '%q ' "$@")"
    tmux new-window -n "$name" \
        ${AWS_PROFILE:+-e "AWS_PROFILE=$AWS_PROFILE"} \
        ${AWS_REGION:+-e "AWS_REGION=$AWS_REGION" -e "AWS_DEFAULT_REGION=$AWS_REGION"} \
        "$cmd; rc=\$?; [ \$rc -ne 0 ] && { echo; read -rsn1 -p \"[$name exited \$rc] press any key\"; }"
}

awsfz_report_path() {  # name ext → ~/aws-reports/<name>-<profile>-<ts>.<ext>
    mkdir -p "$AWSFZ_REPORTS"
    printf '%s/%s-%s-%s.%s' "$AWSFZ_REPORTS" "$1" "${AWS_PROFILE:-env}" "$(date +%Y%m%d-%H%M%S)" "$2"
}

# --- The picker -------------------------------------------------------------------
# awsfz_pick [options]
#   --source FN    prints TSV rows: id<TAB>col<TAB>col...  (also used by ctrl-r)
#   --header COLS  tab-separated column titles
#   --title T      prompt prefix
#   --keys TEXT    key help shown under the header
#   --preview FN   called as FN <id>
#   --expect K,K   extra keys that return to the caller (enter always does)
#   --multi        allow Tab-marking
#   --copy FN      ctrl-y copies the output of FN <id> (default: the id)
#   --bind B       extra raw fzf --bind
# Sets PICK_KEY (empty for enter) and PICK_IDS[]; returns 1 on esc.
# The query is kept between calls in the same tool (PICK_QUERY).
PICK_QUERY=""
awsfz_pick() {
    local src="" hdr="" title="$TOOL" keys="" prev="" expect="" multi="" copy="" binds=()
    while [ $# -gt 0 ]; do
        case "$1" in
            --source) src="$2"; shift 2 ;;   --header) hdr="$2"; shift 2 ;;
            --title) title="$2"; shift 2 ;;  --keys) keys="$2"; shift 2 ;;
            --preview) prev="$2"; shift 2 ;; --expect) expect="$2"; shift 2 ;;
            --multi) multi=1; shift ;;       --copy) copy="$2"; shift 2 ;;
            --bind) binds+=(--bind "$2"); shift 2 ;;
            *) die "awsfz_pick: bad option $1" ;;
        esac
    done
    export AWSFZ_HEADER="$hdr"
    local rows="$AWSFZ_TMP/rows.$src"
    [ -f "$rows" ] || awsfz_rows "$src" >/dev/null
    [ -s "$rows" ] || { warn "nothing found ($(awsfz_where))"; return 1; }

    local aligned hline
    aligned="$( { printf 'HDR\t%s\n' "$hdr"; cat "$rows"; } | awsfz_align 1)"
    hline="$(head -1 <<<"$aligned" | cut -f2-)"
    local n; n="$(wc -l <"$rows")"

    local out
    out="$(tail -n +2 <<<"$aligned" | fzf \
        --ansi --reverse --border=rounded --height=100% --info=inline-right \
        --delimiter=$'\t' --with-nth=2.. --no-hscroll \
        ${multi:+--multi} --print-query --query="$PICK_QUERY" \
        --prompt="$title [$(awsfz_where)] > " \
        --border-label=" $title · $n " --border-label-pos=3 \
        --header="$hline"$'\n'"${C_DIM}${keys:+$keys · }?: preview · ctrl-r: refresh · ctrl-y: copy · esc: back${C_RST}" \
        --header-first \
        ${prev:+--preview="'$SELF' --_call $prev {1}"} \
        --preview-window='down,50%,border-top,wrap' \
        --bind='?:toggle-preview,ctrl-/:change-preview-window(right,55%,border-left|hidden|down,50%,border-top)' \
        --bind="ctrl-r:reload(AWSFZ_RELOAD=1 '$SELF' --_call awsfz_rows '$src' 2>/dev/null)" \
        --bind="ctrl-y:execute-silent('$SELF' --_call awsfz_copy_id '$copy' {1})" \
        "${binds[@]}" \
        --expect="${expect:-ctrl-c}")" || return 1

    PICK_QUERY="$(sed -n 1p <<<"$out")"
    PICK_KEY="$(sed -n 2p <<<"$out")"
    mapfile -t PICK_IDS < <(tail -n +3 <<<"$out" | cut -f1)
    [ "${#PICK_IDS[@]}" -gt 0 ] || return 1
    PICK_ID="${PICK_IDS[0]}"
}

# Runs a source, saves raw rows for the next pick, prints aligned rows for fzf.
awsfz_rows() {
    local src="$1" rows="$AWSFZ_TMP/rows.$1"
    "$src" >"$rows.part" || { rm -f "$rows.part"; return 1; }
    mv "$rows.part" "$rows"
    { printf 'HDR\t%s\n' "${AWSFZ_HEADER:-}"; cat "$rows"; } | awsfz_align 1 | tail -n +2
}
awsfz_copy_id() { local v="$2"; [ -n "$1" ] && v="$("$1" "$2")"; awsfz_copy "$v"; }
