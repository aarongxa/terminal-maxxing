package daemon

import (
	"strings"
	"testing"
	"time"

	"github.com/aarongxa/terminal-maxxing/go/internal/palette"
)

func TestFormatClaudeUsage(t *testing.T) {
	now := time.Date(2026, 12, 1, 12, 0, 0, 0, time.UTC)
	raw := []byte(`{
		"five_hour": {"utilization": 85.4, "resets_at": "2026-12-01T14:15:00Z"},
		"seven_day": {"utilization": 34.2, "resets_at": "2026-12-06T00:00:00Z"}
	}`)
	pal := palette.Default()
	got := FormatClaudeUsage(raw, pal, false, now)
	if !strings.Contains(got, "5h") || !strings.Contains(got, "85%") || !strings.Contains(got, "↻2h15m") {
		t.Fatalf("expected 5h 85%% with reset duration, got: %s", got)
	}
	if !strings.Contains(got, "wk") || !strings.Contains(got, "34%") {
		t.Fatalf("expected wk 34%%, got: %s", got)
	}
	if !strings.Contains(got, pal.Red) || !strings.Contains(got, pal.Green) {
		t.Fatalf("expected red & green theme colours, got: %s", got)
	}

	staleGot := FormatClaudeUsage(raw, pal, true, now)
	if !strings.HasSuffix(staleGot, "?") {
		t.Fatalf("expected stale marker ?, got: %s", staleGot)
	}
}

func TestFormatCloudflarePill(t *testing.T) {
	pal := palette.Default()
	if got := FormatCloudflarePill(2, 2, 0, 3, pal); !strings.Contains(got, "☁ 2/2") || !strings.Contains(got, pal.Green) {
		t.Fatalf("healthy tunnels = %q", got)
	}
	if got := FormatCloudflarePill(1, 2, 0, 3, pal); !strings.Contains(got, "☁ 1/2") || !strings.Contains(got, pal.Yellow) {
		t.Fatalf("degraded tunnels = %q", got)
	}
	if got := FormatCloudflarePill(2, 2, 1, 3, pal); !strings.Contains(got, "☁ 1 fail") || !strings.Contains(got, pal.Red) {
		t.Fatalf("failed pages = %q", got)
	}
	if got := FormatCloudflarePill(0, 0, 0, 4, pal); !strings.Contains(got, "☁ 4z") || !strings.Contains(got, pal.Cyan) {
		t.Fatalf("zones only = %q", got)
	}
	if got := FormatCloudflarePill(0, 0, 0, 0, pal); got != "" {
		t.Fatalf("empty = %q", got)
	}
}

func TestFormatBrewPill(t *testing.T) {
	pal := palette.Default()
	if got := FormatBrewPill(0, pal); got != "" {
		t.Fatalf("zero outdated = %q", got)
	}
	if got := FormatBrewPill(3, pal); !strings.Contains(got, "🍺 3") || !strings.Contains(got, pal.Yellow) {
		t.Fatalf("3 outdated = %q", got)
	}
	if got := FormatBrewPill(12, pal); !strings.Contains(got, "🍺 12") || !strings.Contains(got, pal.Orange) {
		t.Fatalf("12 outdated = %q", got)
	}
}
