package clip

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/aarongxa/terminal-maxxing/go/internal/daemon"
	"github.com/aarongxa/terminal-maxxing/go/internal/tmux"
)

// Config holds clipboard history settings from ~/.config/terminal-maxxing/clip.conf.
type Config struct {
	MaxEntries  int
	MaxBytes    int
	UnlockMin   int
	SkipSecrets bool
	PollSeconds int
}

// DefaultConfig returns default clipboard collector settings.
func DefaultConfig() Config {
	return Config{
		MaxEntries:  300,
		MaxBytes:    65536,
		UnlockMin:   15,
		SkipSecrets: true,
		PollSeconds: 1,
	}
}

// LoadConfig reads clip.conf if present and overlays defaults.
func LoadConfig(home string) Config {
	cfg := DefaultConfig()
	raw, err := os.ReadFile(filepath.Join(home, ".config", "terminal-maxxing", "clip.conf"))
	if err != nil {
		return cfg
	}
	for _, line := range strings.Split(string(raw), "\n") {
		line = strings.TrimSpace(strings.TrimSuffix(line, "\r"))
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		k, v, ok := strings.Cut(line, "=")
		if !ok {
			continue
		}
		k = strings.TrimSpace(k)
		v = strings.TrimSpace(v)
		switch k {
		case "CLIP_MAX":
			if n, err := strconv.Atoi(v); err == nil && n > 0 {
				cfg.MaxEntries = n
			}
		case "CLIP_MAX_BYTES":
			if n, err := strconv.Atoi(v); err == nil && n > 0 {
				cfg.MaxBytes = n
			}
		case "CLIP_UNLOCK_MIN":
			if n, err := strconv.Atoi(v); err == nil && n > 0 {
				cfg.UnlockMin = n
			}
		case "CLIP_POLL":
			if n, err := strconv.Atoi(v); err == nil && n > 0 {
				cfg.PollSeconds = n
			}
		case "CLIP_SKIP_SECRETS":
			cfg.SkipSecrets = v != "off"
		}
	}
	return cfg
}

var secretPattern = regexp.MustCompile(
	`SigninToken=|-----BEGIN[A-Z ]*PRIVATE KEY|aws_secret_access_key|(AKIA|ASIA)[0-9A-Z]{16}|xox[abposr]-[0-9A-Za-z-]{10,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_|glpat-|ATATT[A-Za-z0-9_=-]{20,}|eyJ[A-Za-z0-9_-]{10,}\.eyJ|cf[au]t_[A-Za-z0-9_-]{20,}`,
)

// IsSecretish reports whether text matches known sensitive credential/token patterns.
func IsSecretish(s string) bool {
	return secretPattern.MatchString(s)
}

func dataDir(home string) string {
	if d := os.Getenv("XDG_DATA_HOME"); d != "" {
		return filepath.Join(d, "terminal-maxxing", "clip")
	}
	return filepath.Join(home, ".local", "share", "terminal-maxxing", "clip")
}

// LockPath returns the clipboard daemon lock path (shared with clip-history).
func LockPath(home string) string {
	if d := os.Getenv("XDG_RUNTIME_DIR"); d != "" {
		if st, err := os.Stat(d); err == nil && st.IsDir() {
			return filepath.Join(d, "tm-clip", "daemon.lock")
		}
	}
	return filepath.Join(daemon.CacheBase(), "tm-clip", "daemon.lock")
}

// Status prints clipboard collector and archive status.
func Status() int {
	home, _ := os.UserHomeDir()
	dd := dataDir(home)
	fprBytes, err := os.ReadFile(filepath.Join(dd, "fpr"))
	fpr := strings.TrimSpace(string(fprBytes))
	if err != nil || fpr == "" {
		fmt.Println("key: none (run: clip-history setup)")
	} else {
		fmt.Printf("key: %s\n", fpr)
	}
	pend, _ := filepath.Glob(filepath.Join(dd, "pending", "*.gpg"))
	if st, err := os.Stat(filepath.Join(dd, "history.gpg")); err == nil && st.Size() > 0 {
		fmt.Printf("history: %d bytes encrypted · %d pending\n", st.Size(), len(pend))
	} else {
		fmt.Printf("history: empty · %d pending\n", len(pend))
	}
	if locked, pid := tmux.IsLocked(LockPath(home)); locked {
		fmt.Printf("collector: running (pid %s)\n", pid)
	} else {
		fmt.Println("collector: not running")
	}
	if tmux.HasServer() && tmux.GetOption("@tm_clip") == "off" {
		fmt.Println("paused (Alt+y A-s resumes)")
	}
	return 0
}

