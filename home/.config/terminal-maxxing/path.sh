# ~/.config/terminal-maxxing/path.sh — POSIX PATH helper (Bash, Zsh, sh/tmux).
# Prepends user bins and, on macOS, Homebrew + GNU tool shims so scripts using
# bash 5, stat -c, date -d, timeout, sed -i, grep -P, flock, setsid work identically.

_tm_prepend_path() {
    [ -d "$1" ] || return 0
    case ":$PATH:" in
        *":$1:"*) ;;
        *) PATH="$1:$PATH" ;;
    esac
}

if [ "$(uname -s 2>/dev/null)" = "Darwin" ]; then
    for _tm_brew in /opt/homebrew /usr/local; do
        [ -d "$_tm_brew/bin" ] || continue
        _tm_prepend_path "$_tm_brew/sbin"
        _tm_prepend_path "$_tm_brew/bin"
        for _tm_gnu in \
            "$_tm_brew/opt/util-linux/bin" \
            "$_tm_brew/opt/findutils/libexec/gnubin" \
            "$_tm_brew/opt/grep/libexec/gnubin" \
            "$_tm_brew/opt/gnu-sed/libexec/gnubin" \
            "$_tm_brew/opt/coreutils/libexec/gnubin"; do
            _tm_prepend_path "$_tm_gnu"
        done
        break
    done
    unset _tm_brew _tm_gnu
fi

_tm_prepend_path "$HOME/aws-tools/bin"
_tm_prepend_path "$HOME/bin"
_tm_prepend_path "$HOME/.local/bin"
unset -f _tm_prepend_path
export PATH
