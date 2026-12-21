package doctor

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"syscall"
	"time"

	"github.com/aarongxa/terminal-maxxing/go/internal/daemon"
	"github.com/aarongxa/terminal-maxxing/go/internal/palette"
	"github.com/aarongxa/terminal-maxxing/go/internal/tmux"
)

// Options controls tm-core doctor execution.
type Options struct {
	Quiet   bool
	Offline bool
}

type level string

const (
	lvlOK   level = "ok"
	lvlWarn level = "warn"
	lvlBad  level = "bad"
	lvlInfo level = "info"
)

type result struct {
	mark   level
	name   string
	detail string
	fix    string
}

type section struct {
	key     string
	title   string
	results []result
}

// Run executes all doctor checks in parallel and prints the report.
// Returns exit code: 0 = all fine, 1 = warnings, 2 = something broken.
func Run(opts Options) int {
	start := time.Now()
	home, _ := os.UserHomeDir()
	repo := os.Getenv("TM_REPO")
	if repo == "" {
		repo = filepath.Join(home, "terminal-maxxing")
	}
	binDir := filepath.Join(home, "bin")

	checks := []struct {
		key   string
		title string
		fn    func() []result
	}{
		{"programs", "Programs", func() []result { return chkPrograms() }},
		{"files", "Files and keys", func() []result { return chkFiles(home) }},
		{"tmux", "tmux", func() []result { return chkTmux(home) }},
		{"repo", "terminal-maxxing repo", func() []result { return chkRepo(home, repo, binDir) }},
	}
	if !opts.Offline {
		checks = []struct {
			key   string
			title string
			fn    func() []result
		}{
			{"programs", "Programs", func() []result { return chkPrograms() }},
			{"logins", "Logins", func() []result { return chkLogins(home, binDir) }},
			{"services", "MCP services (Claude's and the pickers' data)", func() []result { return chkServices(home, binDir) }},
			{"aws", "AWS", func() []result { return chkAWS(home) }},
			{"files", "Files and keys", func() []result { return chkFiles(home) }},
			{"tmux", "tmux", func() []result { return chkTmux(home) }},
			{"repo", "terminal-maxxing repo", func() []result { return chkRepo(home, repo, binDir) }},
		}
	}

	sections := make([]section, len(checks))
	var wg sync.WaitGroup
	for i, c := range checks {
		wg.Add(1)
		go func(idx int, key, title string, fn func() []result) {
			defer wg.Done()
			sections[idx] = section{key: key, title: title, results: fn()}
		}(i, c.key, c.title, c.fn)
	}
	wg.Wait()

	pal := palette.Load("")
	tty := isTTY(os.Stdout)
	cRed, cYel, cGrn, cDim, cCyn, cBold, cOff := "", "", "", "", "", "", ""
	if tty {
		cRed = palette.ANSI(pal.Red)
		cYel = palette.ANSI(pal.Yellow)
		cGrn = palette.ANSI(pal.Green)
		cDim = palette.ANSI(pal.Comment)
		cCyn = palette.ANSI(pal.Cyan)
		cBold = "\x1b[1m"
		cOff = "\x1b[0m"
	}

	worst := 0
	for _, s := range sections {
		if len(s.results) == 0 {
			continue
		}
		if !opts.Quiet {
			fmt.Printf("%s%s%s\n", cBold, s.title, cOff)
		}
		for _, r := range s.results {
			var ic string
			switch r.mark {
			case lvlOK:
				ic = cGrn + "✔" + cOff
			case lvlWarn:
				ic = cYel + "⚠" + cOff
				if worst < 1 {
					worst = 1
				}
			case lvlBad:
				ic = cRed + "✖" + cOff
				worst = 2
			default:
				ic = cCyn + "ℹ" + cOff
			}
			if opts.Quiet {
				if r.mark == lvlWarn || r.mark == lvlBad {
					suffix := ""
					if r.fix != "" {
						suffix = " → " + r.fix
					}
					fmt.Printf("%s %s: %s%s\n", ic, r.name, r.detail, suffix)
				}
			} else {
				if len(r.name) > 22 {
					fmt.Printf("  %s %s\n  %25s %s\n", ic, r.name, "", r.detail)
				} else {
					fmt.Printf("  %s %-22s %s\n", ic, r.name, r.detail)
				}
				if r.fix != "" && r.mark != lvlOK {
					fmt.Printf("    %s→ %s%s\n", cDim, r.fix, cOff)
				}
			}
		}
	}

	if !opts.Quiet {
		el := time.Since(start).Seconds()
		switch worst {
		case 0:
			fmt.Printf("\n%sAll fine%s  %s(%.1f s)%s\n", cGrn, cOff, cDim, el, cOff)
		case 1:
			fmt.Printf("\n%sSome things need attention%s  %s(%.1f s)%s\n", cYel, cOff, cDim, el, cOff)
		case 2:
			fmt.Printf("\n%sSomething is broken: see ✖ above%s  %s(%.1f s)%s\n", cRed, cOff, cDim, el, cOff)
		}
	}
	return worst
}

