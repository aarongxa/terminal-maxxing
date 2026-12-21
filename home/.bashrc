# .bashrc

# tmux (and everything else in ~/.local/bin, ~/bin, plus Homebrew + GNU shims on macOS):
# one-off commands such as `ssh host 'tmux ls'` stop at the "interactive only" line below.
[ -r "$HOME/.config/terminal-maxxing/path.sh" ] && . "$HOME/.config/terminal-maxxing/path.sh"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) PATH="$HOME/.local/bin:$PATH" ;; esac
case ":$PATH:" in *":$HOME/bin:"*) ;; *) PATH="$HOME/bin:$PATH" ;; esac
export PATH

# If sourced from Zsh (e.g. via ~/.zprofile), let ~/.config/terminal-maxxing/shell.zsh handle Zsh
[ -n "${ZSH_VERSION:-}" ] && return 0

# If not running interactively, don't do anything
[ -z "$PS1" ] && return

# =============================================
# PATH exports (add new paths at the beginning)
# =============================================
export PATH="$HOME/.local/bin:$PATH"          # ← Kiro CLI (most important fix)
export PATH="$HOME/bin:$PATH"
export PATH="$PATH:$HOME/langs/go/bin"
export PATH="$HOME/aws-tools/bin:$PATH"        # aws-* lookups + aws-menu (Alt+a)

# Always run the newest tmux when more than one tmux binary exists on PATH.
# Fast path: 0 external forks when only one tmux binary is installed.
_tm_tmux_bins=()
while IFS= read -r _b; do
    [ -n "$_b" ] && _tm_tmux_bins+=("$_b")
