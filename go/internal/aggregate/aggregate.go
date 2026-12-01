package aggregate

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/aarongxa/terminal-maxxing/go/internal/palette"
	"github.com/aarongxa/terminal-maxxing/go/internal/tmux"
)

// Event represents one timestamped item in a what-changed timeline.
type Event struct {
	Epoch  int64
	Source string
	Text   string
	Link   string
}

// WhatChangedOptions configures tm-core what-changed.
type WhatChangedOptions struct {
	Before string // e.g. "2h", "30m", "1d"
	After  string // e.g. "15m"
	At     string // epoch or RFC3339 or empty (now)
	Query  string
	Plain  bool
}

// BriefOptions configures tm-core brief.
type BriefOptions struct {
	Since string // e.g. "18h", "24h"
	Plain bool
}

// ParseDuration parses short human durations like 30m, 2h, 1d.
func ParseDuration(s string) (time.Duration, error) {
	s = strings.TrimSpace(s)
	if s == "" {
		return 0, fmt.Errorf("empty duration")
	}
	if strings.HasSuffix(s, "d") {
		n, err := strconv.Atoi(strings.TrimSuffix(s, "d"))
		if err != nil || n < 0 {
			return 0, fmt.Errorf("invalid duration %q", s)
		}
		return time.Duration(n) * 24 * time.Hour, nil
	}
	return time.ParseDuration(s)
}

// ParseMoment parses an epoch integer, RFC3339 timestamp, or empty (now).
func ParseMoment(s string, now time.Time) (time.Time, error) {
	s = strings.TrimSpace(s)
	if s == "" {
		return now, nil
	}
	if ep, err := strconv.ParseInt(s, 10, 64); err == nil && ep > 1_000_000_000 {
		return time.Unix(ep, 0), nil
	}
	for _, layout := range []string{time.RFC3339, "2006-01-02 15:04:05", "2006-01-02 15:04", "2006-01-02"} {
		if t, err := time.ParseInLocation(layout, s, time.Local); err == nil {
			return t, nil
		}
	}
	return time.Time{}, fmt.Errorf("cannot parse time %q (use epoch or RFC3339)", s)
}

