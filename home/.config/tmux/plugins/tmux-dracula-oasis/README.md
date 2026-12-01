# tmux-dracula-oasis

The team's tmux status bar: a Dracula-themed copy of tmux-oasis
(https://github.com/uhs-robert/tmux-oasis, MIT, (c) 2025 Robert, see LICENSE),
taken from upstream 48657f1 (2026-11-05). Same pills, modules and `@oasis_*`
options; the colours come from `themes/dark/oasis_dracula.conf` (the default flavour).

## Load (in ~/.tmux.conf, after TPM)

    set -g @oasis_flavor "dracula"
    run '~/.config/tmux/plugins/tmux-dracula-oasis/dracula-oasis.tmux'

Not a TPM plugin, so TPM install/update/clean never touch it.
The bar stays wherever `status-position` puts it.

## Change colours

Edit `themes/dark/oasis_dracula.conf`, then `prefix + r`.
The upstream flavours are still here too (e.g. `@oasis_flavor "starlight_dark"`).

## Segment mode (addition, not in upstream)

    set -g @oasis_segments on
    set -g @oasis_module_session_bg "#{@thm_teal}"   # any module: _bg / _fg
    set -g @oasis_module_clock_fg   "#{@thm_fg}"

Every module in `@oasis_status_left/right` becomes its own powerline pill in its
own colour (the `|` groups are ignored), like the Dracula starship-powerline
preset. Hidden modules (`_when` false) drop out and the arrows re-join.
Defaults: `mode` uses the mode colour (purple, orange on prefix, ...); a module
without `_bg` is a grey surface pill. Code: end of `status/build_status.sh`.