done < <(type -ap tmux 2>/dev/null)
if [ "${#_tm_tmux_bins[@]}" -gt 1 ]; then
    _tm_best="" _tm_bestv=""
    for _b in "${_tm_tmux_bins[@]}"; do
        [ -z "$_tm_best" ] && { _tm_best=$_b; continue; }
        [ -n "$_tm_bestv" ] || { _tm_bestv=$("$_tm_best" -V 2>/dev/null); _tm_bestv=${_tm_bestv#tmux }; _tm_bestv=${_tm_bestv#next-}; }
        _v=$("$_b" -V 2>/dev/null); _v=${_v#tmux }; _v=${_v#next-}
        [ -n "$_v" ] && [ "$_v" != "$_tm_bestv" ] && [ "$(printf '%s\n%s\n' "$_tm_bestv" "$_v" | sort -V | tail -1)" = "$_v" ] &&
            { _tm_best=$_b; _tm_bestv=$_v; }
    done
    if [ -n "$_tm_best" ]; then export TM_TMUX=$_tm_best; tmux() { command "$TM_TMUX" "$@"; }; fi
fi
unset _b _v _tm_best _tm_bestv _tm_tmux_bins

# Source global definitions (Debian/Ubuntu usually uses /etc/bash.bashrc)
if [ -f /etc/bash.bashrc ]; then
    . /etc/bash.bashrc
elif [ -f /etc/bashrc ]; then
    . /etc/bashrc
fi

# =============================================
# Environment variables
# =============================================
# Don't clobber TERM inside tmux (it must stay screen-256color for colours/keys)
[ -z "$TMUX" ] && export TERM=xterm

# Make bash prompt more appealing
export PS1="\[\033[38;5;14m\]\u\[\033[0m\]@\[\033[0m\]\[\033[38;5;171m\]\h\[\033[0m\]:\[\033[38;5;10m\]\w\[\033[0m\]\\$ \[\033[0m\]"

# Shell setup that tools print (starship, fzf): saved once and reused, remade when the
# program is updated. Saves ~15 ms per new shell. Delete ~/.cache/terminal-maxxing/init-* to remake.
__tm_init() {   # name program args… → source the saved output of "program args…"
    local f="${XDG_CACHE_HOME:-$HOME/.cache}/terminal-maxxing/init-$1.bash" bin; shift
    hash "$1" 2>/dev/null || return 1
    bin=${BASH_CMDS[$1]}
    if [ ! -s "$f" ] || [ "$bin" -nt "$f" ]; then
        mkdir -p "${f%/*}" && "$@" >"$f.$$" 2>/dev/null && mv -f "$f.$$" "$f"
    fi
    [ -s "$f" ] && . "$f"
}

# NVM: default node bin is already added to PATH by path.sh (0 ms);
# nvm.sh itself (~220-480 ms) is lazy-loaded only when you run `nvm`.
export NVM_DIR="$HOME/.nvm"
if [ -s "$NVM_DIR/nvm.sh" ]; then
    nvm() {
        unset -f nvm
        \. "$NVM_DIR/nvm.sh"
        [ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"
        nvm "$@"
    }
fi

# Starship prompt (must come after PATH is set)
__tm_init starship starship init bash --print-full-init || eval "$(starship init bash)"

# =============================================
# Aliases
# =============================================
alias unix2localtime="perl -pe 's/(\d+)/localtime($1)/e'"
# GetInstances: fzf EC2 picker -> ssh (see ~/bin/ec2-fzf -h). Piped output stays a plain table.
# No AWS profile/region in this shell yet → run asp (or asr) first, so the
# choice sticks here for later commands too. Cancelling the picker aborts.
unalias GetInstances GetInstancesAll GetInstancesTable 2>/dev/null
_ec2_need_profile() {
    if [ -z "$AWS_PROFILE" ]; then asp; elif [ -z "$AWS_REGION" ]; then asr; fi
    [ -n "$AWS_PROFILE" ] || { echo "GetInstances: no AWS profile selected" >&2; return 1; }
}
GetInstances()      { _ec2_need_profile && ec2-fzf "$@"; }
GetInstancesAll()   { _ec2_need_profile && ec2-fzf -a "$@"; }   # include stopped instances
GetInstancesTable() { _ec2_need_profile && ec2-fzf -l "$@"; }   # old table output
alias fh='~/fh.sh'

# lsd replacement for ls
if command -v lsd >/dev/null 2>&1; then
    alias ls='lsd'
fi

# AWS helpers (lazy loading)
alias load-aws-helpers='source "$HOME/aws-helpers/aws-helper-commands"'

# =============================================
# Functions
# =============================================
# SSH wrapper
#  * SSM-only hosts (profiles in ~/.config/ec2-fzf/ssm-profiles, e.g. prod_acct;
#    ssh-config-gen marks them with ec2-ssm-only) open a gotoaws session instead.
#  * In tmux, renames the window to the destination for the duration of the
#    session, then restores automatic renaming on exit.
ssh() {
    # Find the destination: the first positional arg, skipping flags and any
    # option that takes a separate value. This avoids grabbing an '@' that
    # appears inside an option value (e.g. -J user@bastion, -o ProxyJump=...).
    local dest="" skip="" arg
    for arg in "$@"; do
        if [ -n "$skip" ]; then skip=""; continue; fi
        case "$arg" in
            -b|-c|-D|-E|-e|-F|-I|-i|-J|-L|-l|-m|-O|-o|-p|-Q|-R|-S|-W|-w) skip=1 ;;
            -*) : ;;                 # flag without a separate argument
            *) dest="$arg"; break ;; # first positional == destination
        esac
    done
    dest="${dest##*@}"   # strip user@
    dest="${dest%%:*}"   # strip :port / trailing

    # SSM-only host? → gotoaws (args: instance-id profile region)
    local ssm=() cmd
    if [ -n "$dest" ]; then
        read -r -a ssm < <(command ssh -G "$dest" 2>/dev/null |
            awk '$1 == "proxycommand" && $2 ~ /ec2-ssm-only$/ { print $3, $4, $5; exit }')
    fi
    if [ ${#ssm[@]} -eq 3 ]; then
        echo "→ $dest is SSM-only: gotoaws ec2 session -t ${ssm[0]} --profile ${ssm[1]} --region ${ssm[2]}" >&2
        cmd=(gotoaws ec2 session -t "${ssm[0]}" --profile "${ssm[1]}" --region "${ssm[2]}")
    else
        cmd=(command ssh "$@")
    fi

    if [ -z "$TMUX" ]; then
        "${cmd[@]}"
        return
    fi

    if [ -n "$dest" ]; then
        tmux set-window-option automatic-rename off 1>/dev/null
        tmux rename-window "$dest"
    fi

    "${cmd[@]}"
    local rc=$?

    tmux set-window-option automatic-rename on 1>/dev/null
    return $rc
}

# =============================================
# Editor / fzf / bat — colours follow the theme (tm-theme), like tmux, Neovim, lazygit
# =============================================
export EDITOR=nvim
export VISUAL=nvim
alias lg='lazygit'
alias gf='git-fzf'          # git actions menu (also prefix G)
alias cff='cloudflare-fzf'  # Cloudflare fzf picker (also prefix F; leaves `cf` for official Cloudflare CLI)
alias ghf='gh-fzf'          # GitHub PRs / Actions / Issues / Repos (prefix H)
alias dkf='docker-fzf'      # Docker containers / Compose / Images / Volumes (prefix D)
alias gwf='wt-fzf'          # Git worktrees + parallel AI dev (prefix W)
alias pf='ports-fzf'        # Listening TCP ports & process killer (prefix O)
alias netf='net-fzf'        # Network diagnostics, speedtest, DNS GeoDNS, sockets & tuning (prefix N)
alias sysf='sys-fzf'        # Local hardware, USB/docks, processes, services & logs (prefix T)
alias tsf='ts-fzf'          # Tailscale peer SSH, exit nodes, ping & Taildrop file send (prefix S)
alias tms='tm-sesh'         # Zoxide + frecency tmux project sessionizer (Alt+p)
alias tmsnap='tm-snapshot'  # Reboot-proof tmux workspace snapshot / restore (prefix C-s / C-r)
alias olf='ollama-fzf'      # Local Ollama models picker
alias brf='brew-fzf'        # macOS Homebrew outdated / services / packages (prefix B)
alias aia='ai-agents'       # Unified AI agents overview (prefix U)
alias up='tm-update'        # Unified updater (brew, pip, uv, npm, gh, AI CLIs, nvim, tmux)
alias upc='tm-update check' # Parallel outdated check across all package managers
# LazyVim runs on Neovim: 'lazyvim' and 'vim' both open it ('\vim' = plain Vim)
alias lazyvim='nvim'
alias vim='nvim'
# Theme (tm-theme · Alt+m → Options → Theme): fzf colours for every picker (ec2-fzf, asp,
# tmux-fzf, Neovim's fzf-lua), bat/delta, lazygit and the starship prompt. Open shells pick
# up a theme change at their next prompt.
__tm_stat_mtime() {
    stat -c %Y "$@" 2>/dev/null || stat -f %m "$@" 2>/dev/null
}
__tm_theme_env() {
    export BAT_THEME=Dracula
    export FZF_DEFAULT_OPTS="--color=fg:#f8f8f2,bg:-1,hl:#bd93f9,fg+:#f8f8f2,bg+:#44475a,hl+:#ff79c6,info:#ffb86c,prompt:#50fa7b,pointer:#ff79c6,marker:#ff79c6,spinner:#ffb86c,header:#6272a4,border:#6272a4,gutter:-1"
    if . ~/.config/terminal-maxxing/palette.sh 2>/dev/null; then
        export BAT_THEME="$TM_BAT" FZF_DEFAULT_OPTS="--color=$TM_FZF_COLORS"
    fi
    __tm_theme_stamp=$(__tm_stat_mtime ~/.config/terminal-maxxing/theme ~/.config/terminal-maxxing/paint)
}
__tm_theme_check() {
    [ "$(__tm_stat_mtime ~/.config/terminal-maxxing/theme ~/.config/terminal-maxxing/paint)" = "${__tm_theme_stamp-}" ] || __tm_theme_env
}
__tm_theme_env
starship_precmd_user_func=__tm_theme_check
[ -f ~/.config/terminal-maxxing/starship.toml ] && export STARSHIP_CONFIG=~/.config/terminal-maxxing/starship.toml
[ -f ~/.config/terminal-maxxing/lazygit.yml ] &&
    export LG_CONFIG_FILE="$HOME/.config/lazygit/config.yml,$HOME/.config/terminal-maxxing/lazygit.yml"
if command -v fd >/dev/null 2>&1; then
    export FZF_DEFAULT_COMMAND='fd --type f --hidden --follow --exclude .git'
    export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
    export FZF_ALT_C_COMMAND='fd --type d --hidden --follow --exclude .git'
fi
export FZF_CTRL_T_OPTS="--preview 'bat --color=always --style=numbers --line-range=:300 {}'"
# Ctrl+R fuzzy history, Alt+C fuzzy cd. (Ctrl+T is taken by tmux's SSH prompt;
# use 'nvim **<Tab>' for fuzzy file completion instead.)
command -v fzf >/dev/null 2>&1 && __tm_init fzf fzf --bash   # needs fzf >= 0.48
command -v zoxide >/dev/null 2>&1 && __tm_init zoxide zoxide init bash
command -v atuin >/dev/null 2>&1 && __tm_init atuin atuin init bash --disable-up-arrow

# Antigravity CLI (agy) & Gemini CLI (default: Gemini 4 Neon High)
export AGY_MODEL="${AGY_MODEL:-gemini-4-neon-high}"
export GEMINI_MODEL="${GEMINI_MODEL:-gemini-4-neon}"
alias agy-ask='gemini-ask'
alias agy-fzf='gemini-fzf'
_tm_agy_model() {
    local m="${1:-${AGY_MODEL:-gemini-4-neon-high}}"
    case "$m" in neon|Neon|NEON|gemini-4-neon) echo "gemini-4-neon-high" ;; *) echo "$m" ;; esac
}
agy() {
    local has_model=0 arg first="${1:-}"
    case "$first" in
        acp|agent|agents|changelog|conversations|help|install|mcp|mic-serve|models|plugin|plugins|remote-control|update|-h|--help|-v|--version)
            command agy "$@"; return ;;
    esac
    for arg in "$@"; do
        case "$arg" in --model|--model=*) has_model=1; break ;; esac
    done
    if [ "$has_model" -eq 1 ]; then command agy "$@"
    else command agy --model "$(_tm_agy_model)" "$@"; fi
}
_tm_gemini_model() {
    local m="${1:-${GEMINI_MODEL:-gemini-4-neon}}"
    case "$m" in neon|Neon|NEON) echo "gemini-4-neon" ;; *) echo "$m" ;; esac
}
gemini() {
    local has_model=0 arg first="${1:-}"
    case "$first" in
        mcp|extensions|extension|skills|skill|hooks|hook|gemma|models|-v|--version|-h|--help|--list-models|--list-sessions|--delete-session)
            command gemini "$@"; return ;;
    esac
    for arg in "$@"; do
        case "$arg" in -m|--model|-m=*|--model=*) has_model=1; break ;; esac
    done
    if [ "$has_model" -eq 1 ]; then command gemini "$@"
    else command gemini -m "$(_tm_gemini_model)" "$@"; fi
}

