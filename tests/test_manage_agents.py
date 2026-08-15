from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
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


if __name__ == "__main__":
    unittest.main()

