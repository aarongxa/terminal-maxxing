package main

import (
	"fmt"
	"os"

	"github.com/aarongxa/terminal-maxxing/go/internal/aggregate"
	"github.com/aarongxa/terminal-maxxing/go/internal/clip"
	"github.com/aarongxa/terminal-maxxing/go/internal/daemon"
	"github.com/aarongxa/terminal-maxxing/go/internal/doctor"
)

const version = "0.2.0"

func usage() {
	fmt.Print(`tm-core — compiled Go companion engine for terminal-maxxing

Usage:
  tm-core daemon [--once | --status]                background tmux status-bar poller (Claude, alerts, K8s, watches, Cloudflare)
  tm-core doctor [-n] [-q]                          parallel setup health check (-n offline, -q problems only)
  tm-core clip <daemon | status>                    native Go encrypted tmux clipboard collector
  tm-core what-changed [-s 2h] [-e WHEN] [-q Q] [-p] parallel UTC change timeline (git, GitHub, Cloudflare, pickers)
  tm-core brief [-s 18h] [-p]                       parallel status brief (AI agents, Cloudflare, Git/GitHub, shift notes)
  tm-core version                                   print version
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
			case "--refresh-brew":
				opts.RefreshBrew = true
			case "--status":
				if running, pid := daemon.Status(); running {
					fmt.Printf("running (pid %s)\n", pid)
					os.Exit(0)
				}
				fmt.Println("stopped")
				os.Exit(1)
			case "-h", "--help":
				fmt.Println("Usage: tm-core daemon [--once | --refresh-brew | --status]")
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

	case "clip":
		sub := ""
		if len(os.Args) >= 3 {
			sub = os.Args[2]
		}
		switch sub {
		case "daemon":
			if err := clip.RunDaemon(); err != nil {
				fmt.Fprintf(os.Stderr, "tm-core clip daemon: %v\n", err)
				os.Exit(1)
			}
		case "status":
			os.Exit(clip.Status())
		case "-h", "--help", "":
			fmt.Println("Usage: tm-core clip <daemon | status>")
		default:
			fmt.Fprintf(os.Stderr, "tm-core clip: unknown subcommand %q\n", sub)
			os.Exit(2)
		}

	case "what-changed":
		var opts aggregate.WhatChangedOptions
		args := os.Args[2:]
		for i := 0; i < len(args); i++ {
			switch args[i] {
			case "-s":
				if i+1 < len(args) {
					i++
					opts.Before = args[i]
				}
			case "-a":
				if i+1 < len(args) {
					i++
					opts.After = args[i]
				}
			case "-e":
				if i+1 < len(args) {
					i++
					opts.At = args[i]
				}
			case "-q":
				if i+1 < len(args) {
					i++
					opts.Query = args[i]
				}
			case "-p", "--plain":
				opts.Plain = true
			case "-h", "--help":
				fmt.Println("Usage: tm-core what-changed [-s 2h] [-a 15m] [-e WHEN] [-q WORDS] [-p]")
				return
			}
		}
		os.Exit(aggregate.RunWhatChanged(opts))

	case "brief":
		var opts aggregate.BriefOptions
		args := os.Args[2:]
		for i := 0; i < len(args); i++ {
			switch args[i] {
			case "-s":
				if i+1 < len(args) {
					i++
					opts.Since = args[i]
				}
			case "-p", "--plain":
				opts.Plain = true
			case "-h", "--help":
				fmt.Println("Usage: tm-core brief [-s 18h] [-p]")
				return
			}
		}
		os.Exit(aggregate.RunBrief(opts))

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
