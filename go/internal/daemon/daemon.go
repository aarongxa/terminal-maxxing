package daemon

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"
	"time"

	"github.com/aarongxa/terminal-maxxing/go/internal/palette"
	"github.com/aarongxa/terminal-maxxing/go/internal/tmux"
)

const (
	claudeUsageURL = "https://api.anthropic.com/api/oauth/usage"
)

// Options configures daemon execution.
type Options struct {
	Once bool
}

// CacheBase returns $XDG_RUNTIME_DIR if present and a directory, else ~/.cache.
func CacheBase() string {
	if d := os.Getenv("XDG_RUNTIME_DIR"); d != "" {
		if st, err := os.Stat(d); err == nil && st.IsDir() {
			return d
		}
	}
	home, _ := os.UserHomeDir()
	return filepath.Join(home, ".cache")
}

// LockPath returns the singleton lockfile path for tm-core daemon.
func LockPath() string {
	return filepath.Join(CacheBase(), "tm-core", "daemon.lock")
}

// Status reports whether tm-core daemon is currently running and its PID.
func Status() (bool, string) {
	return tmux.IsLocked(LockPath())
}

// Run starts the background status-bar daemon (singleton per user/runtime dir).
func Run(opts Options) error {
	if !opts.Once {
		if !tmux.HasServer() {
			return nil
		}
	}

	lock, err := tmux.AcquireLock(LockPath())
	if err != nil {
		return err
	}
	if lock == nil {
		// Another tm-core daemon is already running.
		return nil
	}
	defer lock.Release()

	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	d := newRunner()
	if tmux.HasServer() {
		_ = tmux.BatchSetOptions(map[string]string{"@tm_core_running": "1"})
		defer func() {
			if tmux.HasServer() {
				_ = tmux.UnsetOptions("@tm_core_running")
			}
		}()
	}

	d.tick(ctx, true)
	if opts.Once {
		return nil
	}

	ticker := time.NewTicker(5 * time.Second)
	defer ticker.Stop()
	serverCheck := time.NewTicker(15 * time.Second)
	defer serverCheck.Stop()

	for {
		select {
		case <-ctx.Done():
			return nil
		case <-serverCheck.C:
			if !tmux.HasServer() {
				return nil
			}
		case <-ticker.C:
			d.tick(ctx, false)
		}
	}
}

type runner struct {
	home       string
	binDir     string
	cacheBase  string
	httpClient *http.Client
	pal        palette.Palette
	themeMtime time.Time

	lastClaude time.Time
	lastAlerts time.Time
	lastK8s    time.Time
	lastWatch  time.Time

	published map[string]string
}

func newRunner() *runner {
	home, _ := os.UserHomeDir()
	return &runner{
		home:       home,
		binDir:     filepath.Join(home, "bin"),
		cacheBase:  CacheBase(),
		httpClient: &http.Client{Timeout: 15 * time.Second},
		pal:        palette.Load(""),
		published:  make(map[string]string),
	}
}

func (r *runner) themeChanged() bool {
	p := filepath.Join(palette.ConfigDir(), "theme")
	st, err := os.Stat(p)
	if err != nil {
		return false
	}
	if !st.ModTime().Equal(r.themeMtime) {
		r.themeMtime = st.ModTime()
		r.pal = palette.Load("")
		return true
	}
	return false
}

