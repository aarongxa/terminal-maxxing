# terminal-maxxing

Terminal setup: **tmux + Neovim (LazyVim) + fzf + lazygit + Claude Code + Antigravity CLI (`agy`, Gemini 4 Neon High default) + Gemini CLI + Codex**,
in one of 18 colour themes (Dracula by default; dark, black and light), plus fzf pickers for **networking & local hardware troubleshooting (`net-fzf`, `sys-fzf`, `ts-fzf`)**, Cloudflare, GitHub, Docker, Homebrew, AWS, EC2, SSM, bastions, Jenkins, Zabbix, incident.io, Jira and Confluence
(read and edit pages as Markdown), Loki logs and production Kubernetes pods, Zabbix / incident.io alert
counts, failing pods and ✻/✦ AI waiting / done counts in the tmux status bar, a "what changed"
timeline, a morning brief and an end-of-shift handoff note (`shift-summary`).
Works on **macOS (Apple Silicon / Intel, Zsh & Bash)** and **Linux x86_64 / arm64** without sudo.

## Showcase

### Searchable `Alt+m` Command-Palette Launcher
On roomy terminals (`>= 72×22`), `Alt+m` opens a **searchable, menu-styled `fzf` launcher** with **★ Pinned** favorites (`Ctrl-p`), **↺ Recent** (top 5 MRU), **`Alt+0..9`** instant section filters, and `Tab` command details — automatically falling back to tmux's compact native `display-menu` on small windows (or via `Ctrl-k`).

<p align="center">
  <img src="assets/alt-m-launcher.gif" alt="Alt+m searchable launcher demo showing Pinned, Recent, Alt+7 section filter, typing filter, and Tab details" width="760">
</p>

### Feature Highlights & Screenshots

| Searchable Launcher (`Alt+m`) | Networking & Kernel Tuning (`net-fzf` · `prefix N`) |
| :---: | :---: |
| ![Alt+m Searchable Launcher](assets/alt-m-launcher.png) | ![net-fzf Networking Diagnostics](assets/net-fzf.png) |
| **★ Pinned**, **↺ Recent**, `Alt+0..9` section tabs, fuzzy search across all 76 actions, and theme-synced rounded popups. | Active NIC & USB/DisplayLink CDC-NCM detection, `networkQuality` / speedtest bufferbloat, live DNS + CDN GeoDNS benchmark, sockets & reversible TCP/UDP/pacing/L4S/BBR tuning. |

| Local Machine & Hardware (`sys-fzf` · `prefix T`) | Tailscale Picker (`ts-fzf` · `prefix S`) |
| :---: | :---: |
| ![sys-fzf Local Troubleshooting](assets/sys-fzf.png) | ![ts-fzf Tailscale Picker](assets/ts-fzf.png) |
| macOS-first + Linux health summary, USB/Thunderbolt/dock topology inspector, CPU/RAM process killer, System Extensions / `systemd` auditor, HiDPI displays, power & crash logs. | Live Tailscale peer table (direct vs. DERP relay), `Enter` SSH / `A-s` `tailscale ssh`, `C-p` ping, `C-e` exit-node toggle (LAN safe), `C-f` Taildrop send/receive & MagicDNS toggle. |

### What's Inside
* **One-Key Command Palette (`Alt+m`) & Sessionizer (`Alt+p`):** Searchable `fzf` launcher (`★ PINNED`, `↺ RECENT`, `Alt+0..9` section filters), Zoxide + frecency project sessionizer (`tm-sesh`), context-aware SQLite history (`atuin`), and reboot-proof tmux workspace snapshots (`tm-snapshot`, auto-saved every 10m by `tm-core daemon`).
* **macOS + Linux Networking & Local Diagnostics:** `net-fzf` (`netf`), `sys-fzf` (`sysf`), `ts-fzf` (`tsf`), `ports-fzf` (`pf`), `brew-fzf` (`brf`), and unified `tm-update` (`up`).
* **AI-Native Dev Workflow:** Persistent per-project popups & `nvim │ AI` dev windows for **Claude Code**, **Antigravity (`agy`)**, **Gemini CLI**, **Codex**, and local **Ollama**, plus live Claude sub-agent sidebar and status-bar waiting/done pills.
* **Cloud, Ops & Incident Tooling:** `cloudflare-fzf`, `gh-fzf`, `docker-fzf`, `wt-fzf`, `ec2-fzf`, `k8s-fzf`, `loki-fzf`, `jira-fzf`, `confluence-fzf`, `zabbix-fzf`, `incident-fzf`, `jenkins-fzf`, `what-changed`, `morning-brief`, `shift-summary`, and encrypted `clip-history`.
* **Fast Go Companion Engine (`tm-core`) & 18 Themes:** Zero-fork status-bar daemon, parallel `tm-doctor`, 18 synchronized themes (dark, pure-black `Void`, and light), plus 3 bundled coding fonts (`Kestrel Mono`, `Carbon Mono`, `Jetstream Mono`).

## Install

```bash
git clone <your-git-remote>/terminal-maxxing.git
cd terminal-maxxing
./install.sh --dry-run      # preview: lists every file it would add or replace
./install.sh                # configs + tools
./install.sh --no-tools     # configs only
```

