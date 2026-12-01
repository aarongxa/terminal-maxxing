-- Colour scheme follows the terminal-maxxing theme (tm-theme / Alt+m → Options → Theme):
-- ~/.config/terminal-maxxing/theme holds the name; themes/<name>.sh gives the Neovim
-- colorscheme (NVIM=), dark or light (MODE=) and the background (BG=), which Neovim uses
-- exactly so it matches the tmux pane around it. Running Neovims switch when the theme changes.
local tm_dir = vim.fn.expand("~/.config/terminal-maxxing")
local theme_file = tm_dir .. "/theme"

local function read_theme()
  local f = io.open(theme_file, "r")
  local name = f and f:read("*l") or "dracula"
  if f then
    f:close()
  end
  local t = { name = name, scheme = "dracula", mode = "dark" }
  local p = io.open(tm_dir .. "/themes/" .. name .. ".sh", "r")
  if p then
    local src = p:read("*a")
    p:close()
    t.scheme = src:match('NVIM="([^"]+)"') or t.scheme
    t.mode = src:match('MODE="?(%a+)') or t.mode
    t.bg = src:match('BG="(#%x+)"')
    t.fg = src:match('FG="(#%x+)"')
  end
  return t
end

-- the theme's background behind text, so Neovim and the tmux pane are one colour
local function match_bg(bg)
  for _, g in ipairs({ "Normal", "NormalNC", "SignColumn", "EndOfBuffer", "FoldColumn", "LineNr" }) do
    local hl = vim.api.nvim_get_hl(0, { name = g, link = false })
    if hl.bg then
      hl.bg = bg
      vim.api.nvim_set_hl(0, g, hl)
    end
  end
end

local function apply()
  local t = read_theme()
  vim.o.background = t.mode == "light" and "light" or "dark"
  if not pcall(vim.cmd.colorscheme, t.scheme) then
    -- plugin not installed yet (:Lazy install): the built-in scheme on the theme's colours
    vim.cmd.colorscheme("default")
    if t.fg then
      vim.api.nvim_set_hl(0, "Normal", { fg = t.fg, bg = t.bg })
    end
    vim.notify("colour scheme " .. t.scheme .. " not installed yet: run :Lazy install", vim.log.levels.WARN)
  end
  if t.bg then
    match_bg(t.bg)
  end
  return t
end

-- Watch the directory (tm-theme replaces the file with mv, which a file watch would miss)
local function watch()
  local uv = vim.uv or vim.loop
  local handle = uv.new_fs_event()
  if not handle then
    return
  end
  local last = read_theme().name
  handle:start(tm_dir, {}, function(err, fname)
    if err or (fname and fname ~= "theme") then
      return
    end
    vim.schedule(function()
      local name = read_theme().name
      if name ~= last then
        last = name
        apply()
      end
    end)
  end)
  -- plugins installed by :Lazy while this Neovim runs: apply the real scheme now
  vim.api.nvim_create_autocmd("User", { pattern = { "LazyInstall", "LazyUpdate" }, callback = function() apply() end })
end

local function cs(repo, extra)
  return vim.tbl_extend("force", { repo, lazy = true, priority = 1000 }, extra or {})
end

return {
  cs("Mofiqul/dracula.nvim", { opts = { italic_comment = true, transparent_bg = false } }),
  cs("catppuccin/nvim", { name = "catppuccin" }),
  cs("folke/tokyonight.nvim"),
  cs("ellisonleao/gruvbox.nvim"),
  cs("gbprod/nord.nvim"),
  cs("rose-pine/neovim", { name = "rose-pine" }),
  cs("rebelot/kanagawa.nvim"),
  cs("neanias/everforest-nvim", { main = "everforest" }),
  cs("projekt0n/github-nvim-theme", { name = "github-theme" }),
  cs("maxmx03/solarized.nvim"),
  cs("nyoom-engineering/oxocarbon.nvim", { build = false }), -- Lua is prebuilt; skip its luarocks rockspec
  cs("datsfilipe/vesper.nvim"),
  cs("bluz71/vim-moonfly-colors", { name = "moonfly" }),
  {
    "LazyVim/LazyVim",
    opts = {
      colorscheme = function()
        apply()
        watch()
      end,
    },
  },
  { "nvim-lualine/lualine.nvim", opts = { options = { theme = "auto" } } },
}
