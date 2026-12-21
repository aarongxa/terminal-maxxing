#!/usr/bin/env bash
# Regression tests for net-fzf, sys-fzf, tmux-menu uniqueness, and macOS + Linux code paths.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NET="$REPO_ROOT/home/bin/net-fzf"
SYS="$REPO_ROOT/home/bin/sys-fzf"
TS="$REPO_ROOT/home/bin/ts-fzf"
SESH="$REPO_ROOT/home/bin/tm-sesh"
SNAP="$REPO_ROOT/home/bin/tm-snapshot"
PASS=0
FAIL=0

pass() { printf '  ✔ %s\n' "$*"; PASS=$((PASS + 1)); }
fail() { printf '  ✖ %s\n' "$*" >&2; FAIL=$((FAIL + 1)); }
assert_contains() {
  local label=$1 haystack=$2 needle=$3
  if grep -qF -- "$needle" <<<"$haystack"; then pass "$label"
  else fail "$label (expected to find '$needle')"; fi
}

echo "==> 1. Shell syntax checks (Bash & Zsh)"
for f in "$NET" "$SYS" "$TS" "$SESH" "$SNAP" "$REPO_ROOT/home/bin/tmux-menu" "$REPO_ROOT/home/bin/tm-options" "$REPO_ROOT/home/bin/myhelp" "$REPO_ROOT/home/bin/tm-doctor" "$REPO_ROOT/home/.bashrc" "$REPO_ROOT/install.sh"; do
  if bash -n "$f"; then pass "bash -n ${f#$REPO_ROOT/}"; else fail "bash -n ${f#$REPO_ROOT/}"; fi
done
if [[ -x /bin/bash ]]; then
  for f in "$NET" "$SYS" "$TS" "$SESH" "$SNAP" "$REPO_ROOT/home/bin/tmux-menu"; do
    if /bin/bash -n "$f"; then pass "/bin/bash (3.2) -n ${f#$REPO_ROOT/}"; else fail "/bin/bash -n ${f#$REPO_ROOT/}"; fi
  done
fi
if command -v zsh >/dev/null 2>&1; then
  if zsh -n "$REPO_ROOT/home/.config/terminal-maxxing/shell.zsh"; then pass "zsh -n shell.zsh"; else fail "zsh -n shell.zsh"; fi
fi

echo "==> 2. tmux-menu key uniqueness & myhelp net topic"
dups=$(python3 - "$REPO_ROOT/home/bin/tmux-menu" <<'PY'
import re, sys
txt = open(sys.argv[1]).read()
m = re.search(r'section_items\(\).*?^\}', txt, re.S | re.M)
block = m.group(0)
# Match menu tuples: "label"  key  "cmd"
keys = re.findall(r'"[^"]+"\s+([^\s"]+)\s+"', block)
seen, d = set(), []
for k in keys:
    k_clean = k.strip("'")
    if k_clean in seen: d.append(k_clean)
    seen.add(k_clean)
print(" ".join(d))
PY
)
if [[ -z "$dups" ]]; then pass "tmux-menu keys unique across all sections"; else fail "tmux-menu duplicate keys: $dups"; fi

out=$(MYHELP_NOPAGER=1 "$REPO_ROOT/home/bin/myhelp" net)
assert_contains "myhelp net includes net-fzf" "$out" "net-fzf"
assert_contains "myhelp net includes sys-fzf" "$out" "sys-fzf"
assert_contains "myhelp net includes ts-fzf" "$out" "ts-fzf"

echo "==> 2b. Searchable tmux-menu fzf rows, Pinned/Recent MRU, section filters & alignment"
TM_STATE=$(mktemp -d)
PINS_F="$TM_STATE/pins"
MRU_F="$TM_STATE/mru"

