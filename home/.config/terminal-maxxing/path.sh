# ~/.config/terminal-maxxing/path.sh — POSIX PATH helper (Bash, Zsh, sh/tmux).
# Zero-fork fast path using $OSTYPE; prepends user bins, optional NVM default node bin,
# and on macOS Homebrew + GNU tool shims so scripts using bash 5, stat -c, date -d,
# timeout, sed -i, grep -P, flock, setsid work identically.

_tm_init_path() {
    [ -n "${ZSH_VERSION:-}" ] && setopt local_options null_glob 2>/dev/null || true

    _tm_prepend_path() {
        [ -d "$1" ] || return 0
        case ":$PATH:" in
            *":$1:"*) ;;
            *) PATH="$1:$PATH" ;;
        esac
    }

    # Fast NVM default node bin on PATH (0 forks; avoids ~250-480 ms eager nvm.sh load)
    if [ -d "${NVM_DIR:-$HOME/.nvm}/versions/node" ]; then
        _tm_nvm_dir="${NVM_DIR:-$HOME/.nvm}"
        _tm_nvm_def=""
        [ -r "$_tm_nvm_dir/alias/default" ] && read -r _tm_nvm_def < "$_tm_nvm_dir/alias/default"
        _tm_nvm_bin=""
        if [ -n "$_tm_nvm_def" ]; then
            for _tm_d in "$_tm_nvm_dir/versions/node/v${_tm_nvm_def}"*/bin "$_tm_nvm_dir/versions/node/${_tm_nvm_def}"*/bin; do
                [ -d "$_tm_d" ] && _tm_nvm_bin="$_tm_d"
            done
        fi
        if [ -z "$_tm_nvm_bin" ]; then
            for _tm_d in "$_tm_nvm_dir/versions/node"/*/bin; do
                [ -d "$_tm_d" ] && _tm_nvm_bin="$_tm_d"
            done
        fi
        [ -n "$_tm_nvm_bin" ] && _tm_prepend_path "$_tm_nvm_bin"
        unset _tm_nvm_dir _tm_nvm_def _tm_nvm_bin _tm_d
    fi

    _tm_is_darwin=0
    case "${OSTYPE:-}" in
        darwin*) _tm_is_darwin=1 ;;
        "") [ "$(uname -s 2>/dev/null)" = "Darwin" ] && _tm_is_darwin=1 ;;
    esac

    if [ "$_tm_is_darwin" -eq 1 ]; then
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
    unset _tm_is_darwin

    _tm_prepend_path "$HOME/aws-tools/bin"
    _tm_prepend_path "$HOME/bin"
    _tm_prepend_path "$HOME/.local/bin"
    unset -f _tm_prepend_path
    export PATH
}
_tm_init_path
unset -f _tm_init_path
