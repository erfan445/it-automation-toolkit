# IT Automation Toolkit

A small collection of **practical, cross-platform Python tools** for everyday IT
work — the kind of repetitive tasks a general IT / helpdesk / junior sysadmin
role runs into constantly. Built to run on the **standard library alone** (one
optional dependency), with a single command-line entry point and unit tests.

> Designed to be read in 60 seconds and run in one command. Every tool prints a
> clean, human-readable report.

---

## Why this project

Instead of five throwaway scripts, this is one coherent toolkit that shows:
- clean, documented, modular Python
- a unified CLI with `argparse`
- input validation and defensive error handling
- unit tests (`unittest`)
- sensible security defaults (e.g. `secrets` for passwords, no admin needed for scanning)

It deliberately spans the three sides of general IT: **support**, **networking**,
and **security**.

---

## The tools

| Command | What it does | IT area |
|---------|--------------|---------|
| `health` | System snapshot: OS, uptime, CPU, RAM, disk, with high-usage alerts | Support / Sysadmin |
| `scan`   | Discovers live hosts and open ports on a subnet (TCP, no root needed) | Networking |
| `logs`   | Parses an auth log for failed logins and flags brute-force IPs | Security |
| `users`  | Turns a CSV of new hires into validated accounts + temp passwords | Helpdesk / Onboarding |
| `backup` | Timestamped zip backups of a folder, with retention + logging | Sysadmin |

---

## Quick start

```bash
# Clone, then (optional) install the one extra dependency
pip install -r requirements.txt

# See all commands
python main.py

# Examples
python main.py health
python main.py scan 192.168.1.0/24 --ports 22,80,443
python main.py logs samples/sample_auth.log --threshold 5
python main.py users samples/new_users.csv --out accounts.csv
python main.py backup ./mydata --dest ./backups --keep 5
```

Each command also accepts `-h` for its own options, e.g. `python main.py scan -h`.

---

## Example output

**Log analyzer** (spotting a brute-force source):
```
=== Auth Log Analysis ===
Lines scanned        : 13
Failed logins        : 10
Successful logins    : 3

Top source IPs (failed):
  198.51.100.23    7 attempts
  203.0.113.77     2 attempts

!!! Possible brute force (>= 5 failures) !!!
  - 198.51.100.23 (7 failed attempts)
```

**User provisioning** (validation + username generation):
```
Valid accounts : 4
Skipped rows   : 2
  jdoe           John Doe               IT-Staff
  ssmith         Sarah Smith            Sales-Team

Rows needing attention:
  row 5: missing last_name
  row 6: invalid email 'not-an-email'
```

---

## Project structure

```
it-automation-toolkit/
├── main.py                 # Unified CLI entry point
├── requirements.txt
├── itkit/                  # The tools (importable package)
│   ├── system_health.py
│   ├── network_scan.py
│   ├── log_analyzer.py
│   ├── user_provisioning.py
│   └── backup_tool.py
├── samples/                # Demo data so it runs out of the box
│   ├── sample_auth.log
│   └── new_users.csv
└── tests/
    └── test_toolkit.py
```

---

## Running the tests

```bash
python -m unittest discover -s tests -t .
```

---

## Notes
- The network scanner uses TCP connection tests, so it needs **no admin/root**
  and runs identically on Windows, macOS and Linux. Only scan networks you are
  authorized to test.
- Sample IPs use documentation ranges (RFC 5737); sample data is fictional.

## License
MIT — see [LICENSE](LICENSE).
