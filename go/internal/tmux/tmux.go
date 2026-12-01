package tmux

import (
	"context"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"time"
)

// HasServer reports whether a tmux server is currently reachable.
func HasServer() bool {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	return exec.CommandContext(ctx, "tmux", "list-sessions").Run() == nil
}

// GetOption reads a global tmux option value (`tmux show -gqv <name>`).
func GetOption(name string) string {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "tmux", "show", "-gqv", name).Output()
	if err != nil {
		return ""
	}
	return strings.TrimSpace(string(out))
}

// Display runs `tmux display -p <format>`.
func Display(format string) string {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "tmux", "display", "-p", format).Output()
	if err != nil {
		return ""
	}
	return strings.TrimSpace(string(out))
}

// BatchSetOptions sets multiple global tmux options in a single tmux invocation.
func BatchSetOptions(opts map[string]string) error {
	if len(opts) == 0 {
		return nil
	}
	var args []string
	first := true
	for k, v := range opts {
		if !first {
			args = append(args, ";")
		}
		first = false
		args = append(args, "set-option", "-gq", k, v)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	return exec.CommandContext(ctx, "tmux", args...).Run()
}

// UnsetOptions removes multiple global tmux options in one invocation.
func UnsetOptions(names ...string) error {
	if len(names) == 0 {
		return nil
	}
	var args []string
	for i, k := range names {
		if i > 0 {
			args = append(args, ";")
		}
		args = append(args, "set-option", "-gu", k)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	return exec.CommandContext(ctx, "tmux", args...).Run()
}

// RefreshStatus asks tmux to redraw the status line.
func RefreshStatus() {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	_ = exec.CommandContext(ctx, "tmux", "refresh-client", "-S").Run()
}

// FileLock holds an exclusive advisory flock on a lockfile.
type FileLock struct {
	file *os.File
	path string
}

// AcquireLock tries to acquire a non-blocking exclusive flock on path.
// Returns (nil, nil) if another process already holds the lock.
func AcquireLock(path string) (*FileLock, error) {
	if err := os.MkdirAll(filepath.Dir(path), 0o700); err != nil {
		return nil, err
	}
	f, err := os.OpenFile(path, os.O_CREATE|os.O_RDWR, 0o600)
	if err != nil {
		return nil, err
	}
	if err := syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err != nil {
		_ = f.Close()
		if errors.Is(err, syscall.EWOULDBLOCK) || errors.Is(err, syscall.EAGAIN) {
			return nil, nil
		}
		return nil, err
	}
	_ = f.Truncate(0)
	_, _ = f.Seek(0, 0)
	_, _ = fmt.Fprintf(f, "%d\n", os.Getpid())
	_ = f.Sync()
	return &FileLock{file: f, path: path}, nil
}

// IsLocked reports whether another process holds the lock at path, plus its PID if readable.
func IsLocked(path string) (bool, string) {
	f, err := os.OpenFile(path, os.O_RDONLY, 0o600)
	if err != nil {
		return false, ""
	}
	defer f.Close()
	if err := syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err != nil {
		if errors.Is(err, syscall.EWOULDBLOCK) || errors.Is(err, syscall.EAGAIN) {
			b, _ := os.ReadFile(path)
			return true, strings.TrimSpace(string(b))
		}
		return false, ""
	}
	_ = syscall.Flock(int(f.Fd()), syscall.LOCK_UN)
	return false, ""
}

// Release unlocks and closes the lockfile.
func (l *FileLock) Release() {
	if l == nil || l.file == nil {
		return
	}
	_ = syscall.Flock(int(l.file.Fd()), syscall.LOCK_UN)
	_ = l.file.Close()
	l.file = nil
}