func chkPrograms() []result {
	var out []result
	pkgHint := "sudo apt install"
	if runtime.GOOS == "darwin" {
		pkgHint = "brew install"
	}
	required := []string{"fzf", "jq", "curl", "tmux", "git", "ssh", "awk", "perl", "python3"}
	for _, c := range required {
		if _, err := exec.LookPath(c); err != nil {
			out = append(out, result{lvlBad, c, "not installed (needed)", pkgHint + " " + c})
		}
	}

	if v := cmdLine("fzf", "--version"); v != "" {
		ver := strings.Fields(v)[0]
		if VerGE(ver, "0.48") {
			out = append(out, result{lvlOK, "fzf", ver, ""})
		} else {
			out = append(out, result{lvlBad, "fzf", ver + " is too old (needs 0.48+)", "install a newer fzf from github.com/junegunn/fzf"})
		}
	}
	if v := cmdLine("tmux", "-V"); v != "" {
		f := strings.Fields(v)
		if len(f) >= 2 {
			ver := f[1]
			clean := strings.TrimRight(ver, "abcdefghijklmnopqrstuvwxyz")
			if VerGE(clean, "3.4") {
				out = append(out, result{lvlOK, "tmux", ver, ""})
			} else {
				out = append(out, result{lvlWarn, "tmux", ver + " (3.4+ for clickable links and popups)", ""})
			}
		}
	}
	if bp, err := exec.LookPath("bash"); err == nil {
		if v := cmdLine(bp, "-c", `echo "${BASH_VERSION%%(*}"`); v != "" {
			if VerGE(v, "5") {
				out = append(out, result{lvlOK, "bash", v, ""})
			} else {
				out = append(out, result{lvlBad, "bash", v + " (needs 5+)", pkgHint + " bash"})
			}
		}
	}
	if jp, err := exec.LookPath("jq"); err == nil {
		if v := strings.TrimPrefix(cmdLine(jp, "--version"), "jq-"); v != "" {
			if VerGE(v, "1.7") {
				out = append(out, result{lvlOK, "jq", fmt.Sprintf("%s (%s)", v, jp), ""})
			} else {
				out = append(out, result{lvlWarn, "jq", v + " starts ~10× slower than 1.7+", "install jq 1.7+ in ~/.local/bin"})
			}
		}
	}
	if p, err := exec.LookPath("tm-core"); err == nil {
		out = append(out, result{lvlOK, "tm-core", p, ""})
	}

	var missing []string
	for _, c := range []string{"bat", "fd", "delta", "starship", "zoxide", "atuin", "aws", "kubectl", "nvim", "lazygit", "k9s", "gh", "docker", "btop", "macmon", "mtr", "agy", "gemini", "claude", "codex", "ollama", "cf", "wrangler", "cloudflared"} {
		if _, err := exec.LookPath(c); err != nil {
			missing = append(missing, c)
		}
	}
	if len(missing) > 0 {
		out = append(out, result{lvlInfo, "optional", "not installed: " + strings.Join(missing, " "), ""})
	}
	return out
}

func chkLogins(home, binDir string) []result {
	tools := []string{"jira", "confluence", "jenkins", "zabbix", "incident"}
	res := make([][]result, len(tools)+6)
	var wg sync.WaitGroup

	for i, t := range tools {
		wg.Add(1)
		go func(idx int, name string) {
			defer wg.Done()
			script := filepath.Join(binDir, name+"-fzf")
			ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
			defer cancel()
			out, err := exec.CommandContext(ctx, script, "_check").CombinedOutput()
			line := lastNonEmptyLine(string(out))
			line = strings.TrimPrefix(line, name+"-fzf: ")
			if err == nil {
				res[idx] = []result{{lvlOK, name, line, ""}}
				return
			}
			if ctx.Err() == context.DeadlineExceeded {
				res[idx] = []result{{lvlBad, name, "no answer in 20 s", "on the VPN? try: " + name + "-fzf"}}
				return
			}
			lower := strings.ToLower(line)
			switch {
			case strings.Contains(lower, "credentials") || strings.Contains(lower, "not set") || strings.Contains(lower, "missing"):
				res[idx] = []result{{lvlBad, name, line, "set it up: " + name + "-fzf --help"}}
			case strings.Contains(lower, "rejected") || strings.Contains(lower, "401") || strings.Contains(lower, "403"):
				res[idx] = []result{{lvlBad, name, line, "make a new API token in ~/.config/" + name + "-fzf/credentials"}}
			default:
				if line == "" {
					line = "failed"
				}
				res[idx] = []result{{lvlBad, name, line, "on the VPN? try: " + name + "-fzf"}}
			}
		}(i, t)
	}

	wg.Add(6)
	go func() { defer wg.Done(); res[len(tools)] = chkClaudeLogin(home) }()
	go func() { defer wg.Done(); res[len(tools)+1] = chkAntigravityLogin(home) }()
	go func() { defer wg.Done(); res[len(tools)+2] = chkGeminiLogin(home) }()
	go func() { defer wg.Done(); res[len(tools)+3] = chkCodexLogin() }()
	go func() { defer wg.Done(); res[len(tools)+4] = chkOllama() }()
	go func() { defer wg.Done(); res[len(tools)+5] = chkCloudflareLogin(home) }()
	wg.Wait()

	var flat []result
	for _, group := range res {
		flat = append(flat, group...)
	}
	return flat
}

