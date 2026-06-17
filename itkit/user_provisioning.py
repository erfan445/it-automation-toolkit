"""
user_provisioning.py — Turn a CSV of new hires into ready-to-create accounts.

Validates each row, generates a standard username (first initial + last name),
assigns a department-based group, and creates a strong temporary password.
Outputs a clean report plus an accounts CSV an admin could hand off.

This mirrors a very common helpdesk/onboarding task. Standard library only.

CSV input columns: first_name,last_name,department,email
A sample is provided in samples/new_users.csv.

Usage:
    python -m itkit.user_provisioning samples/new_users.csv
    python -m itkit.user_provisioning samples/new_users.csv --out accounts.csv
"""

from __future__ import annotations

import argparse
import csv
import re
import secrets
import string

DEPT_GROUPS = {
    "it": "IT-Staff",
    "hr": "HR-Staff",
    "sales": "Sales-Team",
    "finance": "Finance-Team",
    "support": "Support-Team",
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def make_username(first: str, last: str, taken: set[str]) -> str:
    base = (first[:1] + last).lower()
    base = re.sub(r"[^a-z0-9]", "", base)
    username = base
    counter = 1
    while username in taken:
        counter += 1
        username = f"{base}{counter}"
    taken.add(username)
    return username


def make_password(length: int = 14) -> str:
    """Generate a strong temporary password with mixed character classes."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    while True:
        pwd = "".join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.islower() for c in pwd) and any(c.isupper() for c in pwd)
                and any(c.isdigit() for c in pwd) and any(c in "!@#$%^&*" for c in pwd)):
            return pwd


def validate_row(row: dict) -> list[str]:
    errors = []
    if not row.get("first_name", "").strip():
        errors.append("missing first_name")
    if not row.get("last_name", "").strip():
        errors.append("missing last_name")
    email = row.get("email", "").strip()
    if email and not EMAIL_RE.match(email):
        errors.append(f"invalid email '{email}'")
    return errors


def process(path: str) -> tuple[list[dict], list[dict]]:
    accounts, problems = [], []
    taken: set[str] = set()

    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for i, row in enumerate(reader, start=2):  # row 1 is the header
            errors = validate_row(row)
            if errors:
                problems.append({"row": i, "data": row, "errors": errors})
                continue
            first = row["first_name"].strip()
            last = row["last_name"].strip()
            dept = row.get("department", "").strip().lower()
            accounts.append({
                "username": make_username(first, last, taken),
                "full_name": f"{first} {last}",
                "department": dept or "unassigned",
                "group": DEPT_GROUPS.get(dept, "General-Staff"),
                "email": row.get("email", "").strip(),
                "temp_password": make_password(),
            })
    return accounts, problems


def write_accounts(accounts: list[dict], out_path: str) -> None:
    fields = ["username", "full_name", "department", "group", "email", "temp_password"]
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(accounts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Provision user accounts from a CSV of new hires.")
    parser.add_argument("csvfile", help="Input CSV (first_name,last_name,department,email).")
    parser.add_argument("--out", help="Optional path to write the accounts CSV.")
    args = parser.parse_args()

    accounts, problems = process(args.csvfile)

    print(f"=== User Provisioning ===")
    print(f"Valid accounts : {len(accounts)}")
    print(f"Skipped rows   : {len(problems)}\n")

    for acc in accounts:
        print(f"  {acc['username']:<14} {acc['full_name']:<22} {acc['group']}")

    if problems:
        print("\nRows needing attention:")
        for p in problems:
            print(f"  row {p['row']}: {', '.join(p['errors'])}")

    if args.out:
        write_accounts(accounts, args.out)
        print(f"\nAccounts written to {args.out}")
    else:
        print("\n(Use --out accounts.csv to export, including temporary passwords.)")


if __name__ == "__main__":
    main()