func (r *runner) tick(ctx context.Context, force bool) {
	now := time.Now()
	themeReload := r.themeChanged()
	updates := map[string]string{}

	// 1. Claude usage (every 120s)
	claudeInt := envDuration("CLAUDE_USAGE_INTERVAL", 120*time.Second)
	if tmux.GetOption("@tm_claude_usage") == "off" {
		r.queueUpdate(updates, "@tm_claude_seg", "")
	} else if force || themeReload || now.Sub(r.lastClaude) >= claudeInt {
		r.lastClaude = now
		seg := r.refreshClaudeUsage(ctx, !themeReload || force)
		r.queueUpdate(updates, "@tm_claude_seg", seg)
	}

	// 2. Alerts (Zabbix + incident.io, every 60s)
	alertsInt := envDuration("ALERTS_INTERVAL", 60*time.Second)
	if tmux.GetOption("@tm_alerts") == "off" {
		r.queueUpdate(updates, "@tm_alerts_seg", "")
	} else if force || themeReload || now.Sub(r.lastAlerts) >= alertsInt {
		r.lastAlerts = now
		seg := r.refreshAlerts(ctx)
		r.queueUpdate(updates, "@tm_alerts_seg", seg)
	}

	// 3. K8s health (every 120s)
	k8sInt := envDuration("K8S_INTERVAL", 120*time.Second)
	if tmux.GetOption("@tm_k8s") == "off" {
		r.queueUpdate(updates, "@tm_k8s_seg", "")
	} else if force || now.Sub(r.lastK8s) >= k8sInt {
		r.lastK8s = now
		seg := r.refreshK8s(ctx)
		r.queueUpdate(updates, "@tm_k8s_seg", seg)
	}

	// 4. Watches (every 30s)
	watchInt := envDuration("WATCH_INTERVAL", 30*time.Second)
	if tmux.GetOption("@tm_watch") == "off" {
		r.queueUpdate(updates, "@tm_watch_seg", "")
	} else if force || now.Sub(r.lastWatch) >= watchInt {
		r.lastWatch = now
		seg := r.refreshWatches(ctx)
		r.queueUpdate(updates, "@tm_watch_seg", seg)
	}

	if len(updates) > 0 && tmux.HasServer() {
		if err := tmux.BatchSetOptions(updates); err == nil {
			for k, v := range updates {
				r.published[k] = v
			}
			tmux.RefreshStatus()
		}
	}
}

func (r *runner) queueUpdate(updates map[string]string, key, val string) {
	if prev, ok := r.published[key]; !ok || prev != val {
		updates[key] = val
	}
}

// ---- Claude usage (native Go HTTP + JSON) -----------------------------------

type claudeCreds struct {
	OAuth struct {
		AccessToken string `json:"accessToken"`
	} `json:"claudeAiOauth"`
}

type usageWindow struct {
	Utilization *float64 `json:"utilization"`
	ResetsAt    string   `json:"resets_at"`
}

type usageResp struct {
	FiveHour        *usageWindow `json:"five_hour"`
	SevenDay        *usageWindow `json:"seven_day"`
	SevenDayOpus    *usageWindow `json:"seven_day_opus"`
	SevenDaySonnet  *usageWindow `json:"seven_day_sonnet"`
	Limits          []struct {
		Kind    string   `json:"kind"`
		Percent *float64 `json:"percent"`
		Resets  string   `json:"resets_at"`
		Scope   struct {
			Model struct {
				DisplayName string `json:"display_name"`
			} `json:"model"`
		} `json:"scope"`
	} `json:"limits"`
}