fzf_large=$(TM_MENU_PINS="$PINS_F" TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _fzf_rows large c p)
fzf_med=$(TM_MENU_PINS="$PINS_F" TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _fzf_rows medium c p)
n_large=$(printf '%s\n' "$fzf_large" | wc -l | tr -d ' ')
n_med=$(printf '%s\n' "$fzf_med" | wc -l | tr -d ' ')
if (( n_large >= 60 )); then pass "tmux-menu _fzf_rows large emits $n_large items"; else fail "tmux-menu _fzf_rows large too few ($n_large)"; fi
if (( n_med > 15 && n_med < n_large )); then pass "tmux-menu _fzf_rows medium emits $n_med picks (< $n_large)"; else fail "tmux-menu _fzf_rows medium unexpected ($n_med vs $n_large)"; fi
assert_contains "tmux-menu _fzf_rows includes Network diag" "$fzf_large" "Network diag (net-fzf)"
assert_contains "tmux-menu _fzf_rows includes Local diag" "$fzf_large" "Local diag (sys-fzf)"
assert_contains "tmux-menu _fzf_rows includes Tailscale" "$fzf_large" "Tailscale (ts-fzf)"
assert_contains "tmux-menu _fzf_rows includes searchable keywords" "$fzf_large" "speedtest"

# Test Pin toggle, MRU ordering, deduplication & section quick-filter
TM_MENU_PINS="$PINS_F" "$REPO_ROOT/home/bin/tmux-menu" _pin_toggle '&'
TM_MENU_PINS="$PINS_F" "$REPO_ROOT/home/bin/tmux-menu" _pin_toggle '>'
TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _mru_record '?'
TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _mru_record '&'
TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _mru_record 'c'
fzf_with_state=$(TM_MENU_PINS="$PINS_F" TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _fzf_rows large c p all)
n_with_state=$(printf '%s\n' "$fzf_with_state" | wc -l | tr -d ' ')
if [[ "$n_with_state" == "$n_large" ]]; then pass "tmux-menu pinned+recent deduplicated cleanly ($n_with_state == $n_large)"; else fail "tmux-menu dedup mismatch ($n_with_state vs $n_large)"; fi
first_row=$(sed -n '1p' <<<"$fzf_with_state")
third_row=$(sed -n '3p' <<<"$fzf_with_state")
assert_contains "tmux-menu row 1 is ★ PINNED Tailscale" "$first_row" "★ PINNED"
assert_contains "tmux-menu row 1 has pinned key >" "$first_row" "Tailscale (ts-fzf)"
assert_contains "tmux-menu row 3 is ↺ RECENT Claude popup" "$third_row" "↺ RECENT"
assert_contains "tmux-menu row 3 has recent item Claude popup" "$third_row" "Claude popup"

# Unpin '>' and verify it leaves pinned
TM_MENU_PINS="$PINS_F" "$REPO_ROOT/home/bin/tmux-menu" _pin_toggle '>'
if ! grep -Fxq '>' "$PINS_F"; then pass "tmux-menu _pin_toggle unpins cleanly"; else fail "tmux-menu _pin_toggle failed to unpin"; fi

# Section quick-filter (Alt+7 -> sys)
fzf_sys=$(TM_MENU_PINS="$PINS_F" TM_MENU_MRU="$MRU_F" "$REPO_ROOT/home/bin/tmux-menu" _fzf_rows large c p sys)
n_sys=$(printf '%s\n' "$fzf_sys" | wc -l | tr -d ' ')
if (( n_sys == 9 )); then pass "tmux-menu section filter sys returns all 9 system items"; else fail "tmux-menu section filter sys returned $n_sys items"; fi
assert_contains "tmux-menu section filter sys marks pinned item ★ PINNED" "$fzf_sys" "★ PINNED"

