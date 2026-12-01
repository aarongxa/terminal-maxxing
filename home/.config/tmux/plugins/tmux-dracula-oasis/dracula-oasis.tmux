#!/usr/bin/env bash
# tmux-dracula-oasis: Team status bar plugin.
# A Dracula-themed copy of tmux-oasis (https://github.com/uhs-robert/tmux-oasis,
# MIT, (c) 2025 Robert). Load it from ~/.tmux.conf with:
#   run '~/.config/tmux/plugins/tmux-dracula-oasis/dracula-oasis.tmux'
CURRENT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
tmux source-file "$CURRENT_DIR/oasis_tmux.conf"
