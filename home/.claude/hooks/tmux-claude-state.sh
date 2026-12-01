#!/usr/bin/env bash
# Claude Code hook -> tmux window badge.
# Sets the window option @claude_state on the window that owns $TMUX_PANE:
#   working  (prompt submitted)      -> purple ✻ in the tab
#   waiting  (permission / question) -> orange ✻ + a tmux message
#   done     (turn finished)         -> green ✻, cleared when you visit the window
#   resume   (PostToolUse)           -> back to working, but only from waiting (you answered)
# Also mirrors it to @keeptabs_state (running/waiting/done), which the tmux-oasis
# theme draws as an agent icon on the window tab (@oasis_window_agents on), stamps
# @claude_since, and recounts the "✻ N waiting · N done" pill (~/bin/claude-waiting).
# No-op outside tmux. Always exits 0 so it can never block Claude.
state="$1"
[ -n "$TMUX" ] && [ -n "$TMUX_PANE" ] || { cat >/dev/null 2>&1; exit 0; }
input=$(cat 2>/dev/null)

cur=$(tmux display-message -p -t "$TMUX_PANE" '#{@claude_state}' 2>/dev/null)

# set/unset both options: st <state> | st (unset)
st() {
  if [ -z "$1" ]; then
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
  resume)   # fires after every tool call: cheap unless a permission prompt was just answered
    [ "$cur" = waiting ] && st working ;;
  clear) st ;;
  done)
    # Don't badge a window you're already looking at.
    if [ "$(tmux display-message -p -t "$TMUX_PANE" '#{window_active}#{session_attached}')" = "11" ]; then
      st
    else
      st done
    fi ;;
  waiting)
    # "idle_prompt" = Claude finished a while ago and is still sitting there: that is "done",
    # already shown (or already seen), not a question. auth_success is not a question either.
    ntype=$(printf '%s' "$input" | jq -r '.notification_type // empty' 2>/dev/null)
    case "$ntype" in idle_prompt|auth_success) exit 0 ;; esac
    st waiting
    if [ "$(tmux display-message -p -t "$TMUX_PANE" '#{window_active}')" != "1" ]; then
      tmux display-message -d 4000 \
        "Claude needs input in #{session_name}:#{window_index} (#{window_name}) — Alt+w jumps there" 2>/dev/null
    fi ;;
  *) [ "$cur" = "$state" ] || st "$state" ;;
esac
exit 0
