package aggregate

import (
	"testing"
	"time"
)

func TestParseDuration(t *testing.T) {
	cases := map[string]time.Duration{
		"30m": 30 * time.Minute,
		"2h":  2 * time.Hour,
		"1d":  24 * time.Hour,
		"3d":  72 * time.Hour,
	}
	for in, want := range cases {
		got, err := ParseDuration(in)
		if err != nil || got != want {
			t.Errorf("ParseDuration(%q) = %v, %v; want %v", in, got, err, want)
		}
	}
	if _, err := ParseDuration("bogus"); err == nil {
		t.Error("expected error for bogus duration")
	}
}

func TestParseMoment(t *testing.T) {
	now := time.Date(2026, 12, 1, 12, 0, 0, 0, time.UTC)
	got, err := ParseMoment("", now)
	if err != nil || !got.Equal(now) {
		t.Fatalf("empty moment = %v, %v", got, err)
	}
	got, err = ParseMoment("1700000000", now)
	if err != nil || got.Unix() != 1700000000 {
		t.Fatalf("epoch moment = %v, %v", got, err)
	}
	got, err = ParseMoment("2026-12-01T10:30:00Z", now)
	if err != nil || got.UTC().Hour() != 10 || got.UTC().Minute() != 30 {
		t.Fatalf("RFC3339 moment = %v, %v", got, err)
	}
}