var seqCounter atomic.Uint64

// RunDaemon polls tmux paste buffers and encrypts new non-secret entries to pending/*.gpg.
func RunDaemon() error {
	home, _ := os.UserHomeDir()
	dd := dataDir(home)
	fprBytes, err := os.ReadFile(filepath.Join(dd, "fpr"))
	fpr := strings.TrimSpace(string(fprBytes))
	if err != nil || fpr == "" {
		// Clipboard history not set up yet; exit cleanly.
		return nil
	}
	if !tmux.HasServer() {
		return nil
	}

	lock, err := tmux.AcquireLock(LockPath(home))
	if err != nil || lock == nil {
		return err
	}
	defer lock.Release()

	cfg := LoadConfig(home)
	pendDir := filepath.Join(dd, "pending")
	gpgHome := filepath.Join(dd, "gnupg")
	_ = os.MkdirAll(pendDir, 0o700)

	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	seen := make(map[string]struct{})
	first := true
	lastText := ""
	pid := os.Getpid()

	poll := time.Duration(cfg.PollSeconds) * time.Second
	if poll < time.Second {
		poll = time.Second
	}
	ticker := time.NewTicker(poll)
	defer ticker.Stop()

	for {
		out, err := exec.CommandContext(ctx, "tmux",
			"display", "-p", "clip=#{@tm_clip}", ";",
			"list-buffers", "-F", "#{buffer_name}\t#{buffer_created}\t#{buffer_size}",
		).Output()
		if err != nil {
			if ctx.Err() != nil || !tmux.HasServer() {
				return nil
			}
		} else {
			lines := strings.Split(strings.TrimRight(string(out), "\n"), "\n")
			on := true
			var fresh []string
			for _, line := range lines {
				if strings.HasPrefix(line, "clip=") {
					if line == "clip=off" {
						on = false
					}
					continue
				}
				if line == "" {
					continue
				}
				if _, ok := seen[line]; ok {
					continue
				}
				seen[line] = struct{}{}
				if !first {
					// Prepend so oldest of the new batch is stored first
					fresh = append([]string{line}, fresh...)
				}
			}
			first = false
			if on {
				for _, line := range fresh {
					parts := strings.Split(line, "\t")
					if len(parts) < 3 {
						continue
					}
					size, _ := strconv.Atoi(parts[2])
					if size <= 0 || size > cfg.MaxBytes {
						continue
					}
					bufBytes, err := exec.CommandContext(ctx, "tmux", "show-buffer", "-b", parts[0]).Output()
					if err != nil {
						continue
					}
					text := string(bufBytes)
					if text == lastText || strings.TrimSpace(text) == "" {
						continue
					}
					if cfg.SkipSecrets && IsSecretish(text) {
						continue
					}
					lastText = text
					_ = storeEntry(ctx, gpgHome, fpr, pendDir, pid, text)
				}
			}
			if len(seen) > 2000 {
				seen = make(map[string]struct{})
				first = true
			}
		}

		select {
		case <-ctx.Done():
			return nil
		case <-ticker.C:
		}
	}
}

func storeEntry(ctx context.Context, gpgHome, fpr, pendDir string, pid int, text string) error {
	now := time.Now().Unix()
	payload, err := json.Marshal(struct {
		T int64  `json:"t"`
		X string `json:"x"`
	}{T: now, X: text})
	if err != nil {
		return err
	}
	seq := seqCounter.Add(1)
	outFile := filepath.Join(pendDir, fmt.Sprintf("%d-%d-%d.gpg", now, pid, seq))
	cmd := exec.CommandContext(ctx, "gpg",
		"--quiet", "--no-greeting", "--no-permission-warning",
		"--batch", "--yes", "--trust-model", "always",
		"--encrypt", "-r", fpr, "-o", outFile,
	)
	cmd.Env = append(os.Environ(), "GNUPGHOME="+gpgHome)
	cmd.Stdin = bytes.NewReader(payload)
	return cmd.Run()
}
