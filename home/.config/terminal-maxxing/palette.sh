# palette.sh — the current theme's colours for scripts and shells.
#   . ~/.config/terminal-maxxing/palette.sh
# Theme name: ~/.config/terminal-maxxing/theme (one word, set by tm-theme); palettes in themes/.
# Exports (so jq can read them as $ENV.TM_RED_RGB, awk/tmux as hex):
#   TM_THEME TM_NAME TM_NVIM TM_BAT TM_DELTA TM_MODE (dark|light)
#   TM_BG TM_MANTLE TM_CRUST TM_CORE TM_SURFACE TM_COMMENT TM_FG
#   TM_RED TM_ORANGE TM_YELLOW TM_GREEN TM_CYAN TM_BLUE TM_PURPLE TM_PINK
#   TM_ACCENT TM_ACCENT_LIGHT TM_ACCENT_STRONG TM_ACCENT_ALT        (hex "#rrggbb")
#   TM_<colour>_RGB                                                  ("r;g;b" for \e[38;2;…m)
#   TM_FZF_COLORS                                                    (for fzf --color)
# Sets (not exported): C_RED C_GRN C_YEL C_ORG C_PUR C_PNK C_CYN C_BLU C_DIM C_FG C_BOLD C_OFF
#   and the aliases older scripts use (C_GREEN C_ORA C_PINK C_CYAN C_RST C_B).
# No subprocesses: cheap enough for tmux status scripts.

__tm_palette() {
  local dir=${TM_DIR:-$HOME/.config/terminal-maxxing} theme=dracula c v h
  local NAME NVIM BAT DELTA BG MANTLE CRUST CORE SURFACE COMMENT FG RED ORANGE YELLOW GREEN CYAN BLUE PURPLE PINK
  local ACCENT ACCENT_LIGHT ACCENT_STRONG ACCENT_ALT MODE=dark BLACK paint=on
  [[ -r $dir/theme ]] && read -r theme < "$dir/theme"
  [[ $theme =~ ^[a-z0-9_-]+$ && -r $dir/themes/$theme.sh ]] || theme=dracula
  # Dracula defaults, so a missing theme directory still gives working colours
  NAME="Dracula" NVIM="dracula" BAT="Dracula" DELTA="Dracula"
  BG="#282a36" MANTLE="#21222c" CRUST="#1e1f29" CORE="#191a21" SURFACE="#44475a" COMMENT="#6272a4" FG="#f8f8f2"
  RED="#ff5555" ORANGE="#ffb86c" YELLOW="#f1fa8c" GREEN="#50fa7b" CYAN="#8be9fd" BLUE="#a4ffff" PURPLE="#bd93f9" PINK="#ff79c6"
  ACCENT="#ff79c6" ACCENT_LIGHT="#ffb3df" ACCENT_STRONG="#bd93f9" ACCENT_ALT="#50fa7b"
  [[ -r $dir/themes/$theme.sh ]] && . "$dir/themes/$theme.sh"
  [[ -r $dir/paint ]] && read -r paint < "$dir/paint"

  export TM_THEME=$theme TM_NAME=$NAME TM_NVIM=$NVIM TM_BAT=$BAT TM_DELTA=$DELTA TM_MODE=$MODE
  for c in BG MANTLE CRUST CORE SURFACE COMMENT FG RED ORANGE YELLOW GREEN CYAN BLUE PURPLE PINK \
           ACCENT ACCENT_LIGHT ACCENT_STRONG ACCENT_ALT; do
    if [ -n "${ZSH_VERSION:-}" ]; then
      eval "v=\${$c}"
    else
      v=${!c}
    fi
    h=${v#\#}
    export "TM_$c=$v"
    printf -v "TM_${c}_RGB" '%d;%d;%d' "0x${h:0:2}" "0x${h:2:2}" "0x${h:4:2}"
    export "TM_${c}_RGB"
  done
  # light themes always paint fzf: their dark text would vanish on a dark terminal
  local fbg=-1 base=dark; [[ $MODE == light ]] && base=light
  [[ $paint != off || $MODE == light ]] && fbg=$BG
  export TM_FZF_COLORS="$base,fg:$FG,bg:$fbg,hl:$ACCENT_STRONG,fg+:$FG,bg+:$SURFACE,hl+:$ACCENT,prompt:$GREEN,pointer:$ACCENT,marker:$ACCENT,header:$COMMENT,info:$ORANGE,spinner:$ORANGE,border:$ACCENT_STRONG,gutter:-1,preview-bg:$fbg"
}
__tm_palette
unset -f __tm_palette

C_RED=$'\e[38;2;'"$TM_RED_RGB"'m'     C_GRN=$'\e[38;2;'"$TM_GREEN_RGB"'m'  C_YEL=$'\e[38;2;'"$TM_YELLOW_RGB"'m'
C_ORG=$'\e[38;2;'"$TM_ORANGE_RGB"'m'  C_PUR=$'\e[38;2;'"$TM_PURPLE_RGB"'m' C_PNK=$'\e[38;2;'"$TM_PINK_RGB"'m'
C_CYN=$'\e[38;2;'"$TM_CYAN_RGB"'m'    C_BLU=$'\e[38;2;'"$TM_BLUE_RGB"'m'   C_DIM=$'\e[38;2;'"$TM_COMMENT_RGB"'m'
C_FG=$'\e[38;2;'"$TM_FG_RGB"'m'       C_BOLD=$'\e[1m'                      C_OFF=$'\e[0m'
C_GREEN=$C_GRN C_ORA=$C_ORG C_PINK=$C_PNK C_CYAN=$C_CYN C_RST=$C_OFF C_B=$C_BOLD