func (r *runner) refreshClaudeUsage(ctx context.Context, fetch bool) string {
	credPath := os.Getenv("CLAUDE_CREDENTIALS")
	if credPath == "" {
		credPath = filepath.Join(r.home, ".claude", ".credentials.json")
	}
	credBytes, err := os.ReadFile(credPath)
	if err != nil {
		return ""
	}
	var creds claudeCreds
	if err := json.Unmarshal(credBytes, &creds); err != nil || creds.OAuth.AccessToken == "" {
		return ""
	}

	cacheDir := filepath.Join(r.cacheBase, "claude-usage")
	_ = os.MkdirAll(cacheDir, 0o700)
	usageFile := filepath.Join(cacheDir, "usage.json")
	errFile := filepath.Join(cacheDir, "err")
	segFile := filepath.Join(cacheDir, "segment")
	stampFile := filepath.Join(cacheDir, "stamp")

	stale := false
	if fetch {
		_ = os.WriteFile(stampFile, []byte(fmt.Sprintf("%d\n", time.Now().Unix())), 0o600)
		req, err := http.NewRequestWithContext(ctx, http.MethodGet, claudeUsageURL, nil)
		if err == nil {
			req.Header.Set("Authorization", "Bearer "+creds.OAuth.AccessToken)
			req.Header.Set("anthropic-beta", "oauth-2025-04-20")
			resp, err := r.httpClient.Do(req)
			if err != nil {
				_ = os.WriteFile(errFile, []byte("cannot reach api.anthropic.com\n"), 0o600)
				stale = true
			} else {
				body, _ := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
				_ = resp.Body.Close()
				var probe usageResp
				if resp.StatusCode >= 200 && resp.StatusCode < 300 && json.Unmarshal(body, &probe) == nil && probe.FiveHour != nil {
					_ = atomicWrite(usageFile, body)
					_ = os.Remove(errFile)
				} else {
					msg := fmt.Sprintf("HTTP %d\n", resp.StatusCode)
					if resp.StatusCode == 401 || resp.StatusCode == 403 {
						msg = fmt.Sprintf("login expired (HTTP %d) — start claude once to refresh it\n", resp.StatusCode)
					}
					_ = os.WriteFile(errFile, []byte(msg), 0o600)
					stale = true
				}
			}
		}
	} else {
		_, err := os.Stat(errFile)
		stale = err == nil
	}

	raw, err := os.ReadFile(usageFile)
	if err != nil {
		if stale {
			seg := fmt.Sprintf("#[fg=%s]✻ ?", r.pal.Comment)
			_ = atomicWrite(segFile, []byte(seg))
			return seg
		}
		return ""
	}
	seg := FormatClaudeUsage(raw, r.pal, stale, time.Now())
	_ = atomicWrite(segFile, []byte(seg))
	return seg
}

// FormatClaudeUsage renders the Claude plan usage tmux status segment from raw API JSON.
func FormatClaudeUsage(raw []byte, pal palette.Palette, stale bool, now time.Time) string {
	var u usageResp
	if err := json.Unmarshal(raw, &u); err != nil {
		return ""
	}
	type row struct {
		label string
		pct   int
		reset string
	}
	var rows []row
	add := func(label string, w *usageWindow) {
		if w != nil && w.Utilization != nil {
			rows = append(rows, row{label: label, pct: int(*w.Utilization), reset: w.ResetsAt})
		}
	}
	add("5h", u.FiveHour)
	add("wk", u.SevenDay)
	add("opus", u.SevenDayOpus)
	add("sonnet", u.SevenDaySonnet)
	for _, lim := range u.Limits {
		if lim.Kind == "weekly_scoped" && lim.Percent != nil && int(*lim.Percent) > 0 {
			name := strings.ToLower(lim.Scope.Model.DisplayName)
			if name == "" {
				name = "model"
			}
			rows = append(rows, row{label: name, pct: int(*lim.Percent), reset: lim.Resets})
		}
	}
	if len(rows) == 0 {
		return ""
	}
	var parts []string
	for _, rw := range rows {
		col := pal.Green
		if rw.pct >= 80 {
			col = pal.Red
		} else if rw.pct >= 50 {
			col = pal.Yellow
		}
		if stale {
			col = pal.Comment
		}
		part := fmt.Sprintf("#[fg=%s]%s #[fg=%s]%d%%", pal.Comment, rw.label, col, rw.pct)
		if rw.pct >= 80 {
			if dur := formatResetIn(rw.reset, now); dur != "" {
				part += fmt.Sprintf(" #[fg=%s]↻%s", pal.Comment, dur)
			}
		}
		parts = append(parts, part)
	}
	out := strings.Join(parts, fmt.Sprintf(" #[fg=%s]· ", pal.Comment))
	if stale {
		out += fmt.Sprintf(" #[fg=%s]?", pal.Comment)
	}
	return fmt.Sprintf("#[fg=%s]✻ %s", pal.Orange, out)
}

func formatResetIn(iso string, now time.Time) string {
	if iso == "" {
		return ""
	}
	t, err := time.Parse(time.RFC3339, iso)
	if err != nil {
		t, err = time.Parse(time.RFC3339Nano, iso)
		if err != nil {
			return ""
		}
	}
	sec := int(t.Sub(now).Seconds())
	if sec < 0 {
		sec = 0
	}
	if sec < 3600 {
		return fmt.Sprintf("%dm", sec/60)
	}
	if sec < 86400 {
		return fmt.Sprintf("%dh%dm", sec/3600, (sec%3600)/60)
	}
	return fmt.Sprintf("%dd%dh", sec/86400, (sec%86400)/3600)
}