func chkClaudeLogin(home string) []result {
	f := os.Getenv("CLAUDE_CREDENTIALS")
	if f == "" {
		f = filepath.Join(home, ".claude", ".credentials.json")
	}
	b, err := os.ReadFile(f)
	if err != nil {
		return []result{{lvlWarn, "claude", "no login in " + tilde(f, home), "run claude and log in"}}
	}
	var d struct {
		OAuth struct {
			ExpiresAt        int64  `json:"expiresAt"`
			RefreshExpiresAt int64  `json:"refreshTokenExpiresAt"`
			SubscriptionType string `json:"subscriptionType"`
		} `json:"claudeAiOauth"`
	}
	var out []result
	if json.Unmarshal(b, &d) == nil {
		exp := d.OAuth.RefreshExpiresAt
		if exp == 0 {
			exp = d.OAuth.ExpiresAt
		}
		if exp > 0 {
			now := time.Now().Unix()
			days := (exp/1000 - now) / 86400
			plan := d.OAuth.SubscriptionType
			if plan == "" {
				plan = "?"
			}
			if exp/1000 < now {
				out = append(out, result{lvlBad, "claude", "login expired", "run claude and log in again (/login)"})
			} else if days < 7 {
				out = append(out, result{lvlWarn, "claude", fmt.Sprintf("login expires in %d days", days), "run /login in claude before then"})
			} else {
				out = append(out, result{lvlOK, "claude", fmt.Sprintf("logged in (%s plan)", plan), ""})
			}
		}
	}
	if errBytes, err := os.ReadFile(filepath.Join(daemon.CacheBase(), "claude-usage", "err")); err == nil && len(bytes.TrimSpace(errBytes)) > 0 {
		out = append(out, result{lvlWarn, "claude usage", firstLine(string(errBytes)), "start claude once; the ✻ pill refreshes by itself"})
	}
	return out
}

func chkAntigravityLogin(home string) []result {
	if _, err := exec.LookPath("agy"); err != nil {
		return []result{{lvlInfo, "antigravity (agy)", "not installed", "brew install --cask antigravity-cli"}}
	}
	ver := cmdLine("agy", "--version")
	if ver == "" {
		ver = "installed"
	}
	model := os.Getenv("AGY_MODEL")
	if b, err := os.ReadFile(filepath.Join(home, ".gemini", "antigravity-cli", "settings.json")); err == nil {
		var sd struct {
			Model string `json:"model"`
		}
		if json.Unmarshal(b, &sd) == nil && sd.Model != "" {
			model = sd.Model
		}
	}
	if model == "" {
		model = "gemini-4-neon-high"
	}
	hooksOK := false
	if b, err := os.ReadFile(filepath.Join(home, ".gemini", "config", "hooks.json")); err == nil {
		hooksOK = bytes.Contains(b, []byte("terminal-maxxing-tmux"))
	}
	ctx, cancel := context.WithTimeout(context.Background(), 12*time.Second)
	defer cancel()
	if exec.CommandContext(ctx, "agy", "models").Run() != nil {
		return []result{{lvlWarn, "antigravity (agy)", fmt.Sprintf("%s · not signed in", ver), "run agy (or: tm-setup antigravity)"}}
	}
	out := []result{{lvlOK, "antigravity (agy)", fmt.Sprintf("%s · model=%s", ver, model), ""}}
	if !hooksOK {
		out = append(out, result{lvlWarn, "agy tmux hooks", "not installed in ~/.gemini/config/hooks.json", "tm-setup antigravity"})
	}
	return out
}

func chkGeminiLogin(home string) []result {
	if _, err := exec.LookPath("gemini"); err != nil {
		return []result{{lvlInfo, "gemini", "not installed", "brew install gemini-cli"}}
	}
	ver := cmdLine("gemini", "--version")
	if ver == "" {
		ver = "installed"
	}
	model := os.Getenv("GEMINI_MODEL")
	if model == "" {
		model = "gemini-4-neon"
	}
	if os.Getenv("GEMINI_API_KEY") != "" {
		return []result{{lvlOK, "gemini", fmt.Sprintf("%s · model=%s (API key)", ver, model), ""}}
	}
	if _, err := os.Stat(filepath.Join(home, ".gemini", "oauth_creds.json")); err == nil {
		return []result{{lvlOK, "gemini", fmt.Sprintf("%s · model=%s (OAuth)", ver, model), ""}}
	}
	return []result{{lvlInfo, "gemini", fmt.Sprintf("%s · model=%s (no credentials yet)", ver, model), "set GEMINI_API_KEY or run gemini"}}
}

