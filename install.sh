#!/usr/bin/env bash
# Install terminal-maxxing into $HOME (Linux & macOS, Bash & Zsh).
#   ./install.sh            copy configs + install tools (nvim, lazygit, fd, delta, fzf, ...)
#   ./install.sh --no-tools configs only
#   ./install.sh --no-mods  skip the Claude Code mods (blast-radius, replay-theater, token-weather)
#   ./install.sh --no-fonts skip installing bundled coding/terminal fonts
#   ./install.sh --dry-run  show what would change
# Anything it replaces is backed up to ~/.dotfile-backups/install-<timestamp>/.
# No sudo needed: on Linux tools go into ~/.local/bin; on macOS Homebrew is used.
set -euo pipefail

OS="$(uname -s)"
REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
SRC="$REPO_ROOT/home"
BACKUP="$HOME/.dotfile-backups/install-$(date +%Y%m%d%H%M%S)"
TOOLS=1 DRY="" MODS=1 FONTS=1
for a in "$@"; do
    case "$a" in
        --no-tools) TOOLS="" ;;
        --no-mods)  MODS="" ;;
        --no-fonts) FONTS="" ;;
        --dry-run)  DRY=1 ;;
        -h|--help)  sed -n '2,9p' "$0"; exit 0 ;;
        *) echo "unknown option: $a" >&2; exit 2 ;;
    esac
done

say()  { printf '\033[38;5;141m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[38;5;215m!!\033[0m  %s\n' "$*"; }
run()  { if [ -n "$DRY" ]; then echo "    would: $*"; else "$@"; fi; }

#--------------------------------------------------------------------------
# 1. Configs
#--------------------------------------------------------------------------
say "Copying configs into $HOME (backups → $BACKUP)"
cd "$SRC"
find . -type f | sort | while read -r f; do
    rel="${f#./}" dst="$HOME/$rel"
    # .zshrc is handled separately below so existing Zsh configs are preserved
    [ "$rel" = ".zshrc" ] && continue
    if [ -e "$dst" ] && [ ! -L "$dst" ] && cmp -s "$f" "$dst"; then continue; fi
    # keep this machine's own key overrides
    case "$rel" in .config/ec2-fzf/keymap|.config/ec2-fzf/ssm-profiles) [ -e "$dst" ] && continue ;; esac
    if [ -e "$dst" ] || [ -L "$dst" ]; then
        run mkdir -p "$BACKUP/$(dirname "$rel")"
        [ -e "$dst" ] && run cp -pL "$dst" "$BACKUP/$rel"
        echo "    update  ~/$rel"
        [ -L "$dst" ] && run rm -f "$dst"
    else
        echo "    new     ~/$rel"
    fi
    run mkdir -p "$(dirname "$dst")"
    run cp -p "$f" "$dst"
done

# Zsh integration: install ~/.zshrc if missing; otherwise append source hook safely
ZSH_HOOK='[[ -r "$HOME/.config/terminal-maxxing/shell.zsh" ]] && source "$HOME/.config/terminal-maxxing/shell.zsh"'
if [ ! -e "$HOME/.zshrc" ] && [ ! -L "$HOME/.zshrc" ]; then
    echo "    new     ~/.zshrc"
    run cp -p "$SRC/.zshrc" "$HOME/.zshrc"
elif ! grep -q 'terminal-maxxing/shell.zsh' "$HOME/.zshrc" 2>/dev/null; then
    echo "    append  ~/.zshrc (source ~/.config/terminal-maxxing/shell.zsh)"
    run mkdir -p "$BACKUP"
    run cp -pL "$HOME/.zshrc" "$BACKUP/.zshrc"
    if [ -z "$DRY" ]; then
        printf '\n# >>> terminal-maxxing >>>\n%s\n# <<< terminal-maxxing <<<\n' "$ZSH_HOOK" >> "$HOME/.zshrc"
    fi
else
    echo "    ok      ~/.zshrc (already sources terminal-maxxing/shell.zsh)"
fi