# Verify every row (including ★ PINNED & ↺ RECENT) has 7 tab fields and aligned │ rail at col 11
align_bad=$(python3 -c '
import re, sys
ansi = re.compile(r"\x1b\[[0-9;]*m")
bad = []
for i, line in enumerate(sys.stdin, 1):
    parts = line.rstrip("\n").split("\t")
    if len(parts) < 7:
        bad.append(f"line {i}: {len(parts)} fields")
        continue
    vis = ansi.sub("", parts[0])
    pos = vis.find("│")
    if pos != 11:
        bad.append(f"line {i}: rail at {pos} ({vis[:15]!r})")
print("; ".join(bad[:5]))
' <<<"$fzf_with_state")
if [[ -z "$align_bad" ]]; then pass "tmux-menu _fzf_rows all rows (incl. PINNED/RECENT) have 7 fields & aligned │ rail"; else fail "tmux-menu alignment: $align_bad"; fi
rm -rf "$TM_STATE"

# Verify tm-options keys are unique
opt_dups=$(python3 - "$REPO_ROOT/home/bin/tm-options" <<'PY'
import re, sys
txt = open(sys.argv[1]).read()
keys = re.findall(r'"[^|]+\|[^|]+\|[^|]+\|([^"]+)"', txt)
seen, d = set(), []
for k in keys:
    if k in seen: d.append(k)
    seen.add(k)
print(" ".join(d))
PY
)
if [[ -z "$opt_dups" ]]; then pass "tm-options menu keys unique"; else fail "tm-options duplicate keys: $opt_dups"; fi

# Isolated tmux dispatch test
if command -v tmux >/dev/null 2>&1; then
  sock="tm-menu-regtest-$$"
  if tmux -L "$sock" new-session -d -s t -x 100 -y 30 'sleep 5' 2>/dev/null; then
    cmdf=$(mktemp)
    printf '%s' "set-option -g @tm_dispatch_regtest 'ok'" > "$cmdf"
    TMUX="" tmux_bin=$(command -v tmux)
    # Run dispatch pointing at isolated server via TMUX_TMPDIR/socket wrapper
    (
      mock_t=$(mktemp -d)
      printf '#!/usr/bin/env bash\nexec "%s" -L "%s" "$@"\n' "$tmux_bin" "$sock" > "$mock_t/tmux"
      chmod +x "$mock_t/tmux"
      PATH="$mock_t:$PATH" "$REPO_ROOT/home/bin/tmux-menu" _dispatch c %0 "$cmdf"
      rm -rf "$mock_t"
    )
    got=$(tmux -L "$sock" show-option -gqv @tm_dispatch_regtest 2>/dev/null || true)
    tmux -L "$sock" kill-server 2>/dev/null || true
    if [[ "$got" == "ok" && ! -e "$cmdf" ]]; then
      pass "tmux-menu _dispatch executes command & cleans up temp file"
    else
      rm -f "$cmdf"
      fail "tmux-menu _dispatch failed (got='$got')"
    fi
  fi
fi

echo "==> 3. Help & CLI argument handling"
assert_contains "net-fzf -h" "$("$NET" -h)" "net-fzf status"
assert_contains "sys-fzf -h" "$("$SYS" -h)" "sys-fzf summary"
assert_contains "ts-fzf -h" "$("$TS" -h)" "ts-fzf status"
assert_contains "tm-sesh -h" "$("$SESH" -h)" "tm-sesh"
assert_contains "tm-snapshot -h" "$("$SNAP" -h)" "tm-snapshot save"

echo "==> 3c. Atuin config, tm-sesh discovery & tm-snapshot save/reboot/restore"
python3 - "$REPO_ROOT/home/.config/atuin/config.toml" <<'PY'
import sys, tomllib
cfg = tomllib.load(open(sys.argv[1], "rb"))
assert cfg["filter_mode_shell_up_key_binding"] == "directory"
assert cfg["secrets_filter"] is True
assert cfg["enter_accept"] is False
PY
pass "atuin config.toml valid TOML with directory-up, secrets_filter, safe enter_accept"

out=$(TM_SESH_ROOTS="$REPO_ROOT/.." "$SESH" -l repos)
assert_contains "tm-sesh -l repos finds terminal-maxxing repo" "$out" "terminal-maxxing"

if command -v tmux >/dev/null 2>&1 && command -v jq >/dev/null 2>&1; then
  snap_sock="tm-snap-regtest-$$"
  snap_dir=$(mktemp -d)
  mock_t=$(mktemp -d)
  tmux_bin=$(command -v tmux)
  printf '#!/usr/bin/env bash\nexec "%s" -L "%s" "$@"\n' "$tmux_bin" "$snap_sock" > "$mock_t/tmux"
  chmod +x "$mock_t/tmux"

  # Build a 2-session, 3-window, 4-pane workspace
  "$tmux_bin" -L "$snap_sock" -f /dev/null new-session -d -s alpha -n code -c "$REPO_ROOT" 'sleep 30'
  "$tmux_bin" -L "$snap_sock" split-window -h -t alpha:code -c /tmp 'sleep 30'
  "$tmux_bin" -L "$snap_sock" new-window -t alpha -n logs -c /tmp 'sleep 30'
  "$tmux_bin" -L "$snap_sock" new-session -d -s beta -n shell -c "$REPO_ROOT" 'sleep 30'

  out=$(TMUX="" PATH="$mock_t:$PATH" TM_SNAPSHOT_DIR="$snap_dir" "$SNAP" save test-snap)
  assert_contains "tm-snapshot save reports 2 sessions, 3 windows, 4 panes" "$out" "2 session(s), 3 window(s), 4 pane(s)"
  if [[ -L "$snap_dir/latest.json" ]]; then pass "tm-snapshot creates latest.json symlink"; else fail "tm-snapshot missing latest.json"; fi

  # Simulate full machine reboot by killing tmux server
  "$tmux_bin" -L "$snap_sock" kill-server 2>/dev/null || true

  # Verify reboot-safe autosave does NOT clobber rich latest.json with an empty 1-pane shell
  "$tmux_bin" -L "$snap_sock" -f /dev/null new-session -d -s tempboot -c "$HOME" 'sleep 30'
  TMUX="" PATH="$mock_t:$PATH" TM_SNAPSHOT_DIR="$snap_dir" "$SNAP" auto
  saved_s=$(jq -r '.counts.sessions' "$snap_dir/latest.json")
  if [[ "$saved_s" == "2" ]]; then pass "tm-snapshot auto preserves pre-reboot snapshot"; else fail "tm-snapshot auto clobbered latest.json (sessions=$saved_s)"; fi
  "$tmux_bin" -L "$snap_sock" kill-server 2>/dev/null || true

  # Restore full workspace from scratch
  out=$(TMUX="" PATH="$mock_t:$PATH" TM_SNAPSHOT_DIR="$snap_dir" "$SNAP" restore)
  assert_contains "tm-snapshot restore recreates both sessions" "$out" "+2 session(s) created"
  restored_panes=$("$tmux_bin" -L "$snap_sock" list-panes -a 2>/dev/null | wc -l | tr -d ' ')
  if [[ "$restored_panes" == "4" ]]; then pass "tm-snapshot restore recreated all 4 panes & layouts"; else fail "tm-snapshot restored $restored_panes panes (expected 4)"; fi

  "$tmux_bin" -L "$snap_sock" kill-server 2>/dev/null || true
  rm -rf "$snap_dir" "$mock_t"
fi

echo "==> 3b. Tailscale ts-fzf tests (mocked CLI)"
MOCK_TS=$(mktemp)
cat > "$MOCK_TS" <<'EOF'
#!/usr/bin/env bash
case "$*" in
  "status --json")
    cat <<'JSON'
{
  "BackendState": "Running",
  "MagicDNSSuffix": "tailtest.ts.net",
  "Self": {"HostName": "macbook", "DNSName": "macbook.tailtest.ts.net.", "OS": "macOS", "TailscaleIPs": ["100.64.0.1"], "Online": true},
  "Peer": {
    "p1": {"HostName": "linuxbox", "DNSName": "linuxbox.tailtest.ts.net.", "OS": "linux", "TailscaleIPs": ["100.64.0.2"], "Online": true, "Active": false, "ExitNode": false, "ExitNodeOption": true, "CurAddr": "", "Relay": "nyc", "RxBytes": 2048, "TxBytes": 4096},
    "p2": {"HostName": "localhost", "DNSName": "myiphone.tailtest.ts.net.", "OS": "iOS", "TailscaleIPs": ["100.64.0.3"], "Online": true, "Active": true, "ExitNode": false, "ExitNodeOption": false, "CurAddr": "192.168.1.50:41641", "Relay": "nyc", "RxBytes": 1024, "TxBytes": 512}
  }
}
JSON
    ;;
  "debug prefs") echo '  "CorpDNS": true,' ;;
  "set --exit-node=linuxbox --exit-node-allow-lan-access=true") echo "EXIT_SET_OK" ;;
  "set --exit-node=") echo "EXIT_OFF_OK" ;;
  *) echo "MOCK_TS: $*" ;;