// ---- Alerts, K8s, Watches (delegate heavy refresh only when configured) -----

func (r *runner) refreshAlerts(ctx context.Context) string {
	zbxCred := os.Getenv("ZABBIX_CREDENTIALS")
	if zbxCred == "" {
		zbxCred = filepath.Join(r.home, ".config", "zabbix-fzf", "credentials")
	}
	incCred := os.Getenv("INCIDENT_CREDENTIALS")
	if incCred == "" {
		incCred = filepath.Join(r.home, ".config", "incident-fzf", "credentials")
	}
	hasZbx := os.Getenv("ZABBIX_TOKEN") != "" || fileReadable(zbxCred)
	hasInc := os.Getenv("INCIDENT_API_KEY") != "" || fileReadable(incCred)
	if !hasZbx && !hasInc {
		return ""
	}
	script := filepath.Join(r.binDir, "alerts-status")
	if fileExecutable(script) {
		cctx, cancel := context.WithTimeout(ctx, 45*time.Second)
		defer cancel()
		_ = exec.CommandContext(cctx, script, "refresh").Run()
	}
	b, err := os.ReadFile(filepath.Join(r.cacheBase, "alerts-status", "segment"))
	if err != nil {
		return ""
	}
	return string(b)
}

func (r *runner) refreshK8s(ctx context.Context) string {
	cj := filepath.Join(r.home, ".claude.json")
	raw, err := os.ReadFile(cj)
	if err != nil || !strings.Contains(string(raw), `"k8s-metrics"`) {
		return ""
	}
	script := filepath.Join(r.binDir, "k8s-health")
	if fileExecutable(script) {
		cctx, cancel := context.WithTimeout(ctx, 45*time.Second)
		defer cancel()
		_ = exec.CommandContext(cctx, script, "refresh").Run()
	}
	dueBytes, err := os.ReadFile(filepath.Join(r.cacheBase, "k8s-health", "due"))
	if err != nil {
		return ""
	}
	now := time.Now().Unix()
	n := 0
	for _, line := range strings.Split(string(dueBytes), "\n") {
		if ts, err := strconv.ParseInt(strings.TrimSpace(line), 10, 64); err == nil && ts <= now {
			n++
		}
	}
	if n == 0 {
		return ""
	}
	return fmt.Sprintf("󱃾 k8s %d", n)
}

func (r *runner) refreshWatches(ctx context.Context) string {
	stateDir := os.Getenv("XDG_STATE_HOME")
	if stateDir == "" {
		stateDir = filepath.Join(r.home, ".local", "state")
	}
	listFile := filepath.Join(stateDir, "terminal-maxxing", "watch", "watches.tsv")
	st, err := os.Stat(listFile)
	if err != nil || st.Size() == 0 {
		return ""
	}
	script := filepath.Join(r.binDir, "tm-watch")
	if fileExecutable(script) {
		cctx, cancel := context.WithTimeout(ctx, 30*time.Second)
		defer cancel()
		_ = exec.CommandContext(cctx, script, "refresh").Run()
	}
	b, err := os.ReadFile(filepath.Join(r.cacheBase, "tm-watch", "pill"))
	if err != nil {
		return ""
	}
	return strings.TrimSpace(string(b))
}

func atomicWrite(path string, data []byte) error {
	tmp := path + ".tmp"
	if err := os.WriteFile(tmp, data, 0o600); err != nil {
		return err
	}
	return os.Rename(tmp, path)
}

func envDuration(key string, fallback time.Duration) time.Duration {
	if v := os.Getenv(key); v != "" {
		if n, err := strconv.Atoi(v); err == nil && n > 0 {
			return time.Duration(n) * time.Second
		}
	}
	return fallback
}

func fileReadable(p string) bool {
	f, err := os.Open(p)
	if err != nil {
		return false
	}
	_ = f.Close()
	return true
}

func fileExecutable(p string) bool {
	st, err := os.Stat(p)
	return err == nil && !st.IsDir() && (st.Mode()&0o111 != 0)
}
