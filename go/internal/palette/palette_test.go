package palette

import (
	"os"
	"path/filepath"
	"testing"
)

func TestLoadTheme(t *testing.T) {
	dir := t.TempDir()
	if err := os.MkdirAll(filepath.Join(dir, "themes"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "theme"), []byte("nord\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	themeContent := `
# Nord theme
NAME="Nord"; MODE="dark"
RED="#bf616a"; GREEN="#a3be8c"; YELLOW="#ebcb8b"
COMMENT="#4c566a"
`
	if err := os.WriteFile(filepath.Join(dir, "themes", "nord.sh"), []byte(themeContent), 0o644); err != nil {
		t.Fatal(err)
	}
	p := Load(dir)
	if p.Theme != "nord" || p.Name != "Nord" {
		t.Fatalf("unexpected theme/name: %+v", p)
	}
	if p.Red != "#bf616a" || p.Green != "#a3be8c" || p.Comment != "#4c566a" {
		t.Fatalf("unexpected colours: %+v", p)
	}
	if got := ANSI(p.Red); got != "\x1b[38;2;191;97;106m" {
		t.Fatalf("unexpected ANSI: %q", got)
	}
}