esac
EOF
chmod +x "$MOCK_TS"
out=$(TM_TAILSCALE_BIN="$MOCK_TS" "$TS" status)
assert_contains "ts-fzf status shows Running" "$out" "Running"
assert_contains "ts-fzf status uses MagicDNS shortname (myiphone, not localhost)" "$out" "myiphone"
assert_contains "ts-fzf status tags exit node" "$out" "[exit node]"
assert_contains "ts-fzf status shows direct address" "$out" "direct 192.168.1.50:41641"
out=$(TM_TAILSCALE_BIN="$MOCK_TS" "$TS" --_preview linuxbox)
assert_contains "ts-fzf preview shows DNS & traffic" "$out" "linuxbox.tailtest.ts.net"
out=$(TM_TAILSCALE_BIN="$MOCK_TS" "$TS" exit linuxbox)
assert_contains "ts-fzf exit enables exit node with LAN access" "$out" "EXIT_SET_OK"
out=$(TM_TAILSCALE_BIN="$MOCK_TS" "$TS" exit off)
assert_contains "ts-fzf exit off disables exit node" "$out" "EXIT_OFF_OK"
rm -f "$MOCK_TS"

if [[ "$(uname -s)" == "Darwin" ]]; then
  echo "==> 4. Live macOS (Darwin) diagnostics"
  out=$("$NET" status --offline)
  assert_contains "macOS net-fzf status shows Darwin" "$out" "Network Health (Darwin"
  assert_contains "macOS net-fzf status shows Active Interface" "$out" "Active Interface"
  assert_contains "macOS net-fzf status shows DNS Resolvers" "$out" "DNS Resolvers"

  out=$("$NET" tune status)
  assert_contains "macOS net-fzf tune status shows delayed_ack" "$out" "net.inet.tcp.delayed_ack"
  assert_contains "macOS net-fzf tune status shows pacing" "$out" "net.inet.tcp.pacing"

  out=$("$SYS" summary)
  assert_contains "macOS sys-fzf summary shows Darwin" "$out" "Local System Health (Darwin"
  assert_contains "macOS sys-fzf summary shows Top CPU Processes" "$out" "Top CPU Processes"

  out=$("$SYS" usb)
  assert_contains "macOS sys-fzf usb shows Thunderbolt" "$out" "Thunderbolt / USB4 Buses"
  assert_contains "macOS sys-fzf usb shows USB Host Topology" "$out" "USB Host Topology"

  out=$("$SYS" displays)
  assert_contains "macOS sys-fzf displays shows HiDPI" "$out" "Displays & HiDPI Virtual Scaling"
  assert_contains "macOS sys-fzf displays shows Power Mode" "$out" "AC Charger, Battery & Power Mode"
