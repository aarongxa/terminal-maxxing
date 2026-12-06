-- markdownlint: use ~/.config/markdownlint/.markdownlint-cli2.yaml everywhere
-- (it turns off the blanks-around-fences/headings/lists/tables rules), and skip
-- cleanly if markdownlint-cli2 is not installed yet so nvim never errors with ENOENT.
local cfg = vim.fn.expand("~/.config/markdownlint/.markdownlint-cli2.yaml")
local has_mdlint = function()
  return vim.fn.executable("markdownlint-cli2") == 1
end
return {
  {
    "mfussenegger/nvim-lint",
    optional = true,
    opts = {
      linters = {
        ["markdownlint-cli2"] = {
          condition = has_mdlint,
          args = { "--config", cfg, "-" },
        },
      },
    },
  },
  {
    "stevearc/conform.nvim",
    optional = true,
    opts = {
      formatters = {
        ["markdownlint-cli2"] = {
          condition = has_mdlint,
          prepend_args = { "--config", cfg },
        },
      },
    },
  },
}
