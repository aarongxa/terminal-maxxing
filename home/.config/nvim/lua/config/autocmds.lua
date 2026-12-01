-- Autocmds are automatically loaded on the VeryLazy event
-- Default autocmds that are always set: https://github.com/LazyVim/LazyVim/blob/main/lua/lazyvim/config/autocmds.lua
--
-- Add any additional autocmds here
-- with `vim.api.nvim_create_autocmd`
--
-- Or remove existing autocmds by their group name (which is prefixed with `lazyvim_` for the defaults)
-- e.g. vim.api.nvim_del_augroup_by_name("lazyvim_wrap_spell")

-- tmux-dev windows (Alt+o / PREFIX+V): restore session or open git working
-- files, plus the explorer sidebar. See lua/config/dev_layout.lua.
if vim.env.TMUX_DEV then
  vim.schedule(function() require("config.dev_layout").setup() end)
end