> **It updates your dotfiles** (`~/.bashrc`, `~/.tmux.conf`, `~/.config/nvim`, ...).
> Every replaced file is backed up first to `~/.dotfile-backups/install-<timestamp>/`.
> An existing `~/.zshrc` is preserved — `install.sh` appends a single `source ~/.config/terminal-maxxing/shell.zsh` block (or installs `~/.zshrc` if you don't have one).
> Run `--dry-run` and move anything you want to keep into the new files afterwards.

* On Linux, tools go into `~/.local/bin`: Neovim, lazygit, fd, delta, and fzf if older than 0.48. On macOS, missing CLI and GNU tools (`bash`, `coreutils`, `gnu-sed`, `grep`, `findutils`, `util-linux`, `neovim`, `fzf`, `lazygit`, `fd`, `git-delta`, `tmux`, `jq`, etc.) are installed via Homebrew.
* When Go is installed, `install.sh` builds `go/cmd/tm-core` → `~/.local/bin/tm-core` (stdlib-only companion binary: `tm-core daemon` pushes Claude/alerts/K8s/watch/Cloudflare pills directly into tmux options for 0 forks per tick, `tm-core clip daemon` runs a native Go encrypted clipboard collector, `tm-core doctor` runs parallel health checks, and `tm-core what-changed` / `tm-core brief` provide fast parallel timelines/briefs; scripts fall back cleanly to Bash if `tm-core` is absent).
* Claude Code tmux hooks are **merged** into `~/.claude/settings.json` (nothing else is changed). Safe to re-run.
* Gemini CLI tmux hooks and default model (`gemini-4-neon`) are **merged** into `~/.gemini/settings.json`. Override the model anytime via `GEMINI_MODEL=...` or `-m`.
* Claude Code mods are installed for your user (skip with `--no-mods`); see [Claude Code mods](#claude-code-mods).
* Bundled coding/terminal fonts in `fonts/` are installed into `~/Library/Fonts` (macOS) or `~/.local/share/fonts/terminal-maxxing` (Linux) (skip with `--no-fonts`); see [Custom fonts (`fonts/`)](#custom-fonts-fonts).
* Your `~/.config/ec2-fzf/keymap` and `ssm-profiles` are never overwritten.

Then:

1. Open a new shell, start tmux, press `prefix + r` (prefix is `Ctrl+b`)
2. Run **`tm-setup`** (or Alt+m → F): it asks for the Jira / Confluence, Jenkins, Zabbix and
   incident.io logins and tests each one, writes them to `~/.config/<tool>/credentials` (mode 600;
   tokens typed hidden, never on a command line), turns on the encrypted clipboard history,
   asks about the launcher size and status bar pills, offers `ssh-config-gen`, then runs
   `tm-doctor`. Anything already working is shown and kept. Run it again any time, or one
   step: `tm-setup logins | clipboard | prefs | ssh | check`
3. Run `nvim` once; it installs its plugins and language servers
4. Run `myhelp` for the cheat sheet (`myhelp -l` lists topics)

Also needed from the OS if missing (`install.sh` lists what it can't find):
`tmux git jq gnupg pinentry-curses bat ripgrep lsd`, `starship`, AWS CLI v2, `python3-boto3`,
`session-manager-plugin` + `gotoaws` (SSM-only profiles), and Claude Code.
The status bar icons need a **Nerd Font** in your local terminal.

**jq 1.7 or newer** is strongly recommended: the pickers run jq many times per preview, and
Debian 12's jq 1.6 takes ~23 ms to start against ~2 ms for 1.8 (Zabbix preview ~3× faster,
`what-changed` 2.7 s → 0.9 s). Debian 12 has no newer package, so put the official static build
first on your PATH (no sudo; `/usr/bin/jq` stays):

```bash
v=1.8.2; d=$(mktemp -d) && cd "$d" &&
curl -sSfLO https://github.com/jqlang/jq/releases/download/jq-$v/jq-linux-amd64 &&
curl -sSfLO https://github.com/jqlang/jq/releases/download/jq-$v/sha256sum.txt &&
grep ' jq-linux-amd64$' sha256sum.txt | sha256sum -c - &&
install -m 755 jq-linux-amd64 ~/.local/bin/jq && hash -r && jq --version
```

`tm-doctor` warns when jq is older than 1.7.

## Keys (no prefix unless noted)

| Key | What |
|---|---|
| **Alt+m** · **prefix m** | Launcher menu: on roomy windows (`>= 72×22`) opens as a **searchable, menu-styled `fzf` command palette** with **★ Pinned** (`Ctrl-p`) and **↺ Recent** (top 5 MRU) at top, plus **`Alt+0..9`** instant section quick-filters (`Type` filter · `↑↓` move · `Enter` run · `Tab` details · `Ctrl-k` native single-key menu; toggle via Options → `Launcher menu style`: `auto` / `fzf` / `native`). On compact windows it falls back cleanly to tmux's native `display-menu` in three sizes (`large` / `medium` / `small`, `Alt+m → Z`). On macOS, run `tm-macos-term` to enable Option-as-Alt in Rex, Ghostty, Kitty, and iTerm2 |
| **Alt+p** · Alt+m → `,` · `tms` · `tm-sesh` | Zoxide + frecency project sessionizer (`tm-sesh`): combines live tmux sessions (MRU), git worktrees, `zoxide` frecency directories, and local git repos in one `fzf` popup with live pane/git previews (`Enter` switch/create session · `A-d` `nvim │ AI` dev layout · `C-x` kill · `C-r` rename · `A-0..3` source filters) |
| **prefix C-s** / **C-r** · Alt+m → `_` · `tmsnap` | Reboot-proof tmux workspace persistence (`tm-snapshot`): saves & restores all sessions, windows, exact split layouts, working directories, and `nvim` panes with interactive `fzf` snapshot browser + safe 10-minute autosave via `tm-core daemon` (toggle via `Alt+m → O → R`) |
| **Ctrl+R** · **↑** (`atuin`) | Context-aware SQLite shell history (`~/.config/atuin/config.toml`): `Ctrl+R` fuzzy-searches history (cycles global / host / session / directory), `↑` scopes to the current directory/repo, redacts secrets automatically, and falls back cleanly to `fzf` `Ctrl+R` if `atuin` is not installed |
| Alt+m → T · Alt+m → O | Theme picker · Options menu (bar, separators, mouse, alerts…); see [Themes and options](#themes-and-options) |
| Alt+a | AWS tools menu (`aws-*`: cost, IAM, CloudTrail, GuardDuty, ECS, RDS, S3, ...) |
| prefix F · Alt+m → D · `cff` | Cloudflare (`cloudflare-fzf`): zones & DNS (live `dig`, purge cache), Workers (`C-t` `wrangler tail`), Pages, R2 buckets & object browser (`C-d` download), KV, D1 interactive SQL runner, Zero Trust Tunnels, and one-key `cf dev`/`cf deploy` (leaves `cf` free for Cloudflare's official `cf` CLI). Live status pill (`☁`) pushed by `tm-core daemon` (toggle via `Alt+m → O → F`) |
| prefix H · `ghf` · `gh-fzf` | GitHub (`gh-fzf`): PRs (diff/checkout/checks/merge/AI review), Actions runs (watch/logs/rerun/AI triage), Issues, and Repos (clone / `tmux-dev`) |
| prefix D · `dkf` · `docker-fzf` | Docker (`docker-fzf`): containers (logs/shell/restart/stop/rm/AI triage), Compose stacks, Images + prune, and Volumes |
| prefix W · `gwf` · `wt-fzf` | Git worktrees (`wt-fzf`): switch/create/remove worktrees and spin up parallel AI `tmux-dev` windows per worktree |
| prefix O · `pf` · `ports-fzf` | Listening TCP ports (`ports-fzf`): inspect process/command, open `http://localhost:<port>`, `SIGTERM`/`SIGKILL` with confirmation, copy URL |
| prefix N · Alt+m → `&` · `netf` · `net-fzf` | Networking diagnostics (`net-fzf`, macOS-first + Linux): health summary (active NIC, link rate, USB/DisplayLink CDC-NCM detection, VPNs, drops), speed & bufferbloat (`networkQuality -s` / `speedtest` / `curl`), interface picker (DNS/IPv6/Wi-Fi toggle), live DNS + CDN GeoDNS latency benchmark & switcher, active sockets (`nettop`/`ss`), and reversible kernel TCP/UDP/pacing/L4S/BBR tuning |
| prefix T · Alt+m → `?` · `sysf` · `sys-fzf` | Local machine troubleshooting (`sys-fzf`, macOS-first + Linux): system health snapshot, USB/Thunderbolt/dock topology inspector (catches USB 2.0 hubs & DisplayLink bottlenecks), top CPU/RAM process killer, macOS System Extensions + LaunchAgents/Daemons & Linux `systemd` auditor, displays/HiDPI/power/audio diagnostics, and crash/error logs |
| prefix S · Alt+m → `>` · `tsf` · `ts-fzf` | Tailscale picker (`ts-fzf`, macOS + Linux): live peer status (direct vs DERP relay), `Enter` SSH / `A-s` `tailscale ssh`, `C-p` `tailscale ping`, `C-e` exit-node toggle (with LAN access), `C-f` Taildrop file send/receive, `C-d` MagicDNS toggle, and `netcheck` |
| prefix B · `brf` · `brew-fzf` | macOS Homebrew manager (`brew-fzf`): outdated formulae/casks upgrade, `brew services` start/stop/restart, installed search & uninstall. Live outdated monitor (`🍺 N` pill + tmux alert when new updates appear) pushed by `tm-core daemon` (toggle via `Alt+m → O → B`) |
| prefix u · `up` / `upc` · `tm-update` | Unified updater (`tm-update`): interactive fzf picker + CLI (`tm-update check`, `tm-update all`, `tm-update brew pip uv npm ai`) covering Homebrew (`--greedy`), `pip3` (PEP 668 safe), `uv`, `pipx`, `npm` (+ NVM), `yarn`, `pnpm`, `bun`, `gh` extensions, AI CLIs (`claude`, `agy`, `codex`), LazyVim, TPM, `rust`, `mas`, `apt`, `macos`, and `terminal-maxxing` |
| prefix M · Alt+m → `%` / `^` | System monitors in tmux popups: `btop` and Apple Silicon `macmon` |
| Alt+i · prefix I | EC2 picker (running · all states); Ctrl-s in the picker = synced panes |
| Ctrl+e · Ctrl+t | Cluster SSH/SSM · SSH to a host |
| Alt+s · Alt+m → R · `scp-fzf` | SCP to or from any server. Pick the server (every host in your ssh config, or type any name, `user@host` or IP; Tab marks several), then upload or download, then the files in a folder browser (Enter opens a folder or takes the file, Tab marks, Alt+Enter takes whole folders or says "put them here", Left goes up, a typed path jumps there). It shows a summary and copies only after Enter. Opened from a pane that is logged in over ssh, that server is listed first. Ctrl-t in the EC2 and Zabbix pickers does the same for the selected hosts. SSM-only servers have no ssh, so no scp |
| Alt+m → b | Bastion picker (`bconn-fzf`) |
| prefix J · Alt+m → j/J/d | Jenkins jobs (`jenkins-fzf`) · running builds and queue · both in one list (`-c`) |
| prefix Z · Alt+m → z/k/x | Zabbix problems (`zabbix-fzf`) · Zabbix hosts · incident.io incidents (`incident-fzf`) |
| click right of status bar | Alerts menu: Zabbix problems / hosts / maintenance, incident.io |
| Alt+o · prefix V | Dev window: nvim on the left, AI CLI (Claude or Gemini via `-g` / `@tm_ai`) on the right (picker · current dir) |
| Alt+c · prefix C | Claude popup per project (toggle) · Claude in a right split |
| Alt+g · prefix E · Alt+G | Antigravity CLI (`agy`, `gemini-4-neon-high` default) / Gemini CLI: persistent project popup (toggle) · right split · sessions picker (`gemini-fzf`) |
| Alt+x · `tmux-dev --codex` | OpenAI Codex CLI: persistent project popup (toggle) · Neovim │ Codex dev window · `@tm_ai=codex` support in `claude-ask` and `git-fzf` (`o`) |
| `ollama-fzf` · `olf` · `gf → O` | Local Ollama models: chat in a new tmux window, stop/pull/remove models, and draft git commit messages offline |
| prefix U · `aia` · `ai-agents` | Unified AI agents overview across all active `agy`, `claude`, `codex`, `gemini` panes + Claude subagents (jump, spawn, kill) |
| prefix A · Alt+m → N / Q · `claude-agents` | Claude's sub-agents, in tmux. A sidebar opens next to the Claude pane **by itself when Claude launches agents** (Claude Code hook): each agent with ● working / ✔ finished, its type, running time, tool calls and what it is doing now, and below that the live activity of the selected one. j/k select · Enter = its full stream in a popup · g = a new window with one tiled live pane per agent · f = only working · K = keep open · q = close. It closes 20 s after the last agent finishes. Options → "Claude agents sidebar": auto / keep / off. Read-only views of the transcripts Claude writes; typing in them does not reach an agent |
| prefix P · Alt+m → P / L | Record this pane (`tmux-record`, toggle) to `~/incident-logs/DATE/…log`, timestamped and cleaned, with the prior 500 lines of scrollback; bar shows ⏺ REC N. Recordings list: view, nvim, A-s → Claude writes a 3–5 sentence summary of the work to a separate `….summary.md` next to the log and shows it (≡ in the list, A-S redoes it; also `tmux-record summary FILE`); A-c → Claude (docs-scribe) drafts the postmortem timeline |
| A-c in jira / zabbix / incident / jenkins pickers | Hand the item to Claude (`claude-ask`) in a new window, already briefed: Jira → `/jira-ticket-run KEY` (orchestrator), Zabbix problem → observability, incident → incident-commander, build → orchestrator with console tail. Agents per kind: `~/.config/claude-ask/agents` |
| Alt+j · Alt+m → m/p | Jira (`jira-fzf`): your open issues, preview with description + comments; C-o comment ($EDITOR), C-t transition (+ comment; resolutions are the project's own — Duplicate, Won't Do, Cannot Reproduce…; Duplicate / Resolved By Other Ticket also link the other issue), C-a assign, C-w log work, C-n new issue (asks for its epic), C-y copy link; **epics**: ◆ marks them and ⤷ KEY shows an issue's epic, an epic's details list its issues with a done/total bar, A-e lists the epic's issues (Esc back), A-E open epics in the project, C-e puts the marked issues into an epic or takes them out; A-r reported / A-w watching / A-j any JQL / A-d + recently done |
| Alt+C (Alt+Shift+c) · Alt+m → l | Claude sessions (`claude-fzf`): running ones (Enter jumps to the pane) and past conversations (Enter resumes in a new window, C-v in a split, A-n new claude in that dir, C-y copy id) |
| Alt+m → u | Claude plan usage detail (`claude-usage show`): 5-hour and weekly %, reset times |
| Alt+Shift+j · Alt+m → / | Look up any Jira issue (`jira-fzf -s`, or A-s inside jira-fzf): type a key, paste a browse link, or search words (full text); empty shows the issues you viewed last. Same actions as the main list |
| Alt+k · Alt+m → K | Confluence (`confluence-fzf`, uses the Jira login): type words, a page link or id (empty = pages you edited; A-f starred, A-w watching, A-p one space). Enter reads the page as Markdown with comments; **C-e edits it in $EDITOR as Markdown** (first line `# Title` renames), shows a diff and saves a new version after y/N, refusing if someone saved meanwhile; C-o comment, C-n new page (child of the selected one, publish or draft), A-c hand to Claude. Only edited blocks are rebuilt, the rest is saved back byte for byte; macros show as tokens like `⟦3 status: HIGH⟧` (`confluence-md --help`) |
| Alt+w · Alt+m → W | Jump to the Claude window that has waited longest: questions / permission prompts first, then turns that finished while you were elsewhere. The bar shows ✻ N waiting (yellow) and ✻ N done (green); visiting a window clears its "done" |
| Alt+m → E · `shift-summary` | End-of-shift handoff: gathers Jira issues you changed (+ your comments), Confluence pages you edited, Zabbix problems and acks, incident.io incidents, recordings, your git commits and Claude conversations since the shift start (`-s 8h`, default 9h), then docs-scribe writes `~/shift-notes/DATE-HHMM.md`. `-p` only prints; nothing is posted anywhere |
| Alt+B · Alt+m → B · `morning-brief` | What happened while you were away (since your last shift note, else 18:00 yesterday; `-s 14h`): Zabbix open now and since, incident.io, failing prod pods, Jira issues others changed (assigned / reported / watching), Confluence pages you watch, failed Jenkins jobs, waiting Claude windows and the open items of your last shift note. No AI; Enter opens the item, **A-c** hands it to Claude to triage. `-p` prints |
| Alt+W · Alt+m → V · `tm-watch` | **Watches**: the 󰈈 pill on the right of the bar counts what you watch (◐ running · ✖ failing / open · ⚠ warning · ✔ fine · ⊘ gone) and a message pops when one changes. **A-v** adds the selected item in jenkins-fzf (builds, running, combined; a build you start with auto-watch off is added by itself), jira-fzf (status, assignee, new comments), zabbix-fzf (acked, resolved), incident-fzf (status, severity) and k8s-fzf (the pod's Deployment / StatefulSet: pods not running, restarts). In Alt+W: Enter opens it, C-x stops watching, A-x drops finished ones, **C-n watches any command** (✔ exit 0 / ✖ otherwise, a change of output notifies: `tm-watch add cmd 'curl -sf https://x/health' api`). Checked every 30 s; finished ones drop off an hour later |
| Alt+y · Alt+m → Y · `clip-history` | **Clipboard history**, encrypted: everything copied in tmux (copy mode, C-y in the pickers, OSC 52). Enter copies an entry again, **A-p pastes it into the pane**, **A-a into every pane of that window** (lists them and asks first), C-x deletes, A-x deletes all, A-s pauses, C-l locks. Stored in `~/.local/share/terminal-maxxing/clip/`, encrypted to a GPG key of its own (own keyring there, passphrase via pinentry, remembered 15 min); collecting needs no passphrase, plaintext is never written to disk (while the picker is open it is in `$XDG_RUNTIME_DIR`, i.e. RAM). Not kept: AWS sign-in links, private keys, AWS / GitHub / Slack / Atlassian tokens, JWTs. Turn on: `tm-setup clipboard`; settings in `~/.config/terminal-maxxing/clip.conf` (`clip-history -h`) |
| Alt+m → F · `tm-setup` | First-time setup (above); a hint shows when tmux starts until it has run |
| Alt+m → ! · `tm-doctor` | Health check of your setup in a few seconds: logins (Jira, Confluence, Jenkins, Zabbix, incident.io, Claude), the MCP services, AWS key age, credential and key files others can read, bastion keys, clickable links, status pills refreshing, repo vs installed copies. Prints the fix for each problem and changes nothing. `-q` problems only (morning-brief shows them under "Your setup"), `-n` no network |
| Alt+l · Alt+m → q · `loki-fzf` | Loki logs, US and EU: pick a cluster, type to search (words are case-insensitive regexes; `\| json \| …` pipeline or a whole `{LogQL}`). Enter = that pod ±2 min, A-e errors only, C-r range 15m→7d, A-p/A-n narrow to pod / namespace, A-c to Claude. `-p POD` finds the pod's cluster itself |
| Alt+K · Alt+m → 8 / 9 / 7 / X · `k8s-fzf` | Production pods from every cluster, failing first (✖ not running, ⟳ restarted in the last 15 min, ↻ restarted once). Preview: restarts, last exit, memory vs limit, last-hour sparklines, events. Enter = its Loki logs, A-h 6 h CPU/memory, A-c to Claude. `-k`: your kubectl contexts (logs, follow, shell, describe; delete only after typing the pod name, prod contexts marked). `-b`: the same, with kubectl run on a bconn bastion over one shared SSH connection, plus A-k k9s; A-b in the fleet opens that pod through its cluster's bastion. Bastion host keys aren't checked, since bastions are rebuilt often (`K8S_FZF_HOSTKEYS=strict` turns checking back on) |
| Alt+t · Alt+m → H · `what-changed` | One UTC timeline of the 2 h before a moment: CloudTrail writes by people (repeats folded ×N), k8s warnings and rollouts, Jenkins builds with their parameters, Jira created / status changes, Zabbix, incident.io. **A-t** in zabbix-fzf / incident-fzf opens it at that problem's start (★ marks rows about its host); A-c asks Claude which change caused it; **A-j** has Claude (jira-ops) draft a brief Jira ticket for the row or the Tab-marked rows (shows the draft, creates only after your OK); A-o opens the AWS console for a CloudTrail row |
| Alt+n · Alt+m → M | ✎ Note into the pane's recording (else the newest one, else `~/incident-logs/DATE/notes.log`). In the recordings list (Alt+m → L) **C-t** copies the notes as a UTC timeline for incident.io / Slack / Teams |
| `aws-console` · C-o in ec2-fzf · Alt+m → A | AWS console sign-in link in the right account, region and page (`i-…`, `arn:…`, `ec2`, `logs`, `eks`, `cloudtrail`…; `-A ACCOUNT` finds the profile). Uses the profile's role credentials at AWS's federation endpoint; the link is copied to your clipboard, works once within 15 min — don't share it **Read-only by default**: the link is a session of the profile's role cut down with AWS's `ReadOnlyAccess` (nothing is created in the account). `-w`, or a target ending in `!` (`ec2!`), gives full access; `AWS_CONSOLE_DEFAULT=full` makes that the default again. **Guest link** (`-g NAME`, Alt+m → U): read-only, 30 min, session named `guest-NAME` so CloudTrail shows who used it; copied for you to send, logged in `~/.local/state/aws-console/guest.log`. `-t MINUTES` sets how long it lasts (15 at least), `-s ec2,logs` denies every other service. A guest acts with your access: send the link privately, to colleagues only |
| prefix g | lazygit popup |
| prefix G · `gf` | Git actions menu (`git-fzf`): add+commit, +push, pick files, Claude-drafted message, amend, undo, sync, fixup, stash, branches |
| Ctrl+h/j/k/l | Move between nvim splits and tmux panes |
| Ctrl+f | tmux-fzf (sessions, windows, panes, commands) |
| prefix a · prefix h · prefix r | Toggle pane sync · cheat sheet · reload config |

Shell: `asp` / `asr` pick the AWS profile / region (the profile's `region =` in
`~/.aws/config` is applied automatically). `GetInstances` = EC2 picker in the shell.

## Jenkins (`jenkins-fzf`)

Pick a job, answer its parameters (fzf for choices and booleans, defaults filled in),
check the summary, and the console log follows live in a new tmux window
(tab shows ◐ running, then ✔ / ✘). Uses the REST API with curl + jq.

One-time login, per person (never commit it):

```bash
mkdir -p ~/.config/jenkins-fzf && (umask 077; cat > ~/.config/jenkins-fzf/credentials) <<'EOF'
JENKINS_URL=https://jenkins.example.com
JENKINS_USER=you@example.com
JENKINS_TOKEN=<Jenkins → your name → Security → API Token → Add new token>
EOF
```

`JENKINS_USER` is the e-mail address (the short user name is rejected).

| Key (in the job list) | What |
|---|---|
| Enter | Run: prompts each parameter, then y/N |
| Ctrl-r | Rerun the last build with the same values (`e` = edit them first) |
| Ctrl-b | Builds of the job: console, follow, rerun one, abort |
| Ctrl-l · Ctrl-y | Last console in `less` · copy the job URL (tmux buffer) |
| Alt-r | Running builds + queue: follow, abort, cancel |
| Alt-w | Auto-watch after Run on/off (default on; remembered in `~/.config/jenkins-fzf/settings`) |

In the Running and Builds lists the preview pane streams the selected build's log live.

`jenkins-fzf -c` (Alt+m → d) puts both in one list: running ◐ and queued … builds pinned
on top, every job below. It refreshes by itself when a build starts, finishes or leaves the
queue (keeping your cursor where it was), and the preview streams a running build's log.
Enter runs a job or follows a build; Ctrl-x aborts a build or cancels a queued one.

Production guard: if `CONFIRM_PRODUCTION`, `IS_PROD` or `PROD_CONFIRMATION` is true,
or the job path, environment or AWS profile contains "prod", you must type `yes`.

## Alerts: Zabbix + incident.io

The status bar shows open Zabbix problems and active incident.io incidents:

`󰀦 D1 H2 A1 W5 ●3 │ 󰈸 2`: counts per severity (Disaster, High, Average, Warning),
●3 not acknowledged, 2 active incidents (red when one is live). `󰄬` = nothing open,
`?` = the last fetch failed (counts dimmed). A new High/Disaster problem or a new incident
pops a tmux message. `alerts-status` reads a cache and fetches every 60 s in the background,
so the bar never waits on the network. Each part is hidden until it has a login.

`zabbix-fzf` (prefix Z) lists problems worst first and refreshes every 30 s. The preview shows
the trigger, its current value, acknowledgements, the trigger's recent PROBLEM/OK history and the
host (interfaces, agent availability, groups, other problems, latest CPU/memory/disk).

| Key | What |
|---|---|
| Enter · Tab | Details in `less` · mark several problems |
| Ctrl-a · Alt-u · Ctrl-n | Acknowledge (optional message) · unacknowledge · add a message |
| Ctrl-z · Alt-z | Suppress for 1h / 4h / 1d / 1w / until resolved · unsuppress |
| Ctrl-x | Close (only triggers that allow manual close) |
| Ctrl-s · Ctrl-t · Ctrl-y | ssh to the host in a new window (`clssh.sh`, main agent interface) · scp to or from it (`scp-fzf`) · copy the Zabbix link |
| Alt-j | Jira ticket for the problem (or the marked ones): a Task assigned to you, with the summary filled in as `host: problem` and the problem details and Zabbix link as the description. You can change the summary and edit the description; it is created only after `y`. Then it offers to add the ticket link as a message on the problem. `ZABBIX_JIRA_PROJECT` / `ZABBIX_JIRA_TYPE` change the project and type |
| Alt-k · Alt-a · Alt-s | Unacknowledged only · all severities · show suppressed |
| Alt-h · Alt-m | Hosts (worst problem, availability, maintenance) · maintenance windows |

Every write shows the problems and asks y/N first. `zabbix-fzf host NAME` opens one host's problems.
`zabbix-fzf -l` prints the list, `-a` all severities, `-H` hosts, `-m` maintenance.

`incident-fzf` (Alt+m → x) is read-only: active incidents (triage, live, paused; Alt-a adds
post-incident) with severity, status, lead, summary, custom fields and the update timeline.
Incidents opened from an alert show `created by alert: <alert title>`. Ctrl-y copies the incident
link, Ctrl-s the Teams channel link (Slack when the incident has a Slack channel).

Notes:

* The token sees what its Zabbix user sees: problems and hosts only for that user's host groups.
  Acknowledge / suppress / close need a user role allowed to do them on those groups; if not,
  the Zabbix error is shown and nothing changes.
* Ctrl-s uses the host's main agent interface. Databases monitored through `smipdba02` (agent 2)
  list that box as their interface, so Ctrl-s on them lands on `smipdba02`.
* Clicking opens the alerts menu anywhere on the right half of the bar (alerts, EC2, host, clock):
  tmux 3.3 cannot make a single segment clickable.
* `alerts-status show` prints the cached summary in a shell; `alerts-status refresh` fetches now.

One-time logins, per person (never commit them):

```bash
mkdir -p ~/.config/zabbix-fzf ~/.config/incident-fzf
(umask 077; cat > ~/.config/zabbix-fzf/credentials) <<'EOF'
ZABBIX_URL=https://zabbix.example.com
ZABBIX_TOKEN=<Zabbix → User settings → API tokens → Create API token>
EOF
(umask 077; cat > ~/.config/incident-fzf/credentials) <<'EOF'
INCIDENT_API_KEY=<incident.io → Settings → API keys → Add: "View data…" (+ "View all incident data" for private ones)>
EOF
```

zabbix7 sends its certificate without the Amazon intermediate. On the first TLS failure,
`zabbix-fzf` downloads the issuer from the certificate's AIA URL, accepts it only if it verifies against
the system roots, and keeps the bundle in `~/.config/zabbix-fzf/ca-bundle.pem`. Verification stays on.
Tuning (interval, counted severity, which severities notify) goes in `~/.config/alerts-status/settings`
(see `alerts-status -h`).

## Claude Code mods

From [anthropics/claude-code-playground](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods)
(needs Claude Code 2.1.287+). `install.sh` keeps a sparse clone in
`~/.local/share/claude-code-playground` and installs them at user scope.

| Mod | What you get |
|---|---|
| **blast-radius** | Holds risky shell commands Claude runs (`rm -r`/`-f`, `git reset --hard`, `git clean`, force push, `git checkout .`, migrations), shows what they would delete or drop, and waits for **1** Proceed / **2** Cancel. Works in auto mode too. Does *not* cover `terraform destroy`, `aws s3 rm`, `kubectl delete`. |
| **replay-theater** | After a turn that edited files: `▶ Replay: N edits (press r)` above the prompt, or `/replay`. Step through each diff with n / p, c closes. |
| **token-weather** | One line above the prompt: ☀ Clear → ☁ → ☂ → ☇ → ↯ Compact soon, % of context, tokens used, and a bar chart of the last turns. |

Update: `git -C ~/.local/share/claude-code-playground pull`, then restart Claude.
Turn one off: `claude plugin disable token-weather@claude-code-playground-mods` (`enable` to undo).

## Themes and options

18 themes:

| Kind | Themes |
|---|---|
| Dark | **Dracula** (default), Catppuccin Mocha, Tokyo Night, Gruvbox Dark, Nord, Rosé Pine, Kanagawa, Everforest |
| Near-black / black | Oxocarbon (`#161616`), Kanagawa Dragon (`#181616`), Vesper (`#101010`), Moonfly (`#080808`), Void (pure `#000000`) |
| Light | Catppuccin Latte, GitHub Light, Solarized Light, Rosé Pine Dawn, Gruvbox Light |

One choice colours everything:

| What | When it changes |
|---|---|
| tmux status bar, borders, menus | at once |
| Pane background and the 16 terminal colours inside tmux (`ls`, git, prompt…) | at once (option "Theme colours in panes"; off = your terminal's own) |
| fzf pickers (`aws-*`, `ec2-fzf`, `jenkins-fzf`, `zabbix-fzf`, `git-fzf`…) and their colours | next time you open one |
| Neovim colour scheme | at once, also in Neovims that are already open |
| starship prompt | next prompt |
| fzf / bat / delta in a shell | next prompt |
| lazygit | next start |

**Alt+m → T** (or `tm-theme`) opens the picker with a preview of the bar, a shell and code in
each theme. Enter applies it, Tab tries it on the tmux bar only, Esc goes back. Or:
`tm-theme apply gruvbox`, `tm-theme list` (󰖔 dark, 󰖨 light).

Light themes paint the pane background and text inside tmux, so they look right even in a
dark terminal. Outside tmux your terminal keeps its own colours; set its profile to match
if you want the whole window light. With "Theme colours in panes" off, a light theme leaves
the panes to your terminal, which only looks right if the terminal is light too.

**Alt+m → O** (or `tm-options menu`) is the Options menu. Each pick applies at once and the menu
reopens:

| Look | Behaviour |
|---|---|
| Theme · status bar top/bottom · powerline segments on/off · separators (powerline, round, slant, flat) · mode label (full, short, icon) · 24-hour clock · dim inactive panes · pane borders (header, arrows) · theme colours in panes · Claude icons on tabs | mouse · status refresh (1, 2, 5, 15 s) · alerts, Claude usage and Kubernetes health in the status bar · alert pop-up messages · Jenkins auto-watch · cheat sheet at SSH login |

"Reset all options" returns to the defaults in `~/.tmux.conf` and keeps the theme.

Saved in `~/.config/terminal-maxxing/`: `theme` (the name), `options.conf` (tmux settings,
sourced at the end of `~/.tmux.conf`), and the generated `lazygit.yml` / `starship.toml`.
`install.sh` keeps your choice and installs every theme's Neovim colour scheme (or run
`:Lazy install`). Until a scheme is installed Neovim shows its built-in one on the theme's
background, then switches by itself when the install finishes.

Menus (Alt+m, Options, Alerts) take the theme colours on tmux 3.4 or newer; tmux 3.3 draws
them in the terminal's own colours. On Debian 12 (which ships 3.3a) `install.sh` puts the
official bookworm-backports tmux 3.5a in `~/.local/bin`, checksum-checked against the Debian
archive. Run `tmux kill-server` once afterwards (this closes your sessions) so the new
server starts.

Your own theme: copy a file in `~/.config/terminal-maxxing/themes/`, change the colours, run
`tm-theme build` (writes the tmux theme file) and `tm-theme apply <name>`. Add the Neovim
colour scheme plugin to `~/.config/nvim/lua/plugins/colorscheme.lua` if it isn't installed yet.
A palette sets `NVIM=` (Neovim colorscheme), `BAT=`/`DELTA=` (syntax themes), `MODE="light"`
for a light theme. Neovim draws its background in the palette's `BG`, so it's the same colour
as the tmux pane around it.
Scripts get the colours from `~/.config/terminal-maxxing/palette.sh` (Dracula if it's missing).

## Status bar

`~/.config/tmux/plugins/tmux-dracula-oasis` is a Dracula copy of
[tmux-oasis](https://github.com/uhs-robert/tmux-oasis) (MIT) with a "segments" mode:
one coloured block per module.

`mode · session · SYNC · ZOOM · AWS profile/region │ windows │ ✻ Claude · 󰈈 watches · k8s · alerts · EC2 host · hostname · clock`

SYNC shows while panes are synchronized, ZOOM (pink, with the number of hidden panes) while a pane is zoomed (`prefix z`).

Window tabs show Claude's state: 󱙺 Claude open, 󰚩 working, 󰂞 needs input, 󰗠 done.
Layout is set in the Theme section of `~/.tmux.conf` (see the plugin README); colours come from the theme ([Themes and options](#themes-and-options)).

## What's in `home/` (copied to `~`)

| Path | What |
|---|---|
| `.bashrc`, `.bash_profile`, `.zshrc` | Bash & Zsh setup (`shell.zsh`, `path.sh`), fzf colours/keys, `GetInstances`, `EDITOR=nvim`, `GEMINI_MODEL=gemini-4-neon` |
| `.tmux.conf` | keys above, status bar settings, Claude hooks |
| `asp_fzf_tmux.sh` | `asp` / `asr` profile and region pickers |
| `aws-tools/` | `aws-*` lookups + `aws-menu`; see `aws-tools/README.md` |
| `bin/cloudflare-fzf` | Cloudflare picker: zones/DNS, Workers (`wrangler tail`), Pages, R2, KV, D1, Zero Trust tunnels |
| `bin/ec2-fzf`, `bin/ec2-ssm-only`, `bin/ssh-config-gen` | EC2 picker, SSM-only profiles, generated SSH config |
| `bin/scp-fzf` | SCP to or from any server: server, direction and file pickers |
| `bin/claude-agents` | Sidebar, stream and grid views of the sub-agents a Claude session launches; `PreToolUse` hook opens it |
| `bin/git-fzf` | git combo actions menu; every git command is shown before it runs |
| `bin/jenkins-fzf` | Jenkins job picker / runner (login in `~/.config/jenkins-fzf/credentials`) |
| `bin/jira-fzf` | Jira Cloud in fzf (REST v3). Login in `~/.config/jira-fzf/credentials` (chmod 600): `JIRA_URL=https://your-site.atlassian.net`, `JIRA_EMAIL=…`, `JIRA_TOKEN=…` from id.atlassian.com → Security → API tokens. Every write asks y/N |
| `bin/confluence-fzf`, `bin/confluence-md` | Confluence picker; storage-format ⇄ Markdown converter (Python stdlib, block-preserving: `confluence-md check PAGE.xml` reports how a page survives an edit). Unsaved drafts: `~/.cache/confluence-fzf/drafts` |
| `bin/loki-fzf`, `bin/k8s-fzf`, `bin/k8s-health` | Loki search; Kubernetes pods; the 󱃾 k8s N pill (pods failing ≥ 5 min, every 2 min, cache in `$XDG_RUNTIME_DIR/k8s-health`). Data from the same MCP services Claude uses (`loki-mcp`, `loki-eu-mcp`, `k8s-metrics` in `~/.claude.json`) |
| `bin/what-changed`, `bin/morning-brief`, `bin/aws-console`, `bin/mcp-call`, `bin/tm-doctor` | change timeline (each picker's read-only `_events` subcommand + CloudTrail / k8s MCP); morning brief (`_brief`, `_summary`); console sign-in links; `mcp-call SERVER TOOL JSON` calls one MCP tool over HTTP (read-only tools only are used); setup health check (each picker's read-only `_check` subcommand) |
| `bin/claude-waiting`, `bin/shift-summary` | ✻ waiting/done counts and Alt+w (fed by `~/.claude/hooks/tmux-claude-state.sh`, which also clears "waiting" after you answer, via PostToolUse); end-of-shift summary (each picker's `_shift SINCE` subcommand, read-only) |
| `bin/claude-fzf`, `bin/claude-usage` | Claude sessions picker (live + past, resume); `✻ 5h N% · wk N%` plan usage segment on the right of the bar (every 120 s from the endpoint behind `/usage`, using Claude Code's own login; Alt+m → Options → u hides it) |
| `bin/tm-watch`, `bin/clip-history`, `bin/tm-setup` | 󰈈 watches pill (each picker's read-only `_state ID` subcommand; list in `~/.local/state/terminal-maxxing/watch`); encrypted clipboard history (collector started by `.tmux.conf`, one per tmux server, polls the buffer list each second); first-time setup |
| `bin/zabbix-fzf`, `bin/incident-fzf`, `bin/alerts-status` | Zabbix problems/hosts (ack, suppress, C-r re-check now), incident.io incidents, status bar segment |
| `bin/bconn-fzf` | fzf version of `bconn` (bastions in `/opt/shared/bconn/bastions.csv`) |
| `bin/tmux-menu`, `bin/tmux-dev`, `bin/tmux-claude-popup`, `bin/tmux-gemini-popup` | Alt+m launcher, dev windows (Claude / Gemini), persistent Claude & Gemini (`gemini-4-neon`) popups |
| `bin/gemini-ask`, `bin/gemini-fzf`, `.gemini/hooks/tmux-gemini-state.sh` | Briefed Gemini CLI windows, Gemini sessions picker, Gemini → tmux tab state |
| `bin/myhelp` | cheat sheet |
| `bin/tm-theme`, `bin/tm-options`, `.config/terminal-maxxing/` | themes (palettes, `palette.sh` for scripts) and the Options menu |
| `clssh.sh`, `fh.sh`, `tmux-new-session.sh` | cluster SSH/SSM, history picker, `nt` session helper |
| `.claude/hooks/tmux-claude-state.sh` | Claude Code → tmux tab state |
| `.config/nvim` | LazyVim config; `lua/config/dev_layout.lua` = IDE-style startup in dev windows |
| `.config/tmux/plugins/tmux-dracula-oasis` | status bar plugin |
| `.config/ec2-fzf/ssm-profiles` | profiles reached through SSM (`gotoaws`) instead of ssh |
| `.config/lazygit`, `.config/starship.toml`, `.config/herdr` | base configs (colours come from tm-theme; herdr stays Dracula); starship has short names for the AWS profiles |

**Not included** (per machine, or secret): `~/.aws`, `~/.ssh` keys/config,
`~/.kubes`, your `ec2-fzf/keymap` entries, `~/.config/{jenkins,zabbix,incident}-fzf/credentials`. `/opt/shared/...` (shared AWS config,
bconn bastions and keys) exists only on the shared boxes; the scripts fall back without it.

## Custom fonts (`fonts/`)

Built-in, reproducible coding and terminal monospace fonts (`.ttf`, `.otf`, `.woff2` + Python source & visual specimens), installed automatically by `./install.sh` (skip with `--no-fonts`):

| Font | Path | Character | Cell | Features |
|---|---|---|---|---|
| **Jetstream Mono** | `fonts/jetstream-mono/` | Very close to JetBrains Mono — tall `550` x-height, fuller `484u` fill, stadium ovals (`k = 0.63`), pure round dots, parallel-slanted `<=`/`>=`, high 5-pointed `*`, true 9° italics (`a`, `f`) | `600 × 1200` | 6 styles (`Regular`, `Medium`, `Bold` + Italics), 37 `calt` ligatures (`&&`, `**`, `!!`), round-dotted zero (`+zero` slashed), 128 Box Drawing, 32 Blocks, 256 Braille, Powerline (`    `) |
| **Kestrel Mono** | `fonts/kestrel-mono/` | JetBrains Mono-inspired geometric superellipse with subtle humanist warmth, tall `550` x-height, true 9° italics (`a`, `f`) | `600 × 1200` | 6 styles (`Regular`, `Medium`, `Bold` + Italics), 34 `calt` ligatures, slashed zero (`+zero` dotted), 128 Box Drawing, 32 Blocks, 256 Braille, Powerline (`    `) |
| **Carbon Mono** | `fonts/carbon-mono/` | Compact Berkeley Mono × Iosevka retro-technical monospace (+11% columns per tmux split), taut `k = 0.68` geometry, square-cut dots, chamfered `{}`, hooked `7`, true 10° italics | `540 × 1200` | 6 styles (`Regular`, `Medium`, `Bold` + Italics), 34 `calt` ligatures, dotted zero (`+zero` slashed), 128 Box Drawing, 32 Blocks, 256 Braille, Powerline (`    `) |

## Contributing

Change files under `home/`, test on your box (`./install.sh` again, then `prefix + r`),
and open a pull request. Keep it free of keys, tokens and personal paths:
use `$HOME`, not `/home/<you>`.
