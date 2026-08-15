#!/usr/bin/env python3
"""Install, inspect, or remove Agent Engineering Team custom agents safely."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import tomllib
from datetime import datetime, timezone


REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = REPO_ROOT / "custom-agents"
VERSION_FILE = REPO_ROOT / "VERSION"
RECORD_NAME = ".agent-engineering-team-install.json"
BACKUP_DIR_NAME = "agent-engineering-team-backups"
LOCK_NAME = ".agent-engineering-team.lock"
AGENT_FILE_PATTERN = re.compile(r"^aet-[a-z0-9]+(?:-[a-z0-9]+)*\.toml$")
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def is_within(path: Path, directory: Path) -> bool:
    try:
        path.relative_to(directory)
        return True
    except ValueError:
        return False


def managed_destination(target_dir: Path, name: str) -> Path:
    if not AGENT_FILE_PATTERN.fullmatch(name) or Path(name).name != name:
        raise ValueError(f"Unsafe managed agent filename in installation record: {name!r}")
    destination = target_dir / name
    if destination.parent.resolve() != target_dir.resolve():
        raise ValueError(f"Managed agent path escapes target directory: {name!r}")
    return destination


def read_record(path: Path, codex_home: Path) -> dict:
    if not path.exists():
        return {"files": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        raise ValueError(f"Invalid installation record: {path}")
    if data.get("schema_version") != 1 or data.get("project") != "agent-engineering-team":
        raise ValueError(f"Unexpected installation record owner or schema: {path}")
    backup_root = (codex_home / BACKUP_DIR_NAME).resolve()
    for name, metadata in data["files"].items():
        managed_destination(codex_home / "agents", name)
        hash_value = metadata.get("sha256") if isinstance(metadata, dict) else None
        if not isinstance(hash_value, str) or not SHA256_PATTERN.fullmatch(hash_value):
            raise ValueError(f"Invalid hash metadata for managed agent: {name!r}")
        backup_value = metadata.get("backup")
        if backup_value is None:
            continue
        if not isinstance(backup_value, str):
            raise ValueError(f"Invalid backup metadata for managed agent: {name!r}")
        backup = Path(backup_value)
        resolved_backup = backup.resolve(strict=False)
        if (
            not backup.is_absolute()
            or not is_within(resolved_backup, backup_root)
            or resolved_backup.name != name
        ):
            raise ValueError(f"Backup path escapes managed backup directory: {backup_value!r}")
    return data


@contextmanager
def lifecycle_lock(codex_home: Path, timeout_seconds: float):
    """Serialize multi-file lifecycle operations with an OS-released file lock."""
    codex_home.mkdir(parents=True, exist_ok=True)
    lock_path = codex_home / LOCK_NAME
    handle = lock_path.open("a+b")
    deadline = time.monotonic() + timeout_seconds
    locked = False
    try:
        while not locked:
            try:
                if os.name == "nt":
                    import msvcrt

                    handle.seek(0, os.SEEK_END)
                    if handle.tell() == 0:
                        handle.write(b"0")
                        handle.flush()
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except OSError as error:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out waiting for lifecycle lock: {lock_path}") from error
                time.sleep(0.05)
        yield
    finally:
        if locked:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        handle.close()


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
    old_record = read_record(record_path, codex_home)
    old_files = old_record.get("files", {})
    agents = source_agents()
    source_names = {path.name for path in agents}
    conflicts: list[Path] = []

    for source in agents:
        destination = managed_destination(target_dir, source.name)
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

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    new_files: dict[str, dict[str, str | None]] = {}

    for source in agents:
        destination = managed_destination(target_dir, source.name)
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
        destination = managed_destination(target_dir, name)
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
    record = read_record(record_path, codex_home)
    target_dir = codex_home / "agents"
    drift = False
    print(f"installed version: {record.get('version', 'unknown')}")
    for name, metadata in sorted(record["files"].items()):
        destination = managed_destination(target_dir, name)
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
    record = read_record(record_path, codex_home)
    target_dir = codex_home / "agents"
    unresolved: dict[str, dict] = {}

    for name, metadata in sorted(record["files"].items()):
        destination = managed_destination(target_dir, name)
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
    parser.add_argument(
        "--lock-timeout",
        type=float,
        default=10.0,
        help="seconds to wait for another lifecycle operation (default: 10)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    codex_home = args.codex_home.expanduser().resolve()
    if args.lock_timeout < 0:
        print("--lock-timeout must be non-negative", file=sys.stderr)
        return 2
    try:
        if args.command == "install":
            guard = nullcontext() if args.dry_run else lifecycle_lock(codex_home, args.lock_timeout)
            with guard:
                return install(codex_home, dry_run=args.dry_run, replace=args.replace)
        if args.replace:
            print("--replace is valid only with install", file=sys.stderr)
            return 2
        if args.command == "status":
            if args.dry_run:
                print("--dry-run is not applicable to status", file=sys.stderr)
                return 2
            return status(codex_home)
        guard = nullcontext() if args.dry_run else lifecycle_lock(codex_home, args.lock_timeout)
        with guard:
            return uninstall(codex_home, dry_run=args.dry_run)
    except (json.JSONDecodeError, TimeoutError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
