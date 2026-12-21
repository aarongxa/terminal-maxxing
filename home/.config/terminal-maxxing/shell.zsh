# ~/.config/terminal-maxxing/shell.zsh — Zsh integration for terminal-maxxing.
# Sourced by ~/.zshrc. Safe alongside custom Zsh configs (Starship, Kitty, Ghostty, etc.).

# PATH (Homebrew + GNU shims on macOS, ~/.local/bin, ~/bin, ~/aws-tools/bin)
[[ -r "$HOME/.config/terminal-maxxing/path.sh" ]] && source "$HOME/.config/terminal-maxxing/path.sh"
[[ -d "$HOME/langs/go/bin" ]] && path+=("$HOME/langs/go/bin")

# Only run interactive setup in interactive shells
[[ -o interactive ]] || return 0

# Cached shell init (starship, fzf): rebuilt automatically when binary updates
__tm_init_zsh() {
    local name="$1" bin_name="$2" f bin
    shift 2
    bin=$(command -v "$bin_name" 2>/dev/null) || return 1
    f="${XDG_CACHE_HOME:-$HOME/.cache}/terminal-maxxing/init-${name}.zsh"
    if [[ ! -s "$f" || "$bin" -nt "$f" ]]; then
        mkdir -p "${f:h}" && "$bin_name" "$@" >"${f}.$$" 2>/dev/null && mv -f "${f}.$$" "$f"
    fi
    [[ -s "$f" ]] && source "$f"
}

# =============================================
# Editor / tools / aliases
# =============================================
export EDITOR=nvim
export VISUAL=nvim
alias lg='lazygit'
alias gf='git-fzf'
alias cff='cloudflare-fzf'
alias ghf='gh-fzf'
alias dkf='docker-fzf'
alias gwf='wt-fzf'
alias pf='ports-fzf'
alias netf='net-fzf'
alias sysf='sys-fzf'
alias tsf='ts-fzf'
alias tms='tm-sesh'
alias tmsnap='tm-snapshot'
alias olf='ollama-fzf'
alias brf='brew-fzf'
alias aia='ai-agents'
alias up='tm-update'
alias upc='tm-update check'
alias lazyvim='nvim'
alias vim='nvim'
alias fh='~/fh.sh'
alias unix2localtime="perl -pe 's/(\d+)/localtime(\$1)/e'"
alias load-aws-helpers='source "$HOME/aws-helpers/aws-helper-commands"'
alias nt="tmux list-sessions >/dev/null 2>&1 && echo 'Attaching to existing tmux session' && sleep .5 && tmux -2 attach || { echo 'Creating new tmux session..' && sleep .5 && sh \"$HOME/tmux-new-session.sh\"; }"
alias t='tmux -2 attach -d'
alias tl='tmux list-sessions'

if command -v lsd >/dev/null 2>&1; then
    alias ls='lsd'
fi

mkcd() {
    mkdir -p "$1" && cd "$1"
}

# =============================================
# Antigravity CLI (agy) & Gemini CLI (default: Gemini 4 Neon High)
# =============================================
export AGY_MODEL="${AGY_MODEL:-gemini-4-neon-high}"
export GEMINI_MODEL="${GEMINI_MODEL:-gemini-4-neon}"
alias agy-ask='gemini-ask'
alias agy-fzf='gemini-fzf'

_tm_agy_model() {
    local m="${1:-${AGY_MODEL:-gemini-4-neon-high}}"
    case "$m" in
        neon|Neon|NEON|gemini-4-neon) echo "gemini-4-neon-high" ;;
        *) echo "$m" ;;
    esac
}

agy() {
    local has_model=0 arg first="${1:-}"
    case "$first" in
        acp|agent|agents|changelog|conversations|help|install|mcp|mic-serve|models|plugin|plugins|remote-control|update|-h|--help|-v|--version)
            command agy "$@"
            return
            ;;
    esac
    for arg in "$@"; do
        case "$arg" in
            --model|--model=*) has_model=1; break ;;
        esac
    done
    if (( has_model )); then
        command agy "$@"
    else
        command agy --model "$(_tm_agy_model)" "$@"
    fi
}

_tm_gemini_model() {
    local m="${1:-${GEMINI_MODEL:-gemini-4-neon}}"
    case "$m" in
        neon|Neon|NEON) echo "gemini-4-neon" ;;
        *) echo "$m" ;;
    esac
}

gemini() {
    local has_model=0 arg first="${1:-}"
    case "$first" in
        mcp|extensions|extension|skills|skill|hooks|hook|gemma|models|-v|--version|-h|--help|--list-models|--list-sessions|--delete-session)
            command gemini "$@"
            return
            ;;
    esac
    for arg in "$@"; do
        case "$arg" in
            -m|--model|-m=*|--model=*) has_model=1; break ;;
        esac
    done
    if (( has_model )); then
        command gemini "$@"
    else
        command gemini -m "$(_tm_gemini_model)" "$@"
    fi
}