run chmod +x "$HOME"/bin/* "$HOME"/aws-tools/bin/* "$HOME"/clssh.sh "$HOME"/fh.sh \
    "$HOME"/tmux-new-session.sh "$HOME"/.claude/hooks/tmux-claude-state.sh \
    "$HOME"/.gemini/hooks/tmux-gemini-state.sh 2>/dev/null || true

# Load updated PATH (Homebrew + GNU tools on macOS, ~/.local/bin, ~/bin) for the rest of install.sh
[ -r "$HOME/.config/terminal-maxxing/path.sh" ] && . "$HOME/.config/terminal-maxxing/path.sh"

# Theme files (lazygit + starship colours) for the current theme; keeps your choice (default Dracula)
say "Theme: $( [ -r "$HOME/.config/terminal-maxxing/theme" ] && cat "$HOME/.config/terminal-maxxing/theme" || echo dracula) (change: Alt+m → Options → Theme, or tm-theme)"
run "$HOME/bin/tm-theme" sync || warn "tm-theme sync failed; run it again after installing"

#--------------------------------------------------------------------------
# 2. Tools
#--------------------------------------------------------------------------
gh_latest() { curl -fsSL "https://api.github.com/repos/$1/releases/latest" \
              | python3 -c 'import sys,json;print(json.load(sys.stdin)["tag_name"])'; }
ver_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1)" = "$2" ]; }  # $1 >= $2

if [ -n "$TOOLS" ] && [ "$OS" = "Darwin" ]; then
    if command -v brew >/dev/null 2>&1; then
        brew_missing=()
        for pkg in bash coreutils gnu-sed grep findutils util-linux neovim fzf lazygit fd git-delta tmux jq gnupg pinentry pinentry-mac bat starship lsd ripgrep zoxide atuin awscli k9s cloudflared; do
            brew list --formula "$pkg" >/dev/null 2>&1 || brew_missing+=("$pkg")
        done
        if [ ${#brew_missing[@]} -gt 0 ]; then
            say "Installing missing Homebrew packages: ${brew_missing[*]}"
            run brew install "${brew_missing[@]}"
        else
            say "Homebrew CLI dependencies ok"
        fi
        # Refresh PATH after brew install
        [ -r "$HOME/.config/terminal-maxxing/path.sh" ] && . "$HOME/.config/terminal-maxxing/path.sh"
    else
        warn "Homebrew not found on macOS — install from https://brew.sh then re-run ./install.sh"
    fi
elif [ -n "$TOOLS" ]; then
    case "$(uname -m)" in
        x86_64)  A=x86_64  NA=x86_64 LA=x86_64 ;;
        aarch64|arm64) A=aarch64 NA=arm64 LA=arm64 ;;
        *) warn "unsupported arch $(uname -m); skipping tools"; TOOLS="" ;;
    esac
    if [ -n "$TOOLS" ]; then
        for c in curl tar python3 git; do command -v "$c" >/dev/null || { warn "$c missing — needed to install tools"; exit 1; }; done
        TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
        mkdir -p "$HOME/.local/bin" "$HOME/.local/opt"
        export PATH="$HOME/.local/bin:$PATH"

        # Neovim (LazyVim needs >= 0.11)
        have=$(nvim --version 2>/dev/null | sed -n '1s/^NVIM v//p') || true
        if [ -z "$have" ] || ! ver_ge "$have" 0.11.0; then
            t=$(gh_latest neovim/neovim); say "Installing Neovim $t (had: ${have:-none})"
            if [ -z "$DRY" ]; then
                curl -fsSL "https://github.com/neovim/neovim/releases/download/$t/nvim-linux-$NA.tar.gz" -o "$TMP/nvim.tgz"
                rm -rf "$HOME/.local/opt/nvim"; mkdir -p "$HOME/.local/opt/nvim"
                tar -xzf "$TMP/nvim.tgz" -C "$HOME/.local/opt/nvim" --strip-components=1
                ln -sf "$HOME/.local/opt/nvim/bin/nvim" "$HOME/.local/bin/nvim"
            fi
        else say "Neovim $have ok"; fi

        # fzf (fzf --bash/--zsh needs >= 0.48)
        have=$(fzf --version 2>/dev/null | awk '{print $1}') || true
        if [ -z "$have" ] || ! ver_ge "$have" 0.48; then
            t=$(gh_latest junegunn/fzf); say "Installing fzf $t (had: ${have:-none})"
            if [ -z "$DRY" ]; then curl -fsSL "https://github.com/junegunn/fzf/releases/download/$t/fzf-${t#v}-linux_$( [ $A = x86_64 ] && echo amd64 || echo arm64 ).tar.gz" | tar -xz -C "$HOME/.local/bin" fzf; fi
        else say "fzf $have ok"; fi

        if ! command -v lazygit >/dev/null; then
            t=$(gh_latest jesseduffield/lazygit); say "Installing lazygit $t"
            if [ -z "$DRY" ]; then curl -fsSL "https://github.com/jesseduffield/lazygit/releases/download/$t/lazygit_${t#v}_linux_$LA.tar.gz" | tar -xz -C "$TMP" lazygit && install -m755 "$TMP/lazygit" "$HOME/.local/bin/"; fi
        else say "lazygit ok"; fi

        if ! command -v fd >/dev/null; then
            t=$(gh_latest sharkdp/fd); say "Installing fd $t"
            if [ -z "$DRY" ]; then curl -fsSL "https://github.com/sharkdp/fd/releases/download/$t/fd-$t-$A-unknown-linux-gnu.tar.gz" | tar -xz -C "$TMP" && install -m755 "$TMP"/fd-*/fd "$HOME/.local/bin/"; fi
        else say "fd ok"; fi

        if ! command -v delta >/dev/null; then
            t=$(gh_latest dandavison/delta); say "Installing delta $t"
            if [ -z "$DRY" ]; then curl -fsSL "https://github.com/dandavison/delta/releases/download/$t/delta-$t-$A-unknown-linux-gnu.tar.gz" | tar -xz -C "$TMP" && install -m755 "$TMP"/delta-*/delta "$HOME/.local/bin/"; fi
        else say "delta ok"; fi

        if ! command -v zoxide >/dev/null; then
            t=$(gh_latest ajeetdsouza/zoxide); say "Installing zoxide $t"
            if [ -z "$DRY" ]; then curl -fsSL "https://github.com/ajeetdsouza/zoxide/releases/download/$t/zoxide-${t#v}-$A-unknown-linux-musl.tar.gz" | tar -xz -C "$TMP" zoxide && install -m755 "$TMP/zoxide" "$HOME/.local/bin/"; fi
        else say "zoxide ok"; fi

        if ! command -v atuin >/dev/null; then
            t=$(gh_latest atuinsh/atuin); say "Installing atuin $t"
            if [ -z "$DRY" ]; then curl -fsSL "https://github.com/atuinsh/atuin/releases/download/$t/atuin-$A-unknown-linux-musl.tar.gz" | tar -xz -C "$TMP" && install -m755 "$TMP"/atuin-*/atuin "$HOME/.local/bin/"; fi
        else say "atuin ok"; fi

        # tmux >= 3.4 so menus take theme colours (Debian 12 backports fallback)
        have=$(tmux -V 2>/dev/null | awk '{print $2}') || true
        if [ -n "$have" ] && ! ver_ge "${have%[a-z]}" 3.4 && grep -q '^12' /etc/debian_version 2>/dev/null \
           && command -v dpkg-deb >/dev/null && command -v xz >/dev/null; then
            TV=3.5a-2~bpo12+1 DA=$( [ $A = x86_64 ] && echo amd64 || echo arm64 )
            say "Installing tmux ${TV%%-*} into ~/.local/bin (had: $have)"
            if [ -z "$DRY" ]; then
                if curl -fsSL "https://deb.debian.org/debian/pool/main/t/tmux/tmux_${TV}_$DA.deb" -o "$TMP/tmux.deb" \
                   && sum=$(curl -fsSL "https://deb.debian.org/debian/dists/bookworm-backports/main/binary-$DA/Packages.xz" | xz -dc \
                            | awk -v v="$TV" '/^Package: /{p=($2=="tmux")} p&&/^Version: /{ok=($2==v)} p&&ok&&/^SHA256: /{print $2; exit}') \
                   && [ -n "$sum" ] && echo "$sum  $TMP/tmux.deb" | sha256sum -c --quiet \
                   && dpkg-deb -x "$TMP/tmux.deb" "$TMP/tmux" && ! ldd "$TMP/tmux/usr/bin/tmux" | grep -q 'not found'; then
                    install -m755 "$TMP/tmux/usr/bin/tmux" "$HOME/.local/bin/tmux"
                    mkdir -p "$HOME/.local/share/man/man1" && cp "$TMP/tmux/usr/share/man/man1/tmux.1.gz" "$HOME/.local/share/man/man1/"
                    pgrep -u "$USER" -x tmux >/dev/null && warn "tmux ${TV%%-*} installed: run 'tmux kill-server' (closes sessions) and start tmux again to use it"
                else warn "tmux ${TV%%-*}: download or checksum failed; keeping $have (menus use the terminal's colours)"; fi
            fi
        elif [ -n "$have" ]; then say "tmux $have ok"; fi
    fi