// RunWhatChanged gathers events in parallel and prints a sorted UTC timeline.
func RunWhatChanged(opts WhatChangedOptions) int {
	now := time.Now()
	if opts.Before == "" {
		opts.Before = "2h"
	}
	if opts.After == "" {
		opts.After = "15m"
	}
	beforeDur, err := ParseDuration(opts.Before)
	if err != nil {
		fmt.Fprintf(os.Stderr, "tm-core what-changed: %v\n", err)
		return 2
	}
	afterDur, err := ParseDuration(opts.After)
	if err != nil {
		fmt.Fprintf(os.Stderr, "tm-core what-changed: %v\n", err)
		return 2
	}
	at, err := ParseMoment(opts.At, now)
	if err != nil {
		fmt.Fprintf(os.Stderr, "tm-core what-changed: %v\n", err)
		return 2
	}
	since := at.Add(-beforeDur)
	until := at.Add(afterDur)
	if until.After(now) {
		until = now
	}

	home, _ := os.UserHomeDir()
	binDir := filepath.Join(home, "bin")

	type srcResult struct {
		name   string
		events []Event
		active bool
	}
	gatherers := []struct {
		name string
		fn   func(context.Context) ([]Event, bool)
	}{
		{"git", func(ctx context.Context) ([]Event, bool) { return gitEvents(ctx, since, until) }},
		{"github", func(ctx context.Context) ([]Event, bool) { return githubEvents(ctx, since, until) }},
		{"cloudflare", func(ctx context.Context) ([]Event, bool) { return cloudflareEvents(ctx, home, since, until) }},
		{"jenkins", func(ctx context.Context) ([]Event, bool) { return scriptEvents(ctx, home, binDir, "jenkins", since, until, "") }},
		{"jira", func(ctx context.Context) ([]Event, bool) { return scriptEvents(ctx, home, binDir, "jira", since, until, opts.Query) }},
		{"zabbix", func(ctx context.Context) ([]Event, bool) { return scriptEvents(ctx, home, binDir, "zabbix", since, until, "") }},
		{"incident", func(ctx context.Context) ([]Event, bool) { return scriptEvents(ctx, home, binDir, "incident", since, until, "") }},
	}

	results := make([]srcResult, len(gatherers))
	var wg sync.WaitGroup
	for i, g := range gatherers {
		wg.Add(1)
		go func(idx int, name string, fn func(context.Context) ([]Event, bool)) {
			defer wg.Done()
			ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
			defer cancel()
			evs, active := fn(ctx)
			results[idx] = srcResult{name: name, events: evs, active: active}
		}(i, g.name, g.fn)
	}
	wg.Wait()

	var all []Event
	var summary []string
	for _, r := range results {
		if r.active {
			summary = append(summary, fmt.Sprintf("%s %d", r.name, len(r.events)))
			all = append(all, r.events...)
		}
	}
	sort.SliceStable(all, func(i, j int) bool { return all[i].Epoch < all[j].Epoch })

	qLower := strings.ToLower(strings.TrimSpace(opts.Query))
	pal := palette.Load("")
	useColor := !opts.Plain && isTTY(os.Stdout)
	col := func(hex, s string) string {
		if !useColor {
			return s
		}
		return palette.ANSI(hex) + s + "\x1b[0m"
	}

	fmt.Printf("# What changed %s–%s UTC (moment: %s UTC)\n",
		since.UTC().Format("2006-01-02 15:04"),
		until.UTC().Format("15:04"),
		at.UTC().Format("15:04"))
	fmt.Printf("# sources: %s\n", strings.Join(summary, " · "))

	atEpoch := at.Unix()
	marked := false
	for _, ev := range all {
		if qLower != "" && !strings.Contains(strings.ToLower(ev.Source+" "+ev.Text), qLower) {
			continue
		}
		if !marked && ev.Epoch > atEpoch {
			fmt.Printf("━━━━ %s UTC (%s local) ⚑ the moment ━━━━\n", at.UTC().Format("15:04"), at.Local().Format("15:04"))
			marked = true
		}
		ts := time.Unix(ev.Epoch, 0).UTC().Format("15:04")
		srcCol := pal.Cyan
		switch ev.Source {
		case "git":
			srcCol = pal.Green
		case "github":
			srcCol = pal.Purple
		case "cloudflare":
			srcCol = pal.Orange
		case "zabbix", "incident":
			srcCol = pal.Red
		}
		fmt.Printf("%s %s %s\n", col(pal.Comment, ts), col(srcCol, fmt.Sprintf("%-10s", ev.Source)), ev.Text)
	}
	if !marked {
		fmt.Printf("━━━━ %s UTC (%s local) ⚑ the moment ━━━━\n", at.UTC().Format("15:04"), at.Local().Format("15:04"))
	}
	return 0
}

// RunBrief prints a grouped parallel status summary (Git, GitHub, Cloudflare, AI agents, shift notes).
func RunBrief(opts BriefOptions) int {
	now := time.Now()
	sinceDur := 18 * time.Hour
	if opts.Since != "" {
		if d, err := ParseDuration(opts.Since); err == nil {
			sinceDur = d
		}
	}
	since := now.Add(-sinceDur)
	home, _ := os.UserHomeDir()

	type section struct {
		title string
		lines []string
	}
	jobs := []struct {
		title string
		fn    func(context.Context) []string
	}{
		{"AI Agents (tmux)", func(ctx context.Context) []string { return briefAgents(ctx) }},
		{"Cloudflare", func(ctx context.Context) []string { return briefCloudflare(ctx, home) }},
		{"Git & GitHub", func(ctx context.Context) []string { return briefGitHub(ctx, since, now) }},
		{"Shift Notes", func(ctx context.Context) []string { return briefShiftNotes(home) }},
	}

	secs := make([]section, len(jobs))
	var wg sync.WaitGroup
	for i, j := range jobs {
		wg.Add(1)
		go func(idx int, title string, fn func(context.Context) []string) {
			defer wg.Done()
			ctx, cancel := context.WithTimeout(context.Background(), 12*time.Second)
			defer cancel()
			secs[idx] = section{title: title, lines: fn(ctx)}
		}(i, j.title, j.fn)
	}
	wg.Wait()

	pal := palette.Load("")
	useColor := !opts.Plain && isTTY(os.Stdout)
	bold := ""
	dim := ""
	off := ""
	if useColor {
		bold = "\x1b[1m"
		dim = palette.ANSI(pal.Comment)
		off = "\x1b[0m"
	}

	fmt.Printf("# Brief — since %s (%s UTC) → %s\n",
		since.Local().Format("Mon 15:04"), since.UTC().Format("15:04"), now.Local().Format("15:04"))
	for _, s := range secs {
		fmt.Printf("\n%s%s%s %s(%d)%s\n", bold, s.title, off, dim, len(s.lines), off)
		if len(s.lines) == 0 {
			fmt.Printf("  %snothing%s\n", dim, off)
			continue
		}
		for _, l := range s.lines {
			fmt.Printf("  %s\n", l)
		}
	}
	return 0
}

