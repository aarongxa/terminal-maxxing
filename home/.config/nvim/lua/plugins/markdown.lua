-- markdownlint: use ~/.config/markdownlint/.markdownlint-cli2.yaml everywhere
-- (it turns off the blanks-around-fences/headings/lists/tables rules).
local cfg = vim.fn.expand("~/.config/markdownlint/.markdownlint-cli2.yaml")
return {
  {
    "mfussenegger/nvim-lint",
    optional = true,
    opts = {
      linters = {
        ["markdownlint-cli2"] = { args = { "--config", cfg, "-" } },
      },
    },
  },
  {
    "stevearc/conform.nvim",
    optional = true,
    opts = {
      formatters = {
        ["markdownlint-cli2"] = { prepend_args = { "--config", cfg } },
      },
    },
  },
}