fi

if [ -n "$TOOLS" ]; then
    # Build compiled Go companion engine (tm-core: status-bar daemon + parallel doctor; stdlib only)
    GO_DIR="$(cd "$SRC/.." && pwd)/go"
    if [ -f "$GO_DIR/go.mod" ] && command -v go >/dev/null 2>&1; then
        say "Building tm-core (Go status-bar daemon & parallel doctor) → ~/.local/bin/tm-core"
        run mkdir -p "$HOME/.local/bin"
        if [ -z "$DRY" ]; then
            (cd "$GO_DIR" && go build -ldflags="-s -w" -o "$HOME/.local/bin/tm-core" ./cmd/tm-core) || warn "tm-core build failed; bash fallbacks remain active"
        else
            echo "    would: (cd $GO_DIR && go build -ldflags=\"-s -w\" -o $HOME/.local/bin/tm-core ./cmd/tm-core)"
        fi
    fi

    # tmux plugin manager + plugins (tmux-fzf; the bar theme is ~/.config/tmux/plugins/tmux-dracula-oasis, copied above)
    if [ ! -d "$HOME/.tmux/plugins/tpm" ]; then
        say "Installing tmux plugin manager"
        run git clone -q --depth 1 https://github.com/tmux-plugins/tpm "$HOME/.tmux/plugins/tpm"
    fi
    if [ -z "$DRY" ] && command -v tmux >/dev/null; then
        "$HOME/.tmux/plugins/tpm/bin/install_plugins" >/dev/null 2>&1 || warn "tmux plugins: run prefix+I inside tmux"
    fi

    # Neovim plugins, including every theme's colour scheme (else Neovim falls back until its next start)
    if [ -z "$DRY" ] && command -v nvim >/dev/null; then
        say "Installing Neovim plugins (colour schemes for every theme)"
        if command -v timeout >/dev/null 2>&1; then
            timeout 600 nvim --headless "+Lazy! install" +qa >/dev/null 2>&1 || warn "Neovim plugins: open nvim and run :Lazy install"
        else
            nvim --headless "+Lazy! install" +qa >/dev/null 2>&1 || warn "Neovim plugins: open nvim and run :Lazy install"
        fi
    fi
