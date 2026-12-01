package palette

import (
	"bufio"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

// Palette holds the active terminal-maxxing theme colours (hex strings like "#ff5555").
type Palette struct {
	Theme        string
	Name         string
	Mode         string
	BG           string
	Surface      string
	Comment      string
	FG           string
	Red          string
	Orange       string
	Yellow       string
	Green        string
	Cyan         string
	Blue         string
	Purple       string
	Pink         string
	Accent       string
	AccentStrong string
}

// Default returns the Dracula defaults matching palette.sh.
func Default() Palette {
	return Palette{
		Theme:        "dracula",
		Name:         "Dracula",
		Mode:         "dark",
		BG:           "#282a36",
		Surface:      "#44475a",
		Comment:      "#6272a4",
		FG:           "#f8f8f2",
		Red:          "#ff5555",
		Orange:       "#ffb86c",
		Yellow:       "#f1fa8c",
		Green:        "#50fa7b",
		Cyan:         "#8be9fd",
		Blue:         "#a4ffff",
		Purple:       "#bd93f9",
		Pink:         "#ff79c6",
		Accent:       "#ff79c6",
		AccentStrong: "#bd93f9",
	}
}

// ConfigDir returns TM_DIR or ~/.config/terminal-maxxing.
func ConfigDir() string {
	if d := os.Getenv("TM_DIR"); d != "" {
		return d
	}
	home, _ := os.UserHomeDir()
	return filepath.Join(home, ".config", "terminal-maxxing")
}

// Load reads the active theme from dir (or ConfigDir() if empty).
func Load(dir string) Palette {
	p := Default()
	if dir == "" {
		dir = ConfigDir()
	}
	theme := "dracula"
	if b, err := os.ReadFile(filepath.Join(dir, "theme")); err == nil {
		if t := strings.TrimSpace(string(b)); isValidThemeName(t) {
			theme = t
		}
	}
	p.Theme = theme
	themeFile := filepath.Join(dir, "themes", theme+".sh")
	f, err := os.Open(themeFile)
	if err != nil {
		return p
	}
	defer f.Close()

	sc := bufio.NewScanner(f)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		// Theme files may put several KEY="val" pairs on one line.
		for _, kv := range splitAssignments(line) {
			k, v, ok := strings.Cut(kv, "=")
			if !ok {
				continue
			}
			v = strings.Trim(strings.TrimSpace(v), `"' ;`)
			switch k {
			case "NAME":
				p.Name = v
			case "MODE":
				p.Mode = v
			case "BG":
				p.BG = v
			case "SURFACE":
				p.Surface = v
			case "COMMENT":
				p.Comment = v
			case "FG":
				p.FG = v
			case "RED":
				p.Red = v
			case "ORANGE":
				p.Orange = v
			case "YELLOW":
				p.Yellow = v
			case "GREEN":
				p.Green = v
			case "CYAN":
				p.Cyan = v
			case "BLUE":
				p.Blue = v
			case "PURPLE":
				p.Purple = v
			case "PINK":
				p.Pink = v
			case "ACCENT":
				p.Accent = v
			case "ACCENT_STRONG":
				p.AccentStrong = v
			}
		}
	}
	return p
}

// ANSI returns a 24-bit foreground escape code for a "#rrggbb" hex colour.
func ANSI(hex string) string {
	h := strings.TrimPrefix(hex, "#")
	if len(h) != 6 {
		return ""
	}
	r, err1 := strconv.ParseUint(h[0:2], 16, 8)
	g, err2 := strconv.ParseUint(h[2:4], 16, 8)
	b, err3 := strconv.ParseUint(h[4:6], 16, 8)
	if err1 != nil || err2 != nil || err3 != nil {
		return ""
	}
	return fmt.Sprintf("\x1b[38;2;%d;%d;%dm", r, g, b)
}

func isValidThemeName(s string) bool {
	if s == "" {
		return false
	}
	for _, r := range s {
		if !((r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') || r == '_' || r == '-') {
			return false
		}
	}
	return true
}

// splitAssignments splits shell-style `KEY="val" KEY2="val 2"` lines respecting quotes.
func splitAssignments(line string) []string {
	var out []string
	var cur strings.Builder
	var quote rune
	for _, r := range line {
		if quote != 0 {
			if r == quote {
				quote = 0
			} else {
				cur.WriteRune(r)
			}
			continue
		}
		if r == '"' || r == '\'' {
			quote = r
			continue
		}
		if r == '#' && cur.Len() == 0 {
			break
		}
		if r == ' ' || r == '\t' || r == ';' {
			if cur.Len() > 0 {
				out = append(out, cur.String())
				cur.Reset()
			}
			continue
		}
		cur.WriteRune(r)
	}
	if cur.Len() > 0 {
		out = append(out, cur.String())
	}
	return out
}