// ---- Individual fast sources ------------------------------------------------

func gitEvents(ctx context.Context, since, until time.Time) ([]Event, bool) {
	cwd, err := os.Getwd()
	if err != nil {
		return nil, false
	}
	rootBytes, err := exec.CommandContext(ctx, "git", "-C", cwd, "rev-parse", "--show-toplevel").Output()
	if err != nil {
		return nil, false
	}
	root := strings.TrimSpace(string(rootBytes))
	repoName := filepath.Base(root)
	out, err := exec.CommandContext(ctx, "git", "-C", root, "log",
		"--since="+strconv.FormatInt(since.Unix(), 10),
		"--until="+strconv.FormatInt(until.Unix(), 10),
		"--format=%ct\t%h\t%an\t%s", "-n", "40",
	).Output()
	if err != nil {
		return nil, true
	}
	var evs []Event
	for _, line := range strings.Split(strings.TrimSpace(string(out)), "\n") {
		if line == "" {
			continue
		}
		parts := strings.SplitN(line, "\t", 4)
		if len(parts) < 4 {
			continue
		}
		ep, err := strconv.ParseInt(parts[0], 10, 64)
		if err != nil {
			continue
		}
		evs = append(evs, Event{
			Epoch:  ep,
			Source: "git",
			Text:   fmt.Sprintf("%s %s (%s): %s", repoName, parts[1], parts[2], parts[3]),
		})
	}
	return evs, true
}

func githubEvents(ctx context.Context, since, until time.Time) ([]Event, bool) {
	if _, err := exec.LookPath("gh"); err != nil {
		return nil, false
	}
	cwd, _ := os.Getwd()
	if exec.CommandContext(ctx, "git", "-C", cwd, "rev-parse", "--is-inside-work-tree").Run() != nil {
		return nil, false
	}
	raw, err := exec.CommandContext(ctx, "gh", "run", "list", "--limit", "15",
		"--json", "displayTitle,status,conclusion,createdAt,url,headBranch").Output()
	if err != nil {
		return nil, false
	}
	var runs []struct {
		Title      string `json:"displayTitle"`
		Status     string `json:"status"`
		Conclusion string `json:"conclusion"`
		CreatedAt  string `json:"createdAt"`
		URL        string `json:"url"`
		Branch     string `json:"headBranch"`
	}
	if json.Unmarshal(raw, &runs) != nil {
		return nil, true
	}
	var evs []Event
	for _, r := range runs {
		t, err := time.Parse(time.RFC3339, r.CreatedAt)
		if err != nil || t.Before(since) || t.After(until) {
			continue
		}
		st := r.Conclusion
		if st == "" {
			st = r.Status
		}
		evs = append(evs, Event{
			Epoch:  t.Unix(),
			Source: "github",
			Text:   fmt.Sprintf("Actions [%s] (%s): %s", st, r.Branch, r.Title),
			Link:   r.URL,
		})
	}
	return evs, true
}