fi

#--------------------------------------------------------------------------
# 3. Claude Code & Gemini CLI hooks (merged into settings.json, never replaced)
#--------------------------------------------------------------------------
say "Adding Claude Code tmux hooks to ~/.claude/settings.json"
if [ -z "$DRY" ]; then
    mkdir -p "$HOME/.claude"
    [ -f "$HOME/.claude/settings.json" ] && cp -p "$HOME/.claude/settings.json" "$HOME/.claude/settings.json.bak-$(date +%Y%m%d%H%M%S)"
    python3 - <<'EOF'
import json, os
p = os.path.expanduser("~/.claude/settings.json")
d = json.load(open(p)) if os.path.exists(p) else {}
hooks = d.setdefault("hooks", {})
cmd = "~/.claude/hooks/tmux-claude-state.sh"
for ev, arg in [("UserPromptSubmit","working"),("Notification","waiting"),("PostToolUse","resume"),("Stop","done"),("SessionEnd","clear")]:
    lst = hooks.setdefault(ev, [])
    c = f"{cmd} {arg}"
    if not any(h.get("command") == c for g in lst for h in g.get("hooks", [])):
        lst.append({"hooks": [{"type": "command", "command": c, "timeout": 5}]})
# sub-agents sidebar: opens when Claude launches agents (claude-agents hook)
c = "~/bin/claude-agents hook"
lst = hooks.setdefault("PreToolUse", [])
if not any(h.get("command") == c for g in lst for h in g.get("hooks", [])):
    lst.append({"matcher": "Agent|Task|Workflow", "hooks": [{"type": "command", "command": c, "timeout": 5}]})
json.dump(d, open(p, "w"), indent=2); open(p, "a").write("\n")
EOF
fi