fi

echo "==> 5. Linux code-path verification (mocked Linux utilities)"
MOCK_BIN=$(mktemp -d)
trap 'rm -rf "$MOCK_BIN"' EXIT

cat > "$MOCK_BIN/ip" <<'EOF'
#!/usr/bin/env bash
case "$*" in
  *"route show default"*) echo "default via 10.0.0.1 dev eth0 proto dhcp metric 100" ;;
  *"-4 -o addr show dev eth0"*) echo "2: eth0    inet 10.0.0.42/24 brd 10.0.0.255 scope global eth0" ;;
  *"link show dev eth0"*) echo "2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq state UP" ;;
  *"-br link show"*) echo "eth0 UP aa:bb:cc:dd:ee:ff"; echo "wg0 UNKNOWN" ;;
  *"-br addr show"*) echo "eth0 UP 10.0.0.42/24" ;;
  *) echo "eth0 10.0.0.42/24" ;;
esac
EOF
cat > "$MOCK_BIN/ethtool" <<'EOF'
#!/usr/bin/env bash
if [[ "${1:-}" == "-i" ]]; then
  echo "driver: r8169"
else
  echo "	Speed: 2500Mb/s"
  echo "	Duplex: Full"
  echo "	Link detected: yes"
fi
EOF
cat > "$MOCK_BIN/tc" <<'EOF'
#!/usr/bin/env bash
echo "qdisc fq 0: root refcnt 2 limit 10000p"
EOF
cat > "$MOCK_BIN/resolvectl" <<'EOF'
#!/usr/bin/env bash
echo "Link 2 (eth0): 1.1.1.1 1.0.0.1"
EOF
cat > "$MOCK_BIN/sysctl" <<'EOF'
#!/usr/bin/env bash
for k in "$@"; do
  case "$k" in
    net.core.default_qdisc) echo "net.core.default_qdisc = fq" ;;
    net.ipv4.tcp_congestion_control) echo "net.ipv4.tcp_congestion_control = bbr" ;;
    net.core.rmem_max) echo "net.core.rmem_max = 16777216" ;;
    net.core.wmem_max) echo "net.core.wmem_max = 16777216" ;;
    *) echo "$k = 1" ;;
  esac