func chkCodexLogin() []result {
	if _, err := exec.LookPath("codex"); err != nil {
		return []result{{lvlInfo, "codex", "not installed", "npm i -g @openai/codex"}}
	}
	ver := cmdLine("codex", "--version")
	if ver == "" {
		ver = "installed"
	}
	ctx, cancel := context.WithTimeout(context.Background(), 6*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "codex", "login", "status").CombinedOutput()
	if err == nil {
		line := firstLine(string(out))
		if line == "" {
			line = "logged in"
		}
		return []result{{lvlOK, "codex", fmt.Sprintf("%s · %s", ver, line), ""}}
	}
	return []result{{lvlInfo, "codex", ver + " (not signed in)", "codex login"}}
}

func chkOllama() []result {
	if _, err := exec.LookPath("ollama"); err != nil {
		return []result{{lvlInfo, "ollama", "not installed", "brew install ollama"}}
	}
	ctx, cancel := context.WithTimeout(context.Background(), 4*time.Second)
	defer cancel()
	raw, err := exec.CommandContext(ctx, "ollama", "list").Output()
	if err != nil {
		return []result{{lvlInfo, "ollama", "installed (daemon stopped)", "ollama serve"}}
	}
	n := countNonEmptyLines(string(raw)) - 1
	if n < 0 {
		n = 0
	}
	return []result{{lvlOK, "ollama", fmt.Sprintf("%d local model(s)", n), ""}}
}

func chkCloudflareLogin(home string) []result {
	credFile := os.Getenv("CLOUDFLARE_CREDENTIALS")
	if credFile == "" {
		credFile = filepath.Join(home, ".config", "cloudflare-fzf", "credentials")
	}
	tok := os.Getenv("CLOUDFLARE_API_TOKEN")
	if tok == "" {
		tok = os.Getenv("CF_API_TOKEN")
	}
	if tok == "" {
		tok = readKV(credFile, "CLOUDFLARE_API_TOKEN", "CF_API_TOKEN")
	}
	acctID := os.Getenv("CLOUDFLARE_ACCOUNT_ID")
	if acctID == "" {
		acctID = os.Getenv("CF_ACCOUNT_ID")
	}
	if acctID == "" {
		acctID = readKV(credFile, "CLOUDFLARE_ACCOUNT_ID", "CF_ACCOUNT_ID")
	}
	if tok == "" {
		if _, err := exec.LookPath("cf"); err == nil {
			ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
			defer cancel()
			if exec.CommandContext(ctx, "cf", "auth", "whoami").Run() == nil {
				return []result{{lvlOK, "cloudflare", "cf CLI logged in (no API token for cloudflare-fzf)", ""}}
			}
			return []result{{lvlInfo, "cloudflare", "no API token (cf CLI installed)", "cf auth login  or  tm-setup logins"}}
		}
		return []result{{lvlInfo, "cloudflare", "not configured", "tm-setup logins  (or cloudflare-fzf -h)"}}
	}
	if strings.Contains(tok, ":") {
		return []result{{lvlBad, "cloudflare", "invalid token format (contains ':'; looks like an OAuth code)", "create a Custom API Token at dash.cloudflare.com/profile/api-tokens"}}
	}

	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	client := &http.Client{Timeout: 15 * time.Second}
	cfGet := func(url string) (int, []byte, error) {
		req, _ := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
		req.Header.Set("Authorization", "Bearer "+tok)
		resp, err := client.Do(req)
		if err != nil {
			return 0, nil, err
		}
		defer resp.Body.Close()
		var buf bytes.Buffer
		_, _ = buf.ReadFrom(resp.Body)
		return resp.StatusCode, buf.Bytes(), nil
	}
	type verifyResp struct {
		Success bool `json:"success"`
		Result  struct {
			Status string `json:"status"`
		} `json:"result"`
	}
	// 1. User API Token verify
	code, body, err := cfGet("https://api.cloudflare.com/client/v4/user/tokens/verify")
	if err != nil {
		return []result{{lvlBad, "cloudflare", "cannot reach api.cloudflare.com", "check network; try: cloudflare-fzf whoami"}}
	}
	var vr verifyResp
	if code == 200 && json.Unmarshal(body, &vr) == nil && vr.Success && vr.Result.Status == "active" {
		return []result{{lvlOK, "cloudflare", "user API token active", ""}}
	}
	// 2. Account API Token verify
	if acctID != "" {
		if c2, b2, err2 := cfGet("https://api.cloudflare.com/client/v4/accounts/" + acctID + "/tokens/verify"); err2 == nil {
			var vr2 verifyResp
			if c2 == 200 && json.Unmarshal(b2, &vr2) == nil && vr2.Success && vr2.Result.Status == "active" {
				return []result{{lvlOK, "cloudflare", "account API token active · " + acctID, ""}}
			}
		}
	}
	// 3. Fallback: scoped / account token check via /accounts or /zones
	if c3, b3, err3 := cfGet("https://api.cloudflare.com/client/v4/accounts?per_page=1"); err3 == nil && c3 == 200 && bytes.Contains(b3, []byte(`"success":true`)) {
		return []result{{lvlOK, "cloudflare", "API token ok", ""}}
	}
	if c4, b4, err4 := cfGet("https://api.cloudflare.com/client/v4/zones?per_page=1"); err4 == nil && c4 == 200 && bytes.Contains(b4, []byte(`"success":true`)) {
		return []result{{lvlOK, "cloudflare", "zone-scoped API token ok", ""}}
	}
	return []result{{lvlBad, "cloudflare", fmt.Sprintf("API token rejected (HTTP %d)", code), "use a User (cfut_…) or Account (cfat_… + CLOUDFLARE_ACCOUNT_ID) token in " + tilde(credFile, home)}}
}