say "Configuring Antigravity CLI (agy) hooks & Gemini 4 Neon default"
if [ -z "$DRY" ]; then
    mkdir -p "$HOME/.gemini/config" "$HOME/.gemini/antigravity-cli"
    [ -f "$HOME/.gemini/config/hooks.json" ] && cp -p "$HOME/.gemini/config/hooks.json" "$HOME/.gemini/config/hooks.json.bak-$(date +%Y%m%d%H%M%S)"
    [ -f "$HOME/.gemini/antigravity-cli/settings.json" ] && cp -p "$HOME/.gemini/antigravity-cli/settings.json" "$HOME/.gemini/antigravity-cli/settings.json.bak-$(date +%Y%m%d%H%M%S)"
    python3 - <<'EOF'
import json, os

# 1. Antigravity CLI default model -> Gemini 4 Neon (High) if not already set
sp = os.path.expanduser("~/.gemini/antigravity-cli/settings.json")
sd = json.load(open(sp)) if os.path.exists(sp) else {}
sd.setdefault("model", "Gemini 4 Neon (High)")
json.dump(sd, open(sp, "w"), indent=2); open(sp, "a").write("\n")

# 2. Antigravity global hooks -> ~/.gemini/config/hooks.json
hp = os.path.expanduser("~/.gemini/config/hooks.json")
hd = json.load(open(hp)) if os.path.exists(hp) else {}
cmd = os.path.expanduser("~/.gemini/hooks/tmux-gemini-state.sh")
hd["terminal-maxxing-tmux"] = {
    "SessionStart": [{"hooks": [{"type": "command", "command": f"{cmd} clear", "timeout": 5}]}],
    "PreInvocation": [{"hooks": [{"type": "command", "command": f"{cmd} working", "timeout": 5}]}],
    "PostToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": f"{cmd} resume", "timeout": 5}]}],
    "Stop": [{"hooks": [{"type": "command", "command": f"{cmd} done", "timeout": 5}]}],
}
json.dump(hd, open(hp, "w"), indent=2); open(hp, "a").write("\n")
EOF
fi

say "Configuring Gemini CLI hooks & default model (gemini-4-neon) in ~/.gemini/settings.json"
if [ -z "$DRY" ]; then
    mkdir -p "$HOME/.gemini"
    [ -f "$HOME/.gemini/settings.json" ] && cp -p "$HOME/.gemini/settings.json" "$HOME/.gemini/settings.json.bak-$(date +%Y%m%d%H%M%S)"
    python3 - <<'EOF'
import json, os
p = os.path.expanduser("~/.gemini/settings.json")
d = json.load(open(p)) if os.path.exists(p) else {}
model = d.setdefault("model", {})
model.setdefault("name", "gemini-4-neon")
hooks = d.setdefault("hooks", {})
cmd = os.path.expanduser("~/.gemini/hooks/tmux-gemini-state.sh")
for ev, arg in [("BeforeAgent","working"),("Notification","waiting"),("AfterTool","resume"),("AfterAgent","done"),("SessionEnd","clear")]:
    lst = hooks.setdefault(ev, [])
    c = f"{cmd} {arg}"
    if not any(h.get("command") == c for g in lst for h in g.get("hooks", [])):
        lst.append({"hooks": [{"type": "command", "command": c, "timeout": 5000}]})
json.dump(d, open(p, "w"), indent=2); open(p, "a").write("\n")
EOF
fi

#--------------------------------------------------------------------------
# 3b. Claude Code mods from anthropics/claude-code-playground (user scope).
#     Kept as a sparse clone in ~/.local/share/claude-code-playground; the plugins
#     are read from there, so `git -C <that dir> pull` updates them.
#--------------------------------------------------------------------------
MODS_DIR="$HOME/.local/share/claude-code-playground"
MODS_MKT="claude-code-playground-mods"
if [ -n "$MODS" ] && command -v claude >/dev/null; then
    cv=$(claude --version 2>/dev/null | awk '{print $1}')
    if ! ver_ge "${cv:-0}" 2.1.287; then
        warn "Claude Code ${cv:-?} is older than 2.1.287 (mods need it): skipping mods. Run 'claude update', then ./install.sh again"
    else
        say "Claude Code mods: blast-radius, replay-theater, token-weather"
        if [ -d "$MODS_DIR/.git" ]; then
            run git -C "$MODS_DIR" pull -q --ff-only || warn "could not update $MODS_DIR"
        else
            run git clone -q --depth 1 --filter=blob:none --sparse https://github.com/anthropics/claude-code-playground.git "$MODS_DIR"
            run git -C "$MODS_DIR" sparse-checkout set claude-code/mods
        fi
        if ! claude plugin marketplace list 2>/dev/null | grep -q "$MODS_MKT"; then
            run claude plugin marketplace add "$MODS_DIR/claude-code/mods"
        else
            run claude plugin marketplace update "$MODS_MKT" >/dev/null 2>&1 || true
        fi
        for p in blast-radius replay-theater token-weather; do
            if claude plugin list 2>/dev/null | grep -q "$p@$MODS_MKT"; then echo "    ok      $p"
            else run claude plugin install "$p@$MODS_MKT" --scope user; fi
        done
    fi
