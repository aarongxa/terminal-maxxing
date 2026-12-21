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
	Once        bool
	RefreshBrew bool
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
	if opts.RefreshBrew {
		ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
		defer cancel()
		d := newRunner()
		seg := d.refreshBrew(ctx, false)
		if tmux.HasServer() {
			if tmux.GetOption("@tm_brew") == "off" {
				seg = ""
			}
			_ = tmux.BatchSetOptions(map[string]string{"@tm_brew_seg": seg})
			tmux.RefreshStatus()
		}
		return nil
	}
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
	lastCF     time.Time
	lastBrew   time.Time
	lastSnap   time.Time
	cfAcctID   string
	brewSeen   map[string]struct{}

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
		lastSnap:   time.Now(), // never overwrite pre-reboot snapshot on initial startup tick
		brewSeen:   make(map[string]struct{}),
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

	// 5. Cloudflare status pill (every 120s, native Go HTTP)
	cfInt := envDuration("CF_INTERVAL", 120*time.Second)
	if tmux.GetOption("@tm_cf") == "off" {
		r.queueUpdate(updates, "@tm_cf_seg", "")
	} else if force || themeReload || now.Sub(r.lastCF) >= cfInt {
		r.lastCF = now
		seg := r.refreshCloudflare(ctx)
		r.queueUpdate(updates, "@tm_cf_seg", seg)
	}

	// 6. Homebrew outdated monitor (every 30m; refreshes brew metadata every 4h)
	brewInt := envDuration("BREW_INTERVAL", 1800*time.Second)
	if tmux.GetOption("@tm_brew") == "off" {
		r.queueUpdate(updates, "@tm_brew_seg", "")
	} else if force || themeReload || now.Sub(r.lastBrew) >= brewInt {
		r.lastBrew = now
		seg := r.refreshBrew(ctx, !force && !themeReload)
		r.queueUpdate(updates, "@tm_brew_seg", seg)
	}

	// 7. Automatic tmux workspace snapshot (every 10m; toggle via @tm_autosave)
	snapInt := envDuration("SNAPSHOT_INTERVAL", 600*time.Second)
	if !force && tmux.GetOption("@tm_autosave") != "off" && now.Sub(r.lastSnap) >= snapInt {
		r.lastSnap = now
		r.runAutoSnapshot(ctx)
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

func (r *runner) runAutoSnapshot(ctx context.Context) {
	script := filepath.Join(r.binDir, "tm-snapshot")
	if _, err := os.Stat(script); err != nil {
		return
	}
	sctx, cancel := context.WithTimeout(ctx, 15*time.Second)
	defer cancel()
	_ = exec.CommandContext(sctx, script, "auto").Run()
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

// ---- Cloudflare status pill (native Go HTTP) --------------------------------

// FormatCloudflarePill renders the @tm_cf_seg status pill from tunnel/pages/zone counts.
func FormatCloudflarePill(tunnelsHealthy, tunnelsTotal, pagesFailed, zonesTotal int, pal palette.Palette) string {
	if pagesFailed > 0 {
		return fmt.Sprintf("#[fg=%s]☁ %d fail", pal.Red, pagesFailed)
	}
	if tunnelsTotal > 0 {
		col := pal.Green
		if tunnelsHealthy == 0 {
			col = pal.Red
		} else if tunnelsHealthy < tunnelsTotal {
			col = pal.Yellow
		}
		return fmt.Sprintf("#[fg=%s]☁ %d/%d", col, tunnelsHealthy, tunnelsTotal)
	}
	if zonesTotal > 0 {
		return fmt.Sprintf("#[fg=%s]☁ %dz", pal.Cyan, zonesTotal)
	}
	return ""
}

func (r *runner) readCloudflareCreds() (tok, acct string) {
	credFile := os.Getenv("CLOUDFLARE_CREDENTIALS")
	if credFile == "" {
		credFile = filepath.Join(r.home, ".config", "cloudflare-fzf", "credentials")
	}
	tok = os.Getenv("CLOUDFLARE_API_TOKEN")
	if tok == "" {
		tok = os.Getenv("CF_API_TOKEN")
	}
	acct = os.Getenv("CLOUDFLARE_ACCOUNT_ID")
	if acct == "" {
		acct = os.Getenv("CF_ACCOUNT_ID")
	}
	if raw, err := os.ReadFile(credFile); err == nil {
		for _, line := range strings.Split(string(raw), "\n") {
			line = strings.TrimSpace(strings.TrimSuffix(line, "\r"))
			if line == "" || strings.HasPrefix(line, "#") {
				continue
			}
			k, v, ok := strings.Cut(line, "=")
			if !ok {
				continue
			}
			v = strings.Trim(strings.TrimSpace(v), `"`)
			switch strings.TrimSpace(k) {
			case "CLOUDFLARE_API_TOKEN", "CF_API_TOKEN":
				if tok == "" {
					tok = v
				}
			case "CLOUDFLARE_ACCOUNT_ID", "CF_ACCOUNT_ID":
				if acct == "" {
					acct = v
				}
			}
		}
	}
	return tok, acct
}

func (r *runner) cfGet(ctx context.Context, tok, path string) ([]byte, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, "https://api.cloudflare.com/client/v4"+path, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("Authorization", "Bearer "+tok)
	resp, err := r.httpClient.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return nil, fmt.Errorf("HTTP %d", resp.StatusCode)
	}
	return io.ReadAll(io.LimitReader(resp.Body, 1<<20))
}

func (r *runner) refreshCloudflare(ctx context.Context) string {
	tok, acct := r.readCloudflareCreds()
	if tok == "" || strings.Contains(tok, ":") {
		return ""
	}
	cctx, cancel := context.WithTimeout(ctx, 10*time.Second)
	defer cancel()

	if acct == "" {
		acct = r.cfAcctID
	}
	if acct == "" {
		if body, err := r.cfGet(cctx, tok, "/accounts?per_page=1"); err == nil {
			var aResp struct {
				Result []struct {
					ID string `json:"id"`
				} `json:"result"`
			}
			if json.Unmarshal(body, &aResp) == nil && len(aResp.Result) > 0 {
				acct = aResp.Result[0].ID
				r.cfAcctID = acct
			}
		}
	}

	healthy, total, failedPages, zones := 0, 0, 0, 0
	if acct != "" {
		if body, err := r.cfGet(cctx, tok, "/accounts/"+acct+"/cfd_tunnel?is_deleted=false&per_page=100"); err == nil {
			var tResp struct {
				Result []struct {
					Status string `json:"status"`
				} `json:"result"`
			}
			if json.Unmarshal(body, &tResp) == nil {
				total = len(tResp.Result)
				for _, t := range tResp.Result {
					if t.Status == "healthy" {
						healthy++
					}
				}
			}
		}
		if body, err := r.cfGet(cctx, tok, "/accounts/"+acct+"/pages/projects"); err == nil {
			var pResp struct {
				Result []struct {
					Latest struct {
						Stage struct {
							Status string `json:"status"`
						} `json:"latest_stage"`
					} `json:"latest_deployment"`
				} `json:"result"`
			}
			if json.Unmarshal(body, &pResp) == nil {
				for _, p := range pResp.Result {
					if p.Latest.Stage.Status == "failure" {
						failedPages++
					}
				}
			}
		}
	}
	if total == 0 && failedPages == 0 {
		if body, err := r.cfGet(cctx, tok, "/zones?per_page=50"); err == nil {
			var zResp struct {
				Result []struct {
					ID string `json:"id"`
				} `json:"result"`
			}
			if json.Unmarshal(body, &zResp) == nil {
				zones = len(zResp.Result)
			}
		}
	}
	return FormatCloudflarePill(healthy, total, failedPages, zones, r.pal)
}

// ---- Homebrew outdated monitor ----------------------------------------------

// FormatBrewPill renders the @tm_brew_seg pill (empty when 0 outdated).
func FormatBrewPill(count int, pal palette.Palette) string {
	if count <= 0 {
		return ""
	}
	col := pal.Yellow
	if count >= 10 {
		col = pal.Orange
	}
	return fmt.Sprintf("#[fg=%s]🍺 %d", col, count)
}

func (r *runner) refreshBrew(ctx context.Context, allowNotify bool) string {
	brewBin, err := exec.LookPath("brew")
	if err != nil {
		return ""
	}
	cacheDir := filepath.Join(r.cacheBase, "tm-core")
	_ = os.MkdirAll(cacheDir, 0o700)
	updateStamp := filepath.Join(cacheDir, "brew-update.stamp")
	outdatedFile := filepath.Join(cacheDir, "brew-outdated.txt")

	// Refresh Homebrew index at most once every 4 hours (configurable via BREW_UPDATE_INTERVAL)
	updInt := envDuration("BREW_UPDATE_INTERVAL", 4*time.Hour)
	needUpdate := true
	if st, err := os.Stat(updateStamp); err == nil && time.Since(st.ModTime()) < updInt {
		needUpdate = false
	}
	if needUpdate {
		uctx, ucancel := context.WithTimeout(ctx, 45*time.Second)
		_ = exec.CommandContext(uctx, brewBin, "update", "--quiet").Run()
		ucancel()
		_ = os.WriteFile(updateStamp, []byte(fmt.Sprintf("%d\n", time.Now().Unix())), 0o600)
	}

	args := []string{"outdated", "--quiet"}
	if os.Getenv("BREW_GREEDY") == "1" {
		args = append(args, "--greedy")
	}
	octx, ocancel := context.WithTimeout(ctx, 20*time.Second)
	defer ocancel()
	raw, err := exec.CommandContext(octx, brewBin, args...).Output()
	if err != nil {
		return ""
	}
	var pkgs []string
	for _, line := range strings.Split(strings.TrimSpace(string(raw)), "\n") {
		line = strings.TrimSpace(line)
		if line != "" {
			pkgs = append(pkgs, line)
		}
	}
	_ = atomicWrite(outdatedFile, []byte(strings.Join(pkgs, "\n")+"\n"))

	// Notify in tmux when newly outdated packages appear
	var newlyOutdated []string
	for _, p := range pkgs {
		if _, ok := r.brewSeen[p]; !ok {
			newlyOutdated = append(newlyOutdated, p)
		}
	}
	r.brewSeen = make(map[string]struct{}, len(pkgs))
	for _, p := range pkgs {
		r.brewSeen[p] = struct{}{}
	}
	if allowNotify && len(newlyOutdated) > 0 && tmux.HasServer() {
		shown := newlyOutdated
		more := ""
		if len(shown) > 4 {
			more = fmt.Sprintf(" +%d more", len(shown)-4)
			shown = shown[:4]
		}
		msg := fmt.Sprintf("🍺 %d Homebrew update(s): %s%s (prefix B or tm-update)", len(pkgs), strings.Join(shown, ", "), more)
		_ = exec.Command("tmux", "display-message", "-d", "5000", msg).Run()
	}

	return FormatBrewPill(len(pkgs), r.pal)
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
