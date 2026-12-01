#!/bin/bash
HISTFILE=~/.bash_history
set -o history
history | fzf --preview "echo {} | /usr/bin/bat --language=sh --style=plain --color=always" --preview-window=up:50% --bind "enter:execute(echo {} | awk '{ \$1=\"\"; print substr(\$0, index(\$0,\$2)) }' | tmux load-buffer -)+abort"