fi

#--------------------------------------------------------------------------
# 3c. Bundled coding & terminal fonts (fonts/*/dist/ttf/*.ttf)
#--------------------------------------------------------------------------
if [ -n "$FONTS" ] && [ -d "$REPO_ROOT/fonts" ]; then
    if [ "$OS" = "Darwin" ]; then
        FONT_DEST="$HOME/Library/Fonts"
    else
        FONT_DEST="$HOME/.local/share/fonts/terminal-maxxing"
    fi
    font_changed=0
    say "Checking bundled fonts → $FONT_DEST"
    for ttf in "$REPO_ROOT"/fonts/*/dist/ttf/*.ttf; do
        [ -f "$ttf" ] || continue
        base="$(basename "$ttf")"
        dst="$FONT_DEST/$base"
        if [ -f "$dst" ] && cmp -s "$ttf" "$dst"; then continue; fi
        echo "    font    $base"
        run mkdir -p "$FONT_DEST"
        run cp -p "$ttf" "$dst"
        font_changed=1
    done
    if [ "$font_changed" -eq 1 ] && [ "$OS" != "Darwin" ] && command -v fc-cache >/dev/null 2>&1; then
        run fc-cache -f "$FONT_DEST" >/dev/null 2>&1 || true
    fi
fi

#--------------------------------------------------------------------------
# 4. Report what's still missing (these come from your OS package manager)
#--------------------------------------------------------------------------
missing=()
for c in tmux git jq gpg pinentry-curses python3 aws session-manager-plugin gotoaws bat starship lsd rg claude agy gemini cf wrangler cloudflared herdr kubectl; do command -v "$c" >/dev/null || missing+=("$c"); done
python3 -c "import boto3" 2>/dev/null || missing+=("python3-boto3 (aws-* bulk lookups)")
echo
say "Done."
[ -d "$BACKUP" ] && echo "    Replaced files backed up in $BACKUP"
if [ ${#missing[@]} -gt 0 ]; then
    warn "Not found on this machine: ${missing[*]}"
    if [ "$OS" = "Darwin" ]; then
        echo "    macOS (Homebrew): brew install tmux git jq gnupg pinentry pinentry-mac bat ripgrep lsd starship awscli k9s"
        echo "    session-manager-plugin: brew install --cask session-manager-plugin"
        echo "    boto3: python3 -m pip install --user --break-system-packages boto3"
    else
        echo "    Debian/Ubuntu: sudo apt install tmux git jq gnupg pinentry-curses bat ripgrep lsd   (bat may install as 'batcat')"
        echo "    starship: curl -sS https://starship.rs/install.sh | sh -s -- -b ~/.local/bin"
        echo "    aws: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
    fi
    echo "    claude: https://docs.claude.com/en/docs/claude-code/setup   gemini: https://geminicli.com   herdr/gotoaws: optional"
fi
cat <<'EOF'

Next steps:
  1. Open a new shell (or: source ~/.zshrc / source ~/.bashrc), then inside tmux: prefix + r
  2. Run tm-setup (or Alt+m F in tmux): logins for Jira / Confluence, Jenkins, Zabbix and
     incident.io (each tested), encrypted clipboard history, status bar and menu choices,
     then a health check. Safe to run again any time.
  3. Run nvim once — it installs plugins and language servers by itself
  4. myhelp = cheat sheet; Alt+m in tmux = launcher menu; Alt+g = Gemini CLI popup (gemini-4-neon)
  5. Machine-specific, not copied: ~/.aws, ~/.ssh, ~/.config/ec2-fzf/keymap entries.
     /opt/shared paths (shared AWS config, bconn) only exist on shared boxes.
EOF