func cloudflareCreds(home string) (tok, acct string) {
	credFile := os.Getenv("CLOUDFLARE_CREDENTIALS")
	if credFile == "" {
		credFile = filepath.Join(home, ".config", "cloudflare-fzf", "credentials")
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

func cfFetch(ctx context.Context, tok, path string) ([]byte, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, "https://api.cloudflare.com/client/v4"+path, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("Authorization", "Bearer "+tok)
	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return nil, fmt.Errorf("HTTP %d", resp.StatusCode)
	}
	return io.ReadAll(io.LimitReader(resp.Body, 2<<20))
}

func cfResolveAccount(ctx context.Context, tok, acct string) string {
	if acct != "" {
		return acct
	}
	body, err := cfFetch(ctx, tok, "/accounts?per_page=1")
	if err != nil {
		return ""
	}
	var resp struct {
		Result []struct {
			ID string `json:"id"`
		} `json:"result"`
	}
	if json.Unmarshal(body, &resp) == nil && len(resp.Result) > 0 {
		return resp.Result[0].ID
	}
	return ""
}

func cloudflareEvents(ctx context.Context, home string, since, until time.Time) ([]Event, bool) {
	tok, acct := cloudflareCreds(home)
	if tok == "" {
		return nil, false
	}
	acct = cfResolveAccount(ctx, tok, acct)
	if acct == "" {
		return nil, true
	}
	body, err := cfFetch(ctx, tok, "/accounts/"+acct+"/pages/projects")
	if err != nil {
		return nil, true
	}
	var resp struct {
		Result []struct {
			Name   string `json:"name"`
			Latest struct {
				CreatedOn string `json:"created_on"`
				URL       string `json:"url"`
				Stage     struct {
					Status string `json:"status"`
				} `json:"latest_stage"`
			} `json:"latest_deployment"`
		} `json:"result"`
	}
	if json.Unmarshal(body, &resp) != nil {
		return nil, true
	}
	var evs []Event
	for _, p := range resp.Result {
		if p.Latest.CreatedOn == "" {
			continue
		}
		t, err := time.Parse(time.RFC3339, p.Latest.CreatedOn)
		if err != nil {
			t, err = time.Parse(time.RFC3339Nano, p.Latest.CreatedOn)
			if err != nil {
				continue
			}
		}
		if t.Before(since) || t.After(until) {
			continue
		}
		evs = append(evs, Event{
			Epoch:  t.Unix(),
			Source: "cloudflare",
			Text:   fmt.Sprintf("Pages %s deploy [%s]", p.Name, p.Latest.Stage.Status),
			Link:   p.Latest.URL,
		})
	}
	return evs, true
}

func scriptEvents(ctx context.Context, home, binDir, name string, since, until time.Time, query string) ([]Event, bool) {
	credFile := filepath.Join(home, ".config", name+"-fzf", "credentials")
	if _, err := os.Stat(credFile); err != nil {
		return nil, false
	}
	script := filepath.Join(binDir, name+"-fzf")
	args := []string{"_events", strconv.FormatInt(since.Unix(), 10), strconv.FormatInt(until.Unix(), 10)}
	if query != "" && name == "jira" {
		args = append(args, query)
	}
	raw, err := exec.CommandContext(ctx, script, args...).Output()
	if err != nil {
		return nil, true
	}
	var evs []Event
	for _, line := range strings.Split(strings.TrimSpace(string(raw)), "\n") {
		parts := strings.SplitN(line, "\t", 4)
		if len(parts) < 3 {
			continue
		}
		ep, err := strconv.ParseInt(parts[0], 10, 64)
		if err != nil {
			continue
		}
		link := ""
		if len(parts) == 4 {
			link = parts[3]
		}
		evs = append(evs, Event{Epoch: ep, Source: parts[1], Text: parts[2], Link: link})
	}
	return evs, true
}

func briefAgents(ctx context.Context) []string {
	if !tmux.HasServer() {
		return nil
	}
	raw, err := exec.CommandContext(ctx, "tmux", "list-panes", "-a", "-F",
		"#{session_name}:#{window_index}\t#{pane_current_command}\t#{@keeptabs_state}\t#{pane_current_path}").Output()
	if err != nil {
		return nil
	}
	var out []string
	for _, line := range strings.Split(strings.TrimSpace(string(raw)), "\n") {
		parts := strings.Split(line, "\t")
		if len(parts) < 4 {
			continue
		}
		cmd := parts[1]
		if cmd != "claude" && cmd != "agy" && cmd != "gemini" && cmd != "codex" {
			continue
		}
		st := parts[2]
		if st == "" {
			st = "idle"
		}
		out = append(out, fmt.Sprintf("%-8s %-9s %s  (%s)", cmd, "["+st+"]", parts[0], parts[3]))
	}
	return out
}

func briefCloudflare(ctx context.Context, home string) []string {
	tok, acct := cloudflareCreds(home)
	if tok == "" {
		return nil
	}
	acct = cfResolveAccount(ctx, tok, acct)
	var out []string
	if acct != "" {
		if body, err := cfFetch(ctx, tok, "/accounts/"+acct+"/cfd_tunnel?is_deleted=false&per_page=100"); err == nil {
			var tResp struct {
				Result []struct {
					Name   string `json:"name"`
					Status string `json:"status"`
				} `json:"result"`
			}
			if json.Unmarshal(body, &tResp) == nil && len(tResp.Result) > 0 {
				healthy := 0
				for _, t := range tResp.Result {
					if t.Status == "healthy" {
						healthy++
					} else {
						out = append(out, fmt.Sprintf("tunnel %s: %s", t.Name, t.Status))
					}
				}
				out = append([]string{fmt.Sprintf("tunnels: %d/%d healthy", healthy, len(tResp.Result))}, out...)
			}
		}
		if body, err := cfFetch(ctx, tok, "/accounts/"+acct+"/pages/projects"); err == nil {
			var pResp struct {
				Result []struct {
					Name   string `json:"name"`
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
						out = append(out, fmt.Sprintf("Pages %s: latest deploy FAILED", p.Name))
					}
				}
			}
		}
	}
	if body, err := cfFetch(ctx, tok, "/zones?per_page=50"); err == nil {
		var zResp struct {
			Result []struct {
				Name   string `json:"name"`
				Status string `json:"status"`
			} `json:"result"`
		}
		if json.Unmarshal(body, &zResp) == nil && len(zResp.Result) > 0 {
			out = append(out, fmt.Sprintf("zones: %d active", len(zResp.Result)))
		}
	}
	return out
}

