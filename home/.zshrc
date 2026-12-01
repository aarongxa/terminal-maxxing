# ~/.zshrc — Zsh configuration for terminal-maxxing

# Load terminal-maxxing PATH, aliases, theme sync, fzf, asp/asr, Gemini CLI, completions
[[ -r "$HOME/.config/terminal-maxxing/shell.zsh" ]] && source "$HOME/.config/terminal-maxxing/shell.zsh"

# Starship prompt
if [[ -o interactive ]] && command -v starship >/dev/null 2>&1 && [[ "${TERM:-}" != "dumb" ]]; then
    __tm_init_zsh starship starship init zsh --print-full-init || eval "$(starship init zsh)"
fi
