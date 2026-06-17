"""
system_health.py — Quick health snapshot of the machine it runs on.

Reports OS info, uptime, CPU, memory and disk usage. Uses `psutil` when it is
installed for accurate metrics, and falls back to the standard library so the
script still produces useful output on a bare system.

Usage:
    python -m itkit.system_health
    python -m itkit.system_health --json
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import time
from datetime import timedelta

try:
    import psutil  # type: ignore
    HAVE_PSUTIL = True
except ImportError:
    HAVE_PSUTIL = False


def _bytes_to_gb(value: int) -> float:
    return round(value / (1024 ** 3), 2)


def collect() -> dict:
    """Gather a dictionary of system health metrics."""
    info: dict = {
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "architecture": platform.machine(),
        "python": platform.python_version(),
    }

    # Disk usage works everywhere via the standard library.
    total, used, free = shutil.disk_usage("/")
    info["disk"] = {
        "total_gb": _bytes_to_gb(total),
        "used_gb": _bytes_to_gb(used),
        "free_gb": _bytes_to_gb(free),
        "used_percent": round(used / total * 100, 1),
    }

    if HAVE_PSUTIL:
        info["cpu_percent"] = psutil.cpu_percent(interval=0.5)
        info["cpu_cores"] = psutil.cpu_count(logical=True)
        mem = psutil.virtual_memory()
        info["memory"] = {
            "total_gb": _bytes_to_gb(mem.total),
            "used_gb": _bytes_to_gb(mem.used),
            "used_percent": mem.percent,
        }
        uptime_seconds = int(time.time() - psutil.boot_time())
        info["uptime"] = str(timedelta(seconds=uptime_seconds))
    else:
        info["note"] = "Install psutil for CPU, memory and uptime metrics."

    return info


def warnings(info: dict) -> list[str]:
    """Return a list of plain-language alerts based on simple thresholds."""
    alerts = []
    if info["disk"]["used_percent"] >= 90:
        alerts.append(f"Disk usage high: {info['disk']['used_percent']}%")
    if info.get("cpu_percent", 0) >= 90:
        alerts.append(f"CPU usage high: {info['cpu_percent']}%")
    mem_pct = info.get("memory", {}).get("used_percent", 0)
    if mem_pct >= 90:
        alerts.append(f"Memory usage high: {mem_pct}%")
    return alerts


def render(info: dict) -> str:
    lines = [
        "=== System Health Report ===",
        f"Hostname     : {info['hostname']}",
        f"OS           : {info['os']} ({info['architecture']})",
        f"Python       : {info['python']}",
    ]
    if "uptime" in info:
        lines.append(f"Uptime       : {info['uptime']}")
    if "cpu_percent" in info:
        lines.append(f"CPU usage    : {info['cpu_percent']}% across {info['cpu_cores']} cores")
    if "memory" in info:
        m = info["memory"]
        lines.append(f"Memory       : {m['used_gb']}/{m['total_gb']} GB ({m['used_percent']}%)")
    d = info["disk"]
    lines.append(f"Disk (/)     : {d['used_gb']}/{d['total_gb']} GB ({d['used_percent']}%)")

    alerts = warnings(info)
    if alerts:
        lines.append("\n!!! ALERTS !!!")
        lines.extend(f"  - {a}" for a in alerts)
    else:
        lines.append("\nStatus       : OK — no thresholds exceeded.")
    if "note" in info:
        lines.append(f"\nNote: {info['note']}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Report system health.")
    parser.add_argument("--json", action="store_true", help="Output raw JSON.")
    args = parser.parse_args()

    info = collect()
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        print(render(info))


if __name__ == "__main__":
    main()