func chkServices(home, binDir string) []result {
	b, err := os.ReadFile(filepath.Join(home, ".claude.json"))
	if err != nil {
		return nil
	}
	var cfg struct {
		MCPServers map[string]struct {
			Type string `json:"type"`
		} `json:"mcpServers"`
	}
	if json.Unmarshal(b, &cfg) != nil {
		return nil
	}
	var names []string
	for k, v := range cfg.MCPServers {
		if v.Type == "http" {
			names = append(names, k)
		}
	}
	sort.Strings(names)
	if len(names) == 0 {
		return nil
	}
	out := make([]result, len(names))
	var wg sync.WaitGroup
	for i, s := range names {
		wg.Add(1)
		go func(idx int, srv string) {
			defer wg.Done()
			ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
			defer cancel()
			cmd := exec.CommandContext(ctx, filepath.Join(binDir, "mcp-call"), srv)
			cmd.Env = append(os.Environ(), "MCP_TIMEOUT=15")
			raw, err := cmd.CombinedOutput()
			txt := string(raw)
			if err == nil {
				n := countNonEmptyLines(txt)
				out[idx] = result{lvlOK, srv, fmt.Sprintf("%d tools", n), ""}
				return
			}
			lo := strings.ToLower(txt)
			if strings.Contains(lo, "401") || strings.Contains(lo, "unauthori") || strings.Contains(lo, "oauth") || strings.Contains(lo, "invalid_token") {
				out[idx] = result{lvlInfo, srv, "needs Claude's own login (OAuth); used by Claude only", ""}
				return
			}
			line := lastNonEmptyLine(txt)
			if len(line) > 100 {
				line = line[:100]
			}
			out[idx] = result{lvlBad, srv, line, "on the VPN? Claude's tools for " + srv + " fail the same way"}
		}(i, s)
	}
	wg.Wait()
	return out
}

func chkAWS(home string) []result {
	if _, err := exec.LookPath("aws"); err != nil {
		return []result{{lvlInfo, "aws", "not installed", ""}}
	}
	cfgPath := os.Getenv("AWS_CONFIG_FILE")
	if cfgPath == "" {
		cfgPath = filepath.Join(home, ".aws", "config")
	}
	profiles := 0
	if b, err := os.ReadFile(cfgPath); err == nil {
		for _, line := range strings.Split(string(b), "\n") {
			if strings.HasPrefix(line, "[profile ") {
				profiles++
			}
		}
	}
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	raw, err := exec.CommandContext(ctx, "aws", "sts", "get-caller-identity", "--output", "json").CombinedOutput()
	if err != nil {
		line := firstLine(string(raw))
		if len(line) > 100 {
			line = line[:100]
		}
		return []result{{lvlBad, "aws", line, "check ~/.aws/credentials (aws configure)"}}
	}
	var id struct {
		Arn string `json:"Arn"`
	}
	_ = json.Unmarshal(raw, &id)
	short := id.Arn
	if idx := strings.LastIndex(short, ":"); idx >= 0 {
		short = short[idx+1:]
	}
	out := []result{{lvlOK, "aws", fmt.Sprintf("%s · %d profiles", short, profiles), ""}}
	if !strings.Contains(id.Arn, ":user/") {
		return out
	}

	maxDays := 90
	if v := os.Getenv("AWS_KEY_MAX_DAYS"); v != "" {
		if n, err := strconv.Atoi(v); err == nil && n > 0 {
			maxDays = n
		}
	}
	kctx, kcancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer kcancel()
	kraw, err := exec.CommandContext(kctx, "aws", "iam", "list-access-keys", "--output", "json").Output()
	if err != nil {
		return append(out, result{lvlInfo, "aws key age", "can't read (no iam:ListAccessKeys)", ""})
	}
	var keys struct {
		Meta []struct {
			ID      string `json:"AccessKeyId"`
			Created string `json:"CreateDate"`
		} `json:"AccessKeyMetadata"`
	}
	if json.Unmarshal(kraw, &keys) != nil {
		return out
	}
	curKey := cmdLine("aws", "configure", "get", "aws_access_key_id")
	for _, m := range keys.Meta {
		if m.ID == curKey {
			if ct, err := time.Parse(time.RFC3339, m.Created); err == nil {
				age := int(time.Since(ct).Hours() / 24)
				if age > maxDays {
					tail := curKey
					if len(tail) > 4 {
						tail = tail[len(tail)-4:]
					}
					out = append(out, result{lvlWarn, "aws key age", fmt.Sprintf("access key …%s is %d days old (over %d)", tail, age, maxDays), "make a new key in IAM, aws configure, then delete the old one"})
				} else {
					out = append(out, result{lvlOK, "aws key age", fmt.Sprintf("%d days", age), ""})
				}
			}
			break
		}
	}
	if len(keys.Meta) > 1 {
		out = append(out, result{lvlInfo, "aws keys", "you have 2 access keys; delete the one you don't use", ""})
	}
	return out
}