# =============================================
# EC2 / AWS helpers
# =============================================
unalias GetInstances GetInstancesAll GetInstancesTable 2>/dev/null
_ec2_need_profile() {
    if [[ -z "${AWS_PROFILE:-}" ]]; then asp; elif [[ -z "${AWS_REGION:-}" ]]; then asr; fi
    [[ -n "${AWS_PROFILE:-}" ]] || { echo "GetInstances: no AWS profile selected" >&2; return 1; }
}
GetInstances()      { _ec2_need_profile && ec2-fzf "$@"; }
GetInstancesAll()   { _ec2_need_profile && ec2-fzf -a "$@"; }
GetInstancesTable() { _ec2_need_profile && ec2-fzf -l "$@"; }

# SSH wrapper: SSM-only hosts -> gotoaws; in tmux, renames window to destination
ssh() {
    local dest="" skip="" arg
    for arg in "$@"; do
        if [[ -n "$skip" ]]; then skip=""; continue; fi
        case "$arg" in
            -b|-c|-D|-E|-e|-F|-I|-i|-J|-L|-l|-m|-O|-o|-p|-Q|-R|-S|-W|-w) skip=1 ;;
            -*) : ;;
            *) dest="$arg"; break ;;
        esac
    done
    dest="${dest##*@}"
    dest="${dest%%:*}"

    local -a ssm cmd
    if [[ -n "$dest" ]]; then
        read -rA ssm < <(command ssh -G "$dest" 2>/dev/null |
            awk '$1 == "proxycommand" && $2 ~ /ec2-ssm-only$/ { print $3, $4, $5; exit }')
    fi
    if (( ${#ssm[@]} == 3 )); then
        echo "→ $dest is SSM-only: gotoaws ec2 session -t ${ssm[1]} --profile ${ssm[2]} --region ${ssm[3]}" >&2
        cmd=(gotoaws ec2 session -t "${ssm[1]}" --profile "${ssm[2]}" --region "${ssm[3]}")
    else
        cmd=(command ssh "$@")
    fi

    if [[ -z "${TMUX:-}" ]]; then
        "${cmd[@]}"
        return
    fi

    if [[ -n "$dest" ]]; then
        tmux set-window-option automatic-rename off 1>/dev/null
        tmux rename-window "$dest"
    fi

    "${cmd[@]}"
    local rc=$?

    tmux set-window-option automatic-rename on 1>/dev/null
    return $rc
}

# =============================================
# Theme sync (tm-theme -> fzf, bat, delta, starship, lazygit)
# =============================================
zmodload -F zsh/stat b:zstat 2>/dev/null || true
__tm_stat_mtime() {
    if (( $+builtins[zstat] )); then
        local -a m
        zstat -A m +mtime -- "$@" 2>/dev/null
        printf '%s ' "${m[@]}"
    else
        stat -c %Y "$@" 2>/dev/null || stat -f %m "$@" 2>/dev/null
    fi
}

__tm_theme_env() {
    export BAT_THEME=Dracula
    export FZF_DEFAULT_OPTS="--color=fg:#f8f8f2,bg:-1,hl:#bd93f9,fg+:#f8f8f2,bg+:#44475a,hl+:#ff79c6,info:#ffb86c,prompt:#50fa7b,pointer:#ff79c6,marker:#ff79c6,spinner:#ffb86c,header:#6272a4,border:#6272a4,gutter:-1"
    if source "$HOME/.config/terminal-maxxing/palette.sh" 2>/dev/null; then
        export BAT_THEME="$TM_BAT"
        export FZF_DEFAULT_OPTS="--color=$TM_FZF_COLORS"
    fi
    __tm_theme_stamp="$(__tm_stat_mtime "$HOME/.config/terminal-maxxing/theme" "$HOME/.config/terminal-maxxing/paint")"
}

__tm_theme_check() {
    local cur
    cur="$(__tm_stat_mtime "$HOME/.config/terminal-maxxing/theme" "$HOME/.config/terminal-maxxing/paint")"
    [[ "$cur" == "${__tm_theme_stamp:-}" ]] || __tm_theme_env
}

__tm_theme_env
autoload -Uz add-zsh-hook
add-zsh-hook precmd __tm_theme_check

[[ -f "$HOME/.config/terminal-maxxing/starship.toml" ]] && export STARSHIP_CONFIG="$HOME/.config/terminal-maxxing/starship.toml"
[[ -f "$HOME/.config/terminal-maxxing/lazygit.yml" ]] &&
    export LG_CONFIG_FILE="$HOME/.config/lazygit/config.yml,$HOME/.config/terminal-maxxing/lazygit.yml"

if command -v fd >/dev/null 2>&1; then
    export FZF_DEFAULT_COMMAND='fd --type f --hidden --follow --exclude .git'
    export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
    export FZF_ALT_C_COMMAND='fd --type d --hidden --follow --exclude .git'
fi
export FZF_CTRL_T_OPTS="--preview 'bat --color=always --style=numbers --line-range=:300 {}'"

# fzf Zsh keybindings + completion (needs fzf >= 0.48)
command -v fzf >/dev/null 2>&1 && __tm_init_zsh fzf fzf --zsh
# zoxide smart frecency cd (`z`, `zi`) & Atuin SQLite context-aware history (overrides Ctrl+R when installed)
command -v zoxide >/dev/null 2>&1 && __tm_init_zsh zoxide zoxide init zsh
command -v atuin >/dev/null 2>&1 && __tm_init_zsh atuin atuin init zsh

# KUBECONFIG from ~/.kubes/*.kubeconfig (if directory exists)
if [[ -d "$HOME/.kubes" ]]; then
    _tm_kc=$(find "$HOME/.kubes" -iname "*.kubeconfig" 2>/dev/null | paste -sd: -)
    [[ -n "$_tm_kc" ]] && export KUBECONFIG="${KUBECONFIG:+$KUBECONFIG:}$_tm_kc"
    unset _tm_kc
fi

# AWS profile / region pickers (asp / asr)
[[ -r "$HOME/asp_fzf_tmux.sh" ]] && source "$HOME/asp_fzf_tmux.sh"

# Zsh completions for myhelp and aws-*
if whence -w compdef >/dev/null 2>&1 || autoload -Uz compinit; then
    _tm_words_comp() {
        local -a words
        words=(${=TM_COMP_WORDS[$service]})
        compadd -a words
    }
    typeset -gA TM_COMP_WORDS
    TM_COMP_WORDS=(
        [myhelp]="start ec2 aws cloudflare net ssh keys bconn alerts theme tmux nvim fzf git claude gemini fail files --login --status --list"
        [cloudflare-fzf]="zones dns workers pages r2 kv d1 tunnels dev deploy whoami menu -l"
        [cff]="zones dns workers pages r2 kv d1 tunnels dev deploy whoami menu -l"
        [net-fzf]="status speed interfaces dns ping trace sockets tune menu -l --offline --parallel --skip-power"
        [netf]="status speed interfaces dns ping trace sockets tune menu -l --offline --parallel --skip-power"
        [sys-fzf]="summary usb procs services displays logs menu -l"
        [sysf]="summary usb procs services displays logs menu -l"
        [ts-fzf]="peers status exit ping send receive netcheck -l"
        [tsf]="peers status exit ping send receive netcheck -l"
        [tm-sesh]="-l sessions zoxide repos"
        [tms]="-l sessions zoxide repos"
        [tm-snapshot]="save restore list auto -l"
        [tmsnap]="save restore list auto -l"
        [gh-fzf]="prs actions issues repos menu -l"
        [ghf]="prs actions issues repos menu -l"
        [docker-fzf]="containers compose images volumes menu -l"
        [dkf]="containers compose images volumes menu -l"
        [brew-fzf]="outdated services installed menu -l"
        [brf]="outdated services installed menu -l"
        [tm-update]="check all brew pip uv pipx npm yarn pnpm bun gh ai nvim tmux rust mas apt macos tm -y --greedy --cleanup -l"
        [up]="check all brew pip uv pipx npm yarn pnpm bun gh ai nvim tmux rust mas apt macos tm -y --greedy --cleanup -l"
        [tm-core]="daemon doctor clip what-changed brief version"
        [aws-ec2]="instances volumes eips amis cost type"
        [aws-vpc]="vpcs subnets sg ip vpn tgw nat endpoints flowlogs peering"
        [aws-cost]="services daily accounts tag forecast sp ri budgets anomalies -A -f"
        [aws-iam]="users reset stale roles whoami"
        [aws-elb]="unused tg"
        [aws-rds]="snapshots endpoints ri"
        [aws-secrets]="params get"
        [aws-logs]="search tail"
        [aws-s3]="sizes expire -f"
        [aws-r53]="find test health domains resolver"
        [aws-cloudfront]="certs functions invalidate"
        [aws-eks]="nodegroups addons kubeconfig upgrade"
        [aws-lambda]="runtimes errors logs"
        [aws-ecr]="images scan login"
        [aws-sfn]="executions failed"
        [aws-events]="schedules"
        [aws-acm]="expiring"
        [aws-waf]="ipsets"
        [aws-apigw]="domains"
        [aws-dynamodb]="backups"
        [aws-elasticache]="endpoints"
        [aws-sqs]="dlq"
        [aws-sns]="subs"
        [aws-kms]="all"
        [aws-backup]="jobs failed copy restore plans vaults points"
        [aws-audit]="-A -o"
        [aws-security]="hub analyzer config inspector -m"
        [aws-ssm]="instances patches commands sessions run update-agent"
        [aws-asg]="activities"
        [aws-alarms]="-a nodata noactions history"
        [aws-cfn]="failed exports drift"
        [aws-health]="-A quotas advisor"
        [aws-rightsize]="ec2 ebs lambda asg ecs rds idle all -n"
        [aws-whoami]="accounts support"
    )
    if whence -w compdef >/dev/null 2>&1; then
        for _tm_cmd in ${(k)TM_COMP_WORDS}; do
            compdef _tm_words_comp "$_tm_cmd"
        done
        unset _tm_cmd
    fi
fi

# Login cheat sheet over SSH (not inside tmux). Quiet: touch ~/.config/myhelp/no-login
if [[ -n "${SSH_CONNECTION:-}" && -z "${TMUX:-}" && -t 1 ]] && command -v myhelp >/dev/null 2>&1; then
    myhelp --login
fi