func briefGitHub(ctx context.Context, since, now time.Time) []string {
	var out []string
	if evs, ok := gitEvents(ctx, since, now); ok && len(evs) > 0 {
		out = append(out, fmt.Sprintf("recent local commits: %d (latest: %s)", len(evs), evs[0].Text))
	}
	if evs, ok := githubEvents(ctx, since, now); ok {
		for _, e := range evs {
			out = append(out, e.Text)
		}
	}
	return out
}

func briefShiftNotes(home string) []string {
	matches, _ := filepath.Glob(filepath.Join(home, "shift-notes", "*.md"))
	if len(matches) == 0 {
		return nil
	}
	sort.Strings(matches)
	latest := matches[len(matches)-1]
	raw, err := os.ReadFile(latest)
	if err != nil {
		return nil
	}
	out := []string{"latest note: " + latest}
	inOpen := false
	for _, line := range strings.Split(string(raw), "\n") {
		if strings.HasPrefix(line, "#") {
			lo := strings.ToLower(line)
			inOpen = strings.Contains(lo, "open") || strings.Contains(lo, "watch") || strings.Contains(lo, "next")
			continue
		}
		trimmed := strings.TrimSpace(line)
		if inOpen && (strings.HasPrefix(trimmed, "- ") || strings.HasPrefix(trimmed, "* ")) {
			out = append(out, "open: "+strings.TrimSpace(trimmed[2:]))
			if len(out) >= 9 {
				break
			}
		}
	}
	return out
}

func isTTY(f *os.File) bool {
	st, err := f.Stat()
	return err == nil && (st.Mode()&os.ModeCharDevice) != 0
}
