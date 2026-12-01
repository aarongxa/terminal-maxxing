-- Options are automatically loaded before lazy.nvim startup
-- Default options: https://github.com/LazyVim/LazyVim/blob/main/lua/lazyvim/config/options.lua

-- fzf-lua as the picker (uses your installed fzf binary)
vim.g.lazyvim_picker = "fzf"

vim.opt.termguicolors = true
vim.opt.relativenumber = true
vim.opt.scrolloff = 8

-- Over SSH there is no X clipboard: yank to your local machine with OSC 52
-- (Ghostty -> tmux "set-clipboard on" -> here). Paste stays local to Neovim's
-- registers because most terminals refuse OSC 52 reads.
if vim.env.SSH_TTY then
  local osc52 = require("vim.ui.clipboard.osc52")
  local function paste()
    return { vim.fn.split(vim.fn.getreg(""), "\n"), vim.fn.getregtype("") }
  end
  vim.g.clipboard = {
    name = "OSC 52",
    copy = { ["+"] = osc52.copy("+"), ["*"] = osc52.copy("*") },
    paste = { ["+"] = paste, ["*"] = paste },
  }
end
