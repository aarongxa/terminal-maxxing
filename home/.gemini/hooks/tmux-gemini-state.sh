#!/usr/bin/env bash
# Gemini CLI hook -> tmux window badge.
# Mirrors ~/.claude/hooks/tmux-claude-state.sh so tmux-dracula-oasis draws the
# agent state icon on tabs and updates the waiting/done status pills.
# No-op outside tmux. Always exits 0 so it can never block Gemini CLI.
state="${1:-}"
[ -n "${TMUX:-}" ] && [ -n "${TMUX_PANE:-}" ] || { cat >/dev/null 2>&1; exit 0; }
input=$(cat 2>/dev/null)

cur=$(tmux display-message -p -t "$TMUX_PANE" '#{@claude_state}' 2>/dev/null)

st() {
  if [ -z "${1:-}" ]; then
    tmux set-option -wu -t "$TMUX_PANE" @claude_state \; set-option -wu -t "$TMUX_PANE" @keeptabs_state \; \
         set-option -wu -t "$TMUX_PANE" @claude_since 2>/dev/null
  else
    kt=$1; [ "$kt" = working ] && kt=running
    tmux set-option -w -t "$TMUX_PANE" @claude_state "$1" \; set-option -w -t "$TMUX_PANE" @keeptabs_state "$kt" \; \
         set-option -w -t "$TMUX_PANE" @claude_since "$(date +%s)" 2>/dev/null
  fi
  [ -x "$HOME/bin/claude-waiting" ] && "$HOME/bin/claude-waiting" _count 2>/dev/null
}

case "$state" in
  resume)
    [ "$cur" = waiting ] && st working ;;
  clear) st ;;
  done)
    if [ "$(tmux display-message -p -t "$TMUX_PANE" '#{window_active}#{session_attached}')" = "11" ]; then
      st
    else
      st done
    fi ;;
  waiting)
    st waiting
    if [ "$(tmux display-message -p -t "$TMUX_PANE" '#{window_active}')" != "1" ]; then
      tmux display-message -d 4000 \
        "Gemini needs input in #{session_name}:#{window_index} (#{window_name}) — Alt+w jumps there" 2>/dev/null
    fi ;;
  *) [ "$cur" = "$state" ] || st "$state" ;;
esac
exit 0
