"""
network_scan.py — Lightweight host & port discovery using only the standard
library (no admin/root needed, no external packages).

It uses TCP connection attempts rather than ICMP, so it works without elevated
privileges on Windows, macOS and Linux. Useful for confirming which hosts are
up on a subnet and which common services are reachable.

Usage:
    python -m itkit.network_scan 192.168.1.0/24
    python -m itkit.network_scan 192.168.1.0/24 --ports 22,80,443 --timeout 0.3
"""

from __future__ import annotations

import argparse
import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

# A small set of common service ports, used both for host discovery and labels.
COMMON_PORTS = {
    22: "SSH",
    23: "Telnet",
    53: "DNS",
    80: "HTTP",
    443: "HTTPS",
    445: "SMB",
    3389: "RDP",
    3306: "MySQL",
    8080: "HTTP-alt",
}


def check_port(host: str, port: int, timeout: float) -> bool:
    """Return True if a TCP connection to host:port succeeds."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def scan_host(host: str, ports: list[int], timeout: float) -> dict | None:
    """Scan one host. Returns a result dict if any port is open, else None."""
    open_ports = []
    for port in ports:
        if check_port(host, port, timeout):
            open_ports.append(port)
    if open_ports:
        return {
            "host": host,
            "open_ports": [
                {"port": p, "service": COMMON_PORTS.get(p, "unknown")}
                for p in open_ports
            ],
        }
    return None


def scan_network(cidr: str, ports: list[int], timeout: float, workers: int = 100) -> list[dict]:
    """Scan every usable host address in a CIDR range concurrently."""
    network = ipaddress.ip_network(cidr, strict=False)
    hosts = [str(h) for h in network.hosts()]
    results = []

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(scan_host, h, ports, timeout): h for h in hosts}
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)

    results.sort(key=lambda r: ipaddress.ip_address(r["host"]))
    return results


def parse_ports(text: str) -> list[int]:
    return [int(p.strip()) for p in text.split(",") if p.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Discover live hosts and open ports on a subnet.")
    parser.add_argument("cidr", help="Target network in CIDR notation, e.g. 192.168.1.0/24")
    parser.add_argument("--ports", default="22,80,443,445,3389",
                        help="Comma-separated ports to check (default: common services).")
    parser.add_argument("--timeout", type=float, default=0.5, help="Per-port timeout in seconds.")
    args = parser.parse_args()

    ports = parse_ports(args.ports)
    print(f"Scanning {args.cidr} on ports {ports} ...\n")
    results = scan_network(args.cidr, ports, args.timeout)

    if not results:
        print("No responsive hosts found.")
        return

    for r in results:
        services = ", ".join(f"{p['port']}/{p['service']}" for p in r["open_ports"])
        print(f"  {r['host']:<16} -> {services}")
    print(f"\n{len(results)} host(s) responded.")


if __name__ == "__main__":
    main()
