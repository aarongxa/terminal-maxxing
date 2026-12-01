package clip

import (
	"os"
	"path/filepath"
	"testing"
)

func TestIsSecretish(t *testing.T) {
	secrets := []string{
		"https://signin.aws.amazon.com/federation?Action=login&SigninToken=abc123",
		"-----BEGIN OPENSSH PRIVATE KEY-----\nabc",
		"AKIAIOSFODNN7EXAMPLE",
		"ghp_1234567890abcdefghijklmnopqrstuvwxyz",
		"eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abc",
		"cfut_abcdefghijklmnopqrstuvwxyz1234",
		"cfat_abcdefghijklmnopqrstuvwxyz1234",
	}
	for _, s := range secrets {
		if !IsSecretish(s) {
			t.Errorf("expected secret match for %q", s)
		}
	}

	safe := []string{
		"git status -sb",
		"kubectl get pods -n prod",
		"https://dash.cloudflare.com/",
		"SELECT * FROM users LIMIT 10;",
	}
	for _, s := range safe {
		if IsSecretish(s) {
			t.Errorf("expected non-secret for %q", s)
		}
	}
}

func TestLoadConfig(t *testing.T) {
	tmp := t.TempDir()
	confDir := filepath.Join(tmp, ".config", "terminal-maxxing")
	if err := os.MkdirAll(confDir, 0o700); err != nil {
		t.Fatal(err)
	}
	content := "CLIP_MAX=500\nCLIP_MAX_BYTES=131072\nCLIP_POLL=2\nCLIP_SKIP_SECRETS=off\n"
	if err := os.WriteFile(filepath.Join(confDir, "clip.conf"), []byte(content), 0o600); err != nil {
		t.Fatal(err)
	}
	cfg := LoadConfig(tmp)
	if cfg.MaxEntries != 500 || cfg.MaxBytes != 131072 || cfg.PollSeconds != 2 || cfg.SkipSecrets {
		t.Fatalf("unexpected config: %+v", cfg)
	}
}
