from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "manage_agents.py"
SOURCE_COUNT = len(list((ROOT / "custom-agents").glob("*.toml")))


class AgentManagerTests(unittest.TestCase):
    def run_manager(self, home: Path, *args: str, expected: int = 0) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args, "--codex-home", str(home)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
        return result

    def test_clean_install_status_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.run_manager(home, "install")
            self.assertEqual(SOURCE_COUNT, len(list((home / "agents").glob("*.toml"))))
            self.run_manager(home, "status")
            record = json.loads((home / ".agent-engineering-team-install.json").read_text())
            self.assertEqual(SOURCE_COUNT, len(record["files"]))
            self.run_manager(home, "uninstall")
            self.assertFalse((home / ".agent-engineering-team-install.json").exists())
            self.assertEqual([], list((home / "agents").glob("*.toml")))

    def test_conflict_requires_replace_and_is_restored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            conflict = home / "agents" / "aet-code-mapper.toml"
            conflict.parent.mkdir(parents=True)
            original = b'name = "personal_agent"\n'
            conflict.write_bytes(original)
            self.run_manager(home, "install", expected=2)
            self.assertEqual(original, conflict.read_bytes())
            self.run_manager(home, "install", "--replace")
            self.assertNotEqual(original, conflict.read_bytes())
            self.run_manager(home, "uninstall")
            self.assertEqual(original, conflict.read_bytes())

    def test_modified_installed_file_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.run_manager(home, "install")
            target = home / "agents" / "aet-code-reviewer.toml"
            target.write_text(target.read_text() + "\n# user modification\n")
            self.run_manager(home, "status", expected=2)
            self.run_manager(home, "uninstall", expected=2)
            self.assertTrue(target.exists())
            self.assertTrue((home / ".agent-engineering-team-install.json").exists())

    def test_dry_run_does_not_create_codex_home(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory) / "absent"
            self.run_manager(home, "install", "--dry-run")
            self.assertFalse(home.exists())

    def test_uninstall_rejects_record_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            victim = home / "victim.toml"
            victim.write_bytes(b"do not remove\n")
            record = {
                "schema_version": 1,
                "project": "agent-engineering-team",
                "files": {
                    "../victim.toml": {
                        "sha256": hashlib.sha256(victim.read_bytes()).hexdigest(),
                        "backup": None,
                    }
                }
            }
            (home / ".agent-engineering-team-install.json").write_text(json.dumps(record))
            self.run_manager(home, "uninstall", expected=2)
            self.assertEqual(b"do not remove\n", victim.read_bytes())

    def test_uninstall_rejects_backup_outside_managed_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.run_manager(home, "install")
            record_path = home / ".agent-engineering-team-install.json"
            record = json.loads(record_path.read_text())
            name = "aet-code-mapper.toml"
            outside_backup = home / "outside-backup.toml"
            outside_backup.write_bytes(b"outside\n")
            record["files"][name]["backup"] = str(outside_backup)
            record_path.write_text(json.dumps(record))
            installed = home / "agents" / name
            before = installed.read_bytes()
            self.run_manager(home, "uninstall", expected=2)
            self.assertEqual(before, installed.read_bytes())
            self.assertEqual(b"outside\n", outside_backup.read_bytes())

    @unittest.skipIf(os.name == "nt", "POSIX lock contention test")
    def test_concurrent_lifecycle_operation_times_out_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            ready = home / "ready"
            lock_path = home / ".agent-engineering-team.lock"
            holder_code = (
                "import fcntl, pathlib, sys, time; "
                "lock = open(sys.argv[1], 'a+b'); "
                "fcntl.flock(lock.fileno(), fcntl.LOCK_EX); "
                "pathlib.Path(sys.argv[2]).write_text('ready'); "
                "time.sleep(5)"
            )
            holder = subprocess.Popen(
                [sys.executable, "-c", holder_code, str(lock_path), str(ready)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                deadline = time.monotonic() + 2
                while not ready.exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue(ready.exists(), "lock holder did not start")
                self.run_manager(home, "install", "--lock-timeout", "0.05", expected=2)
                self.assertFalse((home / ".agent-engineering-team-install.json").exists())
            finally:
                holder.terminate()
                holder.wait(timeout=2)


if __name__ == "__main__":
    unittest.main()
