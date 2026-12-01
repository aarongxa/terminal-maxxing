package main

import (
	"fmt"
	"os"

	"github.com/aarongxa/terminal-maxxing/go/internal/daemon"
	"github.com/aarongxa/terminal-maxxing/go/internal/doctor"
)

const version = "0.1.0"

func usage() {
	fmt.Print(`tm-core — compiled Go companion engine for terminal-maxxing

Usage:
  tm-core daemon [--once | --status]   background tmux status-bar poller (0 forks per tick)
  tm-core doctor [-n] [-q]             parallel setup health check (-n offline, -q problems only)
  tm-core version                      print version
`)
}

func main() {
	if len(os.Args) < 2 {
		usage()
		os.Exit(1)
	}
	switch os.Args[1] {
	case "daemon":
		var opts daemon.Options
		for _, a := range os.Args[2:] {
			switch a {
			case "--once":
				opts.Once = true
			case "--status":
				if running, pid := daemon.Status(); running {
					fmt.Printf("running (pid %s)\n", pid)
					os.Exit(0)
				}
				fmt.Println("stopped")
				os.Exit(1)
			case "-h", "--help":
				fmt.Println("Usage: tm-core daemon [--once | --status]")
				return
			default:
				fmt.Fprintf(os.Stderr, "tm-core daemon: unknown flag %q\n", a)
				os.Exit(2)
			}
		}
		if err := daemon.Run(opts); err != nil {
			fmt.Fprintf(os.Stderr, "tm-core daemon: %v\n", err)
			os.Exit(1)
		}
	case "doctor":
		var opts doctor.Options
		for _, a := range os.Args[2:] {
			switch a {
			case "-n", "--offline":
				opts.Offline = true
			case "-q", "--quiet":
				opts.Quiet = true
			case "-h", "--help":
				fmt.Println("Usage: tm-core doctor [-n] [-q]")
				return
			default:
				fmt.Fprintf(os.Stderr, "tm-core doctor: unknown flag %q\n", a)
				os.Exit(2)
			}
		}
		os.Exit(doctor.Run(opts))
	case "version", "-v", "--version":
		fmt.Printf("tm-core %s\n", version)
	case "-h", "--help", "help":
		usage()
	default:
		fmt.Fprintf(os.Stderr, "tm-core: unknown command %q\n", os.Args[1])
		usage()
		os.Exit(2)
	}
}