done
EOF
cat > "$MOCK_BIN/lsusb" <<'EOF'
#!/usr/bin/env bash
echo "/:  Bus 02.Port 1: Dev 1, Class=root_hub, Driver=xhci_hcd/4p, 10000M"
echo "    |__ Port 2: Dev 2, If 0, Class=Vendor Specific Class, Driver=r8152, 5000M"
EOF
cat > "$MOCK_BIN/lspci" <<'EOF'
#!/usr/bin/env bash
echo "03:00.0 Ethernet controller: Intel Corporation Ethernet Controller I225-V"
EOF
cat > "$MOCK_BIN/systemctl" <<'EOF'
#!/usr/bin/env bash
if [[ "$*" == *"--failed"* ]]; then
  exit 0
fi
echo "systemd-resolved.service loaded active running Network Name Resolution"
EOF
cat > "$MOCK_BIN/free" <<'EOF'
#!/usr/bin/env bash
echo "               total        used        free      shared  buff/cache   available"
echo "Mem:            31Gi       6.2Gi        18Gi       256Mi       7.1Gi        24Gi"
echo "Swap:          4.0Gi          0B       4.0Gi"
EOF
cat > "$MOCK_BIN/nproc" <<'EOF'
#!/usr/bin/env bash
echo "16"
EOF
cat > "$MOCK_BIN/ps" <<'EOF'
#!/usr/bin/env bash
echo "  PID %CPU %MEM COMMAND"
echo " 1234 12.5  1.2 systemd"
EOF
cat > "$MOCK_BIN/journalctl" <<'EOF'
#!/usr/bin/env bash
echo "Dec 19 20:00:00 host kernel: sample error line"
EOF
chmod +x "$MOCK_BIN"/*

out=$(PATH="$MOCK_BIN:$PATH" TM_NET_OS=Linux "$NET" status --offline)
assert_contains "Linux net-fzf status shows Linux" "$out" "Network Health (Linux"
assert_contains "Linux net-fzf status parses eth0 & gateway" "$out" "10.0.0.42"
assert_contains "Linux net-fzf status shows ethtool speed & driver" "$out" "2500Mb/s"
assert_contains "Linux net-fzf status shows fq qdisc" "$out" "fq"
assert_contains "Linux net-fzf status shows wg0 tunnel" "$out" "wg0(UNKNOWN)"

out=$(PATH="$MOCK_BIN:$PATH" TM_NET_OS=Linux "$NET" tune status)
assert_contains "Linux net-fzf tune status shows bbr" "$out" "tcp_congestion_control = bbr"

out=$(PATH="$MOCK_BIN:$PATH" TM_SYS_OS=Linux "$SYS" summary)
assert_contains "Linux sys-fzf summary shows Linux" "$out" "Local System Health (Linux"
assert_contains "Linux sys-fzf summary shows 16 cores" "$out" "16 cores"
assert_contains "Linux sys-fzf summary shows systemd 0 failed" "$out" "systemd: 0 failed units"

out=$(PATH="$MOCK_BIN:$PATH" TM_SYS_OS=Linux "$SYS" usb)
assert_contains "Linux sys-fzf usb shows lsusb tree" "$out" "r8152, 5000M"
assert_contains "Linux sys-fzf usb shows lspci NIC" "$out" "Intel Corporation Ethernet Controller I225-V"

out=$(PATH="$MOCK_BIN:$PATH" TM_SYS_OS=Linux "$SYS" logs)
assert_contains "Linux sys-fzf logs shows journalctl" "$out" "sample error line"

echo ""
printf 'Summary: %d passed, %d failed\n' "$PASS" "$FAIL"
(( FAIL == 0 ))
