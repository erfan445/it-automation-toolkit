"""
backup_tool.py — Create timestamped zip backups of a folder, with retention.

Keeps the most recent N backups and deletes older ones, and writes a small log
line for each run. A practical sysadmin task done safely. Standard library only.

Usage:
    python -m itkit.backup_tool ./mydata --dest ./backups
    python -m itkit.backup_tool ./mydata --dest ./backups --keep 5
"""

from __future__ import annotations

import argparse
import datetime as dt
import zipfile
from pathlib import Path


def create_backup(source: Path, dest: Path) -> Path:
    """Zip the source directory into dest with a timestamped filename."""
    if not source.exists():
        raise FileNotFoundError(f"Source not found: {source}")
    dest.mkdir(parents=True, exist_ok=True)

    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    archive = dest / f"{source.name}_backup_{stamp}.zip"

    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in source.rglob("*"):
            if file.is_file():
                zf.write(file, file.relative_to(source.parent))
    return archive


def apply_retention(source_name: str, dest: Path, keep: int) -> list[Path]:
    """Delete old backups for this source, keeping only the newest `keep`."""
    pattern = f"{source_name}_backup_*.zip"
    backups = sorted(dest.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    removed = []
    for old in backups[keep:]:
        old.unlink()
        removed.append(old)
    return removed


def log_run(dest: Path, message: str) -> None:
    line = f"{dt.datetime.now().isoformat(timespec='seconds')}  {message}\n"
    with open(dest / "backup.log", "a", encoding="utf-8") as fh:
        fh.write(line)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a timestamped zip backup with retention.")
    parser.add_argument("source", help="Folder to back up.")
    parser.add_argument("--dest", default="./backups", help="Where to store backups.")
    parser.add_argument("--keep", type=int, default=7, help="How many backups to retain.")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    dest = Path(args.dest).resolve()

    archive = create_backup(source, dest)
    size_mb = round(archive.stat().st_size / (1024 ** 2), 2)
    removed = apply_retention(source.name, dest, args.keep)

    msg = f"Backed up '{source.name}' -> {archive.name} ({size_mb} MB); removed {len(removed)} old archive(s)."
    log_run(dest, msg)

    print("=== Backup Complete ===")
    print(f"Archive : {archive}")
    print(f"Size    : {size_mb} MB")
    print(f"Retained: newest {args.keep}; removed {len(removed)} old.")
    print(f"Log     : {dest / 'backup.log'}")


if __name__ == "__main__":
    main()
