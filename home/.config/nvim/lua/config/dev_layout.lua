-- VS Code-style startup for tmux-dev windows (Alt+o / PREFIX+V set TMUX_DEV=1).
--   1. Saved session for this dir (persistence.nvim)? Restore it: the files,
--      splits and cursor positions you had when you last quit.
--   2. Otherwise open the git working files: modified, staged and untracked
--      (text files only, <= 1 MB, at most MAX_FILES), as bufferline tabs.
--   3. Open the Snacks explorer on the left, keep focus in the editor.
-- Plain `nvim` outside tmux-dev is unaffected.
local M = {}

local MAX_FILES = 20
local MAX_BYTES = 1024 * 1024

local function is_text(path)
  local st = vim.uv.fs_stat(path)
  if not st or st.type ~= "file" or st.size > MAX_BYTES then return false end
  local f = io.open(path, "rb")
  if not f then return false end
  local head = f:read(8000) or ""
  f:close()
  if head:find("\0", 1, true) then return false end -- NUL byte = binary
  if vim.fn.executable("file") == 1 then             -- catches non-NUL binaries
    local res = vim.system({ "file", "-b", "--mime-encoding", path }, { text = true }):wait()
    if res.code == 0 and res.stdout:match("binary") then return false end
  end
  return true
end

local function git_working_files(root)
  local cmds = {
    { "git", "-C", root, "diff", "--name-only", "--diff-filter=d" },            -- modified
    { "git", "-C", root, "diff", "--name-only", "--cached", "--diff-filter=d" }, -- staged
    { "git", "-C", root, "ls-files", "--others", "--exclude-standard" },        -- untracked
  }
  local files, seen = {}, {}
  for _, cmd in ipairs(cmds) do
    local res = vim.system(cmd, { text = true }):wait()
    if res.code == 0 then
      for rel in res.stdout:gmatch("[^\n]+") do
        local abs = root .. "/" .. rel
        if not seen[abs] and is_text(abs) then
          seen[abs] = true
          files[#files + 1] = abs
          if #files >= MAX_FILES then return files end
        end
      end
    end
  end
  return files
end

local function has_session()
  local ok, p = pcall(require, "persistence")
  if not ok then return false end
  for _, opts in ipairs({ {}, { branch = false } }) do
    local okc, file = pcall(p.current, opts)
    if okc and file and vim.fn.filereadable(file) == 1 then return true end
  end
  return false
end

local function close_explorer()
  local ok, pickers = pcall(function() return Snacks.picker.get({ source = "explorer" }) end)
  if ok then
    for _, p in ipairs(pickers or {}) do p:close() end
  end
end

function M.setup()
  local cwd = vim.uv.cwd()

  if vim.fn.argc() > 0 then
    -- files given on the command line win: no session / git files
  elseif has_session() then
    require("persistence").load()
  else
    local root = vim.fs.root(cwd, ".git")
    local files = root and git_working_files(root) or {}
    for i, f in ipairs(files) do
      vim.cmd((i == 1 and "edit " or "badd ") .. vim.fn.fnameescape(f))
    end
    if #files > 0 then
      vim.notify(("Opened %d git working file(s)"):format(#files), vim.log.levels.INFO, { title = "dev" })
    end
  end

  -- Keep the explorer sidebar out of saved sessions (it restores as a blank split).
  vim.api.nvim_create_autocmd("User", {
    pattern = "PersistenceSavePre",
    callback = close_explorer,
  })

  vim.schedule(function()
    local win = vim.api.nvim_get_current_win()
    pcall(Snacks.explorer, { cwd = cwd })
    vim.defer_fn(function()
      if vim.api.nvim_win_is_valid(win) then vim.api.nvim_set_current_win(win) end
    end, 50)
  end)
end

return M
