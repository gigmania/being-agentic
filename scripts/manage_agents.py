#!/usr/bin/env python3
"""Install, inspect, or remove Agent Engineering Team custom agents safely."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import tomllib
from datetime import datetime, timezone


REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = REPO_ROOT / "custom-agents"
VERSION_FILE = REPO_ROOT / "VERSION"
RECORD_NAME = ".agent-engineering-team-install.json"
BACKUP_DIR_NAME = "agent-engineering-team-backups"


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def read_record(path: Path) -> dict:
    if not path.exists():
        return {"files": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        raise ValueError(f"Invalid installation record: {path}")
    return data


def atomic_write(path: Path, data: bytes, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary_name, mode)
        os.replace(temporary_name, path)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def source_agents() -> list[Path]:
    agents = sorted(SOURCE_DIR.glob("*.toml"))
    if not agents:
        raise ValueError(f"No custom agents found in {SOURCE_DIR}")
    names: set[str] = set()
    for path in agents:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        for key in ("name", "description", "developer_instructions"):
            if not isinstance(data.get(key), str) or not data[key].strip():
                raise ValueError(f"{path}: missing non-empty {key}")
        if data["name"] in names:
            raise ValueError(f"Duplicate agent name: {data['name']}")
        names.add(data["name"])
    return agents


def install(codex_home: Path, *, dry_run: bool, replace: bool) -> int:
    target_dir = codex_home / "agents"
    record_path = codex_home / RECORD_NAME
    old_record = read_record(record_path)
    old_files = old_record.get("files", {})
    agents = source_agents()
    source_names = {path.name for path in agents}
    conflicts: list[Path] = []

    for source in agents:
        destination = target_dir / source.name
        if not destination.exists() or digest_file(destination) == digest_file(source):
            continue
        prior = old_files.get(source.name)
        managed_unchanged = prior and prior.get("sha256") == digest_file(destination)
        if not managed_unchanged:
            conflicts.append(destination)

    if conflicts and not replace:
        for path in conflicts:
            print(f"conflict: {path}", file=sys.stderr)
        print("Refusing to overwrite unknown or user-modified files; review them and rerun with --replace.", file=sys.stderr)
        return 2

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    new_files: dict[str, dict[str, str | None]] = {}

    for source in agents:
        destination = target_dir / source.name
        source_data = source.read_bytes()
        source_hash = digest_bytes(source_data)
        prior = old_files.get(source.name, {})
        backup = prior.get("backup")

        if destination.exists() and digest_file(destination) != source_hash:
            managed_unchanged = prior.get("sha256") == digest_file(destination)
            if not managed_unchanged:
                backup_path = codex_home / BACKUP_DIR_NAME / timestamp / source.name
                print(f"backup: {destination} -> {backup_path}")
                if not dry_run:
                    backup_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(destination, backup_path)
                backup = str(backup_path)

        action = "unchanged" if destination.exists() and digest_file(destination) == source_hash else "install"
        print(f"{action}: {destination}")
        if action == "install" and not dry_run:
            atomic_write(destination, source_data)
        new_files[source.name] = {"sha256": source_hash, "backup": backup}

    stale_names = sorted(set(old_files) - source_names)
    for name in stale_names:
        destination = target_dir / name
        prior = old_files[name]
        if destination.exists() and digest_file(destination) == prior.get("sha256"):
            print(f"remove stale managed agent: {destination}")
            if not dry_run:
                destination.unlink()
        elif destination.exists():
            print(f"preserve modified stale agent: {destination}", file=sys.stderr)
            new_files[name] = prior

    record = {
        "schema_version": 1,
        "project": "agent-engineering-team",
        "version": VERSION_FILE.read_text(encoding="utf-8").strip(),
        "source": str(REPO_ROOT),
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "files": new_files,
    }
    print(f"record: {record_path}")
    if not dry_run:
        atomic_write(record_path, (json.dumps(record, indent=2, sort_keys=True) + "\n").encode())
    return 0


def status(codex_home: Path) -> int:
    record_path = codex_home / RECORD_NAME
    if not record_path.exists():
        print("not installed")
        return 1
    record = read_record(record_path)
    target_dir = codex_home / "agents"
    drift = False
    print(f"installed version: {record.get('version', 'unknown')}")
    for name, metadata in sorted(record["files"].items()):
        destination = target_dir / name
        if not destination.exists():
            state = "missing"
            drift = True
        elif digest_file(destination) != metadata.get("sha256"):
            state = "modified"
            drift = True
        else:
            state = "ok"
        print(f"{state}: {destination}")
    return 2 if drift else 0


def uninstall(codex_home: Path, *, dry_run: bool) -> int:
    record_path = codex_home / RECORD_NAME
    if not record_path.exists():
        print("not installed")
        return 0
    record = read_record(record_path)
    target_dir = codex_home / "agents"
    unresolved: dict[str, dict] = {}

    for name, metadata in sorted(record["files"].items()):
        destination = target_dir / name
        if destination.exists() and digest_file(destination) != metadata.get("sha256"):
            print(f"preserve modified installed agent: {destination}", file=sys.stderr)
            unresolved[name] = metadata
            continue
        if destination.exists():
            print(f"remove: {destination}")
            if not dry_run:
                destination.unlink()
        backup_value = metadata.get("backup")
        if backup_value:
            backup = Path(backup_value)
            if backup.exists():
                print(f"restore: {backup} -> {destination}")
                if not dry_run:
                    atomic_write(destination, backup.read_bytes(), backup.stat().st_mode & 0o777)
                    backup.unlink()

    if unresolved:
        print(f"installation record retained for {len(unresolved)} unresolved file(s)", file=sys.stderr)
        if not dry_run:
            record["files"] = unresolved
            atomic_write(record_path, (json.dumps(record, indent=2, sort_keys=True) + "\n").encode())
        return 2

    print(f"remove record: {record_path}")
    if not dry_run:
        record_path.unlink(missing_ok=True)
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=("install", "status", "uninstall"), help="operation to perform"
    )
    default_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    parser.add_argument("--codex-home", type=Path, default=default_home, help="Codex home directory")
    parser.add_argument("--dry-run", action="store_true", help="print actions without changing files")
    parser.add_argument("--replace", action="store_true", help="back up and replace conflicting agent files")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    codex_home = args.codex_home.expanduser().resolve()
    if args.command == "install":
        return install(codex_home, dry_run=args.dry_run, replace=args.replace)
    if args.replace:
        print("--replace is valid only with install", file=sys.stderr)
        return 2
    if args.command == "status":
        if args.dry_run:
            print("--dry-run is not applicable to status", file=sys.stderr)
            return 2
        return status(codex_home)
    return uninstall(codex_home, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())