func chkFiles(home string) []result {
	var out []result
	credFiles := []string{
		filepath.Join(home, ".config", "jira-fzf", "credentials"),
		filepath.Join(home, ".config", "confluence-fzf", "credentials"),
		filepath.Join(home, ".config", "jenkins-fzf", "credentials"),
		filepath.Join(home, ".config", "zabbix-fzf", "credentials"),
		filepath.Join(home, ".config", "incident-fzf", "credentials"),
		filepath.Join(home, ".config", "cloudflare-fzf", "credentials"),
		filepath.Join(home, ".aws", "credentials"),
		filepath.Join(home, ".claude", ".credentials.json"),
	}
	good := 0
	for _, f := range credFiles {
		st, err := os.Stat(f)
		if err != nil {
			continue
		}
		mode := st.Mode().Perm()
		if mode&0o077 != 0 {
			out = append(out, result{lvlBad, tilde(f, home), fmt.Sprintf("readable by others (mode %03o): it holds a token", mode), "chmod 600 " + tilde(f, home)})
		} else {
			good++
		}
	}
	if good > 0 {
		out = append(out, result{lvlOK, "credential files", fmt.Sprintf("%d private (mode 600)", good), ""})
	}

	sshDir := filepath.Join(home, ".ssh")
	if entries, err := os.ReadDir(sshDir); err == nil {
		var badSSH []string
		for _, e := range entries {
			name := e.Name()
			if e.IsDir() || strings.HasSuffix(name, ".pub") || strings.HasPrefix(name, "known_hosts") || name == "config" || name == "authorized_keys" {
				continue
			}
			full := filepath.Join(sshDir, name)
			b, err := os.ReadFile(full)
			if err != nil || !bytes.Contains(b, []byte("PRIVATE KEY")) {
				continue
			}
			if st, err := os.Stat(full); err == nil && st.Mode().Perm()&0o077 != 0 {
				badSSH = append(badSSH, fmt.Sprintf("%s (%03o)", name, st.Mode().Perm()))
			}
		}
		if len(badSSH) > 0 {
			out = append(out, result{lvlBad, "~/.ssh keys", "readable by others, ssh refuses them: " + strings.Join(badSSH, " "), "chmod 600 ~/.ssh/<each key>"})
		}
		if st, err := os.Stat(sshDir); err == nil && st.Mode().Perm()&0o077 != 0 {
			out = append(out, result{lvlWarn, "~/.ssh", fmt.Sprintf("mode %03o", st.Mode().Perm()), "chmod 700 ~/.ssh"})
		}
	}

	recDir := os.Getenv("TMUX_RECORD_DIR")
	if recDir == "" {
		recDir = filepath.Join(home, "incident-logs")
	}
	if st, err := os.Stat(recDir); err == nil && st.IsDir() {
		if st.Mode().Perm()&0o077 != 0 {
			out = append(out, result{lvlBad, tilde(recDir, home), fmt.Sprintf("readable by others (mode %03o)", st.Mode().Perm()), "chmod 700 " + tilde(recDir, home)})
		} else {
			out = append(out, result{lvlOK, tilde(recDir, home), "private (mode 700)", ""})
		}
	}

	var sfs syscall.Statfs_t
	if syscall.Statfs(home, &sfs) == nil {
		freeGB := (uint64(sfs.Bavail) * uint64(sfs.Bsize)) / (1024 * 1024 * 1024)
		if freeGB < 2 {
			out = append(out, result{lvlWarn, "disk", fmt.Sprintf("only %d GB free in %s", freeGB, home), ""})
		}
	}
	return out
}

