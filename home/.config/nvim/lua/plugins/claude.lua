-- Claude Code inside Neovim (coder/claudecode.nvim, enabled via the
-- ai.claudecode extra in lazyvim.json). Claude sees your open buffer and
-- selection, and proposes edits as native Neovim diffs.
--   <leader>ac toggle   <leader>af focus     <leader>as send selection
--   <leader>ab add buf  <leader>aa accept    <leader>ad deny diff
return {
  {
    "coder/claudecode.nvim",
    -- In a tmux-dev window (TMUX_DEV=1) load at startup so the IDE server is
    -- up for the `claude --ide` pane on the right; otherwise lazy on keys.
    event = vim.env.TMUX_DEV and "VeryLazy" or nil,
    opts = {
      terminal = {
        split_side = "right",
        split_width_percentage = 0.40,
      },
    },
  },
}
