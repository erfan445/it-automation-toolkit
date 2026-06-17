"""
log_analyzer.py — Parse a Linux-style auth log and surface security signals:
failed logins, top offending IP addresses, and possible brute-force sources.

Standard library only. Designed to be easy to point at /var/log/auth.log or any
copy of one (a sample is included in samples/sample_auth.log).

Usage:
    python -m itkit.log_analyzer samples/sample_auth.log
    python -m itkit.log_analyzer samples/sample_auth.log --threshold 5
"""

from __future__ import annotations

import argparse
import re
from collections import Counter

# Matches lines like:
#   Failed password for invalid user admin from 192.0.2.10 port 51244 ssh2
#   Failed password for root from 198.51.100.23 port 41122 ssh2
FAILED_RE = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\d+\.\d+\.\d+\.\d+)")
ACCEPTED_RE = re.compile(r"Accepted password for (\S+) from (\d+\.\d+\.\d+\.\d+)")


def analyze(path: str) -> dict:
    failed_by_ip: Counter = Counter()
    failed_by_user: Counter = Counter()
    accepted_by_user: Counter = Counter()
    total_lines = 0

    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            total_lines += 1
            m = FAILED_RE.search(line)
            if m:
                user, ip = m.group(1), m.group(2)
                failed_by_user[user] += 1
                failed_by_ip[ip] += 1
                continue
            a = ACCEPTED_RE.search(line)
            if a:
                accepted_by_user[a.group(1)] += 1

    return {
        "total_lines": total_lines,
        "total_failed": sum(failed_by_ip.values()),
        "total_accepted": sum(accepted_by_user.values()),
        "failed_by_ip": failed_by_ip,
        "failed_by_user": failed_by_user,
        "accepted_by_user": accepted_by_user,
    }


def suspicious_ips(stats: dict, threshold: int) -> list[tuple[str, int]]:
    """IPs whose failed-login count meets or exceeds the brute-force threshold."""
    return [(ip, n) for ip, n in stats["failed_by_ip"].most_common() if n >= threshold]


def render(stats: dict, threshold: int) -> str:
    lines = [
        "=== Auth Log Analysis ===",
        f"Lines scanned        : {stats['total_lines']}",
        f"Failed logins        : {stats['total_failed']}",
        f"Successful logins    : {stats['total_accepted']}",
        "",
        "Top source IPs (failed):",
    ]
    for ip, n in stats["failed_by_ip"].most_common(5):
        lines.append(f"  {ip:<16} {n} attempts")

    lines.append("\nTop targeted usernames:")
    for user, n in stats["failed_by_user"].most_common(5):
        lines.append(f"  {user:<16} {n} attempts")

    flagged = suspicious_ips(stats, threshold)
    lines.append("")
    if flagged:
        lines.append(f"!!! Possible brute force (>= {threshold} failures) !!!")
        for ip, n in flagged:
            lines.append(f"  - {ip} ({n} failed attempts)")
    else:
        lines.append(f"No IP reached the brute-force threshold of {threshold}.")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze an auth log for failed-login patterns.")
    parser.add_argument("logfile", help="Path to the auth log file.")
    parser.add_argument("--threshold", type=int, default=5,
                        help="Failed attempts from one IP to flag as brute force (default 5).")
    args = parser.parse_args()

    stats = analyze(args.logfile)
    print(render(stats, args.threshold))


if __name__ == "__main__":
    main()