func chkTmux(home string) []result {
	var out []result
	if running, pid := daemon.Status(); running {
		out = append(out, result{lvlOK, "tm-core daemon", fmt.Sprintf("running (pid %s)", pid), ""})
	} else if os.Getenv("TMUX") != "" {
		out = append(out, result{lvlInfo, "tm-core daemon", "not running (falling back to bash scripts)", "prefix r  (or: tm-core daemon &)"})
	}
	if runtime.GOOS == "darwin" {
		out = append(out, chkMacOSTerminals(home)...)
	}
	if os.Getenv("TMUX") == "" {
		out = append(out, result{lvlInfo, "tmux", "not inside tmux: bar and link checks skipped", ""})
		return out
	}

	feat := tmux.Display("#{client_termfeatures}")
	if strings.Contains(feat, "hyperlinks") {
		out = append(out, result{lvlOK, "clickable links", "on", ""})
	} else {
		out = append(out, result{lvlWarn, "clickable links", "off in this tmux client", "detach and reattach once: prefix d, then tmux a"})
	}

	sv := tmux.Display("#{version}")
	cv := ""
	if v := cmdLine("tmux", "-V"); v != "" {
		if f := strings.Fields(v); len(f) >= 2 {
			cv = f[1]
		}
	}
	if sv != "" && cv != "" && sv != cv {
		out = append(out, result{lvlWarn, "tmux server", fmt.Sprintf("running %s, installed %s", sv, cv), "save your work, then: tmux kill-server"})
	}

	dataDir := os.Getenv("XDG_DATA_HOME")
	if dataDir == "" {
		dataDir = filepath.Join(home, ".local", "share")
	}
	fpr := filepath.Join(dataDir, "terminal-maxxing", "clip", "fpr")
	if st, err := os.Stat(fpr); err == nil && st.Size() > 0 {
		cl := filepath.Join(daemon.CacheBase(), "tm-clip", "daemon.lock")
		if locked, _ := tmux.IsLocked(cl); locked {
			out = append(out, result{lvlOK, "clipboard history", "on, collecting", ""})
		} else if tmux.GetOption("@tm_clip") == "off" {
			out = append(out, result{lvlInfo, "clipboard history", "paused", "Alt+y then A-s resumes"})
		} else {
			out = append(out, result{lvlWarn, "clipboard history", "collector not running", "prefix r (reloads tmux, which starts it)"})
		}
	} else {
		out = append(out, result{lvlInfo, "clipboard history", "off", "tm-setup clipboard (encrypted, Alt+y)"})
	}

	if _, err := os.Stat(filepath.Join(home, ".config", "terminal-maxxing", "setup-done")); err != nil {
		out = append(out, result{lvlInfo, "setup", "first-time setup not run", "tm-setup (Alt+m F)"})
	}
	return out
}

func chkMacOSTerminals(home string) []result {
	var okTerms, badTerms []string
	// Rex
	if _, err := os.Stat("/Applications/Rex.app"); err == nil {
		v := cmdLine("defaults", "read", "com.superlogical.rex", "Workspace.terminalOptionKeyBehavior")
		if v == "sends_alt" || v == "left_sends_alt" || v == "right_sends_alt" {
			okTerms = append(okTerms, "Rex")
		} else {
			badTerms = append(badTerms, "Rex")
		}
	}
	// Ghostty
	for _, p := range []string{
		filepath.Join(home, "Library", "Application Support", "com.mitchellh.ghostty", "config"),
		filepath.Join(home, ".config", "ghostty", "config"),
	} {
		if b, err := os.ReadFile(p); err == nil {
			txt := string(b)
			if strings.Contains(txt, "macos-option-as-alt = true") || strings.Contains(txt, "macos-option-as-alt = left") || strings.Contains(txt, "macos-option-as-alt=true") || strings.Contains(txt, "macos-option-as-alt=left") {
				okTerms = append(okTerms, "Ghostty")
			} else {
				badTerms = append(badTerms, "Ghostty")
			}
			break
		}
	}
	// Kitty
	if b, err := os.ReadFile(filepath.Join(home, ".config", "kitty", "kitty.conf")); err == nil {
		txt := string(b)
		if strings.Contains(txt, "macos_option_as_alt yes") || strings.Contains(txt, "macos_option_as_alt left") || strings.Contains(txt, "macos_option_as_alt both") {
			okTerms = append(okTerms, "Kitty")
		} else {
			badTerms = append(badTerms, "Kitty")
		}
	}
	// iTerm2
	plist := filepath.Join(home, "Library", "Preferences", "com.googlecode.iterm2.plist")
	if _, err := os.Stat(plist); err == nil {
		l := cmdLine("/usr/libexec/PlistBuddy", "-c", `Print :New\ Bookmarks:0:Option\ Key\ Sends`, plist)
		r := cmdLine("/usr/libexec/PlistBuddy", "-c", `Print :New\ Bookmarks:0:Right\ Option\ Key\ Sends`, plist)
		if l == "2" || r == "2" {
			okTerms = append(okTerms, "iTerm2")
		} else {
			badTerms = append(badTerms, "iTerm2")
		}
	}
	var out []result
	if len(badTerms) > 0 {
		out = append(out, result{lvlWarn, "macOS Option-as-Alt", "disabled in: " + strings.Join(badTerms, ", ") + " (Alt+m won't work)", "tm-macos-term"})
	} else if len(okTerms) > 0 {
		out = append(out, result{lvlOK, "macOS Option-as-Alt", "enabled (" + strings.Join(okTerms, ", ") + ")", ""})
	}
	return out
}

