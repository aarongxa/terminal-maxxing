package doctor

import "testing"

func TestVerGE(t *testing.T) {
	cases := []struct {
		a, b string
		want bool
	}{
		{"0.75.0", "0.48", true},
		{"0.38", "0.48", false},
		{"3.8", "3.4", true},
		{"3.3a", "3.4", false},
		{"5.3.20", "5", true},
		{"3.2.57", "5", false},
		{"1.8.2", "1.7", true},
		{"1.6", "1.7", false},
		{"0.12.6", "0.11.0", true},
	}
	for _, tc := range cases {
		if got := VerGE(tc.a, tc.b); got != tc.want {
			t.Errorf("VerGE(%q, %q) = %v, want %v", tc.a, tc.b, got, tc.want)
		}
	}
}
