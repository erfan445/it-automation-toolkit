#!/usr/bin/env python3
"""
itkit — IT Automation Toolkit command-line entry point.

A single entry point that dispatches to each tool. Run without arguments to see
available commands.

Examples:
    python main.py health
    python main.py scan 192.168.1.0/24 --ports 22,80,443
    python main.py logs samples/sample_auth.log --threshold 5
    python main.py users samples/new_users.csv --out accounts.csv
    python main.py backup ./mydata --dest ./backups --keep 5
"""

import sys

USAGE = """\
IT Automation Toolkit

Usage: python main.py <command> [options]

Commands:
  health    System health snapshot (CPU, RAM, disk, uptime)
  scan      Discover live hosts and open ports on a subnet
  logs      Analyze an auth log for failed-login / brute-force patterns
  users     Provision user accounts from a CSV of new hires
  backup    Create a timestamped zip backup with retention

Run a command with -h for its own options, e.g.:
  python main.py scan -h
"""


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(USAGE)
        return

    command = sys.argv[1]
    # Hand the remaining args to the chosen module's argparse.
    sys.argv = [f"itkit.{command}"] + sys.argv[2:]

    if command == "health":
        from itkit.system_health import main as run
    elif command == "scan":
        from itkit.network_scan import main as run
    elif command == "logs":
        from itkit.log_analyzer import main as run
    elif command == "users":
        from itkit.user_provisioning import main as run
    elif command == "backup":
        from itkit.backup_tool import main as run
    else:
        print(f"Unknown command: {command}\n")
        print(USAGE)
        sys.exit(1)

    run()


if __name__ == "__main__":
    main()