func chkRepo(home, repo, binDir string) []result {
	if _, err := os.Stat(filepath.Join(repo, ".git")); err != nil {
		return []result{{lvlInfo, "repo", "no repo at " + repo + " (set TM_REPO)", ""}}
	}
	var out []result
	if raw, err := exec.Command("git", "-C", repo, "status", "--porcelain").Output(); err == nil {
		if n := countNonEmptyLines(string(raw)); n > 0 {
			out = append(out, result{lvlInfo, "repo", fmt.Sprintf("%d changed files not committed", n), ""})
		}
	}
	if raw, err := exec.Command("git", "-C", repo, "rev-list", "--count", "@{u}..HEAD").Output(); err == nil {
		if n, err := strconv.Atoi(strings.TrimSpace(string(raw))); err == nil && n > 0 {
			out = append(out, result{lvlInfo, "repo", fmt.Sprintf("%d commits not pushed", n), "git -C " + tilde(repo, home) + " push"})
		}
	}

	personalEnv := os.Getenv("TM_DOCTOR_PERSONAL")
	if personalEnv == "" {
		personalEnv = "myhelp .tmux.conf .bashrc clssh.sh"
	}
	personal := map[string]bool{}
	for _, w := range strings.Fields(personalEnv) {
		personal[w] = true
	}

	var diff []string
	entries, _ := os.ReadDir(filepath.Join(repo, "home", "bin"))
	for _, e := range entries {
		if e.IsDir() || personal[e.Name()] {
			continue
		}
		srcBytes, err1 := os.ReadFile(filepath.Join(repo, "home", "bin", e.Name()))
		dstBytes, err2 := os.ReadFile(filepath.Join(binDir, e.Name()))
		if err2 != nil {
			diff = append(diff, e.Name()+" (not installed)")
		} else if err1 == nil && !bytes.Equal(srcBytes, dstBytes) {
			diff = append(diff, e.Name())
		}
	}
	if len(diff) > 0 {
		out = append(out, result{lvlInfo, "installed", "~/bin differs from the repo: " + strings.Join(diff, " "), "re-run: " + tilde(repo, home) + "/install.sh --no-tools --no-mods"})
	} else {
		out = append(out, result{lvlOK, "installed", "~/bin matches the repo", ""})
	}
	return out
}

// VerGE reports whether semantic/dot-separated version a >= b.
func VerGE(a, b string) bool {
	pa := parseVer(a)
	pb := parseVer(b)
	n := len(pa)
	if len(pb) > n {
		n = len(pb)
	}
	for i := 0; i < n; i++ {
		va, vb := 0, 0
		if i < len(pa) {
			va = pa[i]
		}
		if i < len(pb) {
			vb = pb[i]
		}
		if va != vb {
			return va > vb
		}
	}
	return true
}

func parseVer(s string) []int {
	s = strings.TrimPrefix(strings.TrimSpace(s), "v")
	var nums []int
	for _, part := range strings.Split(s, ".") {
		digits := strings.Builder{}
		for _, r := range part {
			if r >= '0' && r <= '9' {
				digits.WriteRune(r)
			} else {
				break
			}
		}
		n, _ := strconv.Atoi(digits.String())
		nums = append(nums, n)
	}
	return nums
}

func cmdLine(name string, args ...string) string {
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()
	b, err := exec.CommandContext(ctx, name, args...).Output()
	if err != nil {
		return ""
	}
	return firstLine(string(b))
}

func firstLine(s string) string {
	for _, l := range strings.Split(s, "\n") {
		if t := strings.TrimSpace(l); t != "" {
			return t
		}
	}
	return ""
}

func lastNonEmptyLine(s string) string {
	lines := strings.Split(s, "\n")
	for i := len(lines) - 1; i >= 0; i-- {
		if t := strings.TrimSpace(lines[i]); t != "" {
			return t
		}
	}
	return ""
}

func countNonEmptyLines(s string) int {
	n := 0
	for _, l := range strings.Split(s, "\n") {
		if strings.TrimSpace(l) != "" {
			n++
		}
	}
	return n
}

func readKV(path string, keys ...string) string {
	b, err := os.ReadFile(path)
	if err != nil {
		return ""
	}
	want := map[string]bool{}
	for _, k := range keys {
		want[k] = true
	}
	for _, line := range strings.Split(string(b), "\n") {
		k, v, ok := strings.Cut(strings.TrimSpace(line), "=")
		if ok && want[strings.TrimSpace(k)] {
			return strings.Trim(strings.TrimSpace(v), `"'`)
		}
	}
	return ""
}

func tilde(p, home string) string {
	if strings.HasPrefix(p, home) {
		return "~" + strings.TrimPrefix(p, home)
	}
	return p
}

func isTTY(f *os.File) bool {
	st, err := f.Stat()
	return err == nil && (st.Mode()&os.ModeCharDevice != 0)
}