# myhelp <Tab> completes topic names
complete -W "start ec2 aws cloudflare net ssh keys bconn alerts theme tmux nvim fzf git claude gemini fail files --login --status --list" myhelp
complete -W "zones dns workers pages r2 kv d1 tunnels dev deploy whoami menu -l" cloudflare-fzf cff
complete -W "status speed interfaces dns ping trace sockets tune menu -l --offline --parallel --skip-power" net-fzf netf
complete -W "summary usb procs services displays logs menu -l" sys-fzf sysf
complete -W "peers status exit ping send receive netcheck -l" ts-fzf tsf
complete -W "-l sessions zoxide repos" tm-sesh tms
complete -W "save restore list auto -l" tm-snapshot tmsnap
complete -W "prs actions issues repos menu -l" gh-fzf ghf
complete -W "containers compose images volumes menu -l" docker-fzf dkf
complete -W "outdated services installed menu -l" brew-fzf brf
complete -W "check all brew pip uv pipx npm yarn pnpm bun gh ai nvim tmux rust mas apt macos tm -y --greedy --cleanup -l" tm-update up
complete -W "daemon doctor clip what-changed brief version" tm-core
# aws-* subcommand completion
complete -W "instances volumes eips amis cost type" aws-ec2
complete -W "vpcs subnets sg ip vpn tgw nat endpoints flowlogs peering" aws-vpc
complete -W "services daily accounts tag forecast sp ri budgets anomalies -A -f" aws-cost
complete -W "users reset stale roles whoami" aws-iam
complete -W "unused tg" aws-elb
complete -W "snapshots endpoints ri" aws-rds
complete -W "params get" aws-secrets
complete -W "search tail" aws-logs
complete -W "sizes expire -f" aws-s3
complete -W "find test health domains resolver" aws-r53
complete -W "certs functions invalidate" aws-cloudfront
complete -W "nodegroups addons kubeconfig upgrade" aws-eks
complete -W "runtimes errors logs" aws-lambda
complete -W "images scan login" aws-ecr
complete -W "executions failed" aws-sfn
complete -W "schedules" aws-events
complete -W "expiring" aws-acm
complete -W "ipsets" aws-waf
complete -W "domains" aws-apigw
complete -W "backups" aws-dynamodb
complete -W "endpoints" aws-elasticache
complete -W "dlq" aws-sqs
complete -W "subs" aws-sns
complete -W "all" aws-kms
complete -W "jobs failed copy restore plans vaults points" aws-backup
complete -W "-A -o" aws-audit
complete -W "hub analyzer config inspector -m" aws-security
complete -W "instances patches commands sessions run update-agent" aws-ssm
complete -W "activities" aws-asg
complete -W "-a nodata noactions history" aws-alarms
complete -W "failed exports drift" aws-cfn
complete -W "-A quotas advisor" aws-health
complete -W "ec2 ebs lambda asg ecs rds idle all -n" aws-rightsize
complete -W "accounts support" aws-whoami

# =============================================
# Other sources
# =============================================

source "$HOME/asp_fzf_tmux.sh"

# Uncomment if you want AWS helpers loaded automatically
# source "$HOME/aws-helpers/aws-helper-commands"

# =============================================
# Kiro CLI integration (optional but recommended)
# =============================================
# Enable Kiro CLI shell integration for better experience
# (auto-completions, prompt info, etc.)
#if command -v kiro-cli >/dev/null 2>&1; then
#    eval "$(kiro-cli init bash)"
#fi

