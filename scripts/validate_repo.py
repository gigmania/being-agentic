#!/usr/bin/env python3
"""Validate repository structure and cross-file engineering-team contracts."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import tomllib


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "agent-engineering-team"
SKILL = PLUGIN / "skills" / "orchestrate-engineering-work"
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
EXPECTED_AGENTS = {
    "aet_code_mapper",
    "aet_solution_architect",
    "aet_implementer",
    "aet_test_engineer",
    "aet_code_reviewer",
    "aet_security_reviewer",
    "aet_release_reviewer",
    "aet_incident_responder",
}
READ_ONLY_AGENTS = EXPECTED_AGENTS - {"aet_implementer", "aet_test_engineer"}
EXPECTED_WORKFLOWS = {
    "Feature development",
    "Bug diagnosis and repair",
    "Refactoring",
    "Code review",
    "Security-sensitive change",
    "Release readiness",
    "Incident and hotfix",
}
EXPECTED_TEMPLATES = {
    "task-brief.md",
    "implementation-plan.md",
    "handoff.md",
    "decision-record.md",
    "risk-assessment.md",
    "review-report.md",
    "test-evidence.md",
    "release-readiness.md",
    "incident-record.md",
}


class Validation:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def require(self, condition: bool, message: str) -> None:
        if not condition:
            self.errors.append(message)

    def run(self) -> int:
        self.check_required_files()
        self.check_manifests()
        self.check_skill()
        self.check_agents()
        self.check_workflows_and_templates()
        self.check_hygiene()
        self.check_links()
        if self.errors:
            for error in self.errors:
                print(f"ERROR: {error}")
            print(f"validation failed: {len(self.errors)} error(s)")
            return 1
        print("repository validation passed")
        return 0

    def check_required_files(self) -> None:
        paths = [
            ROOT / "README.md",
            ROOT / "CHANGELOG.md",
            ROOT / "VERSION",
            ROOT / "AGENTS.md",
            ROOT / ".gitignore",
            ROOT / "docs" / "architecture.md",
            ROOT / "docs" / "standards.md",
            ROOT / "examples" / "repository-overlay" / "AGENTS.md",
            ROOT / ".agents" / "plugins" / "marketplace.json",
            PLUGIN / ".codex-plugin" / "plugin.json",
            SKILL / "SKILL.md",
            SKILL / "agents" / "openai.yaml",
        ]
        for path in paths:
            self.require(path.is_file(), f"missing required file: {path.relative_to(ROOT)}")

    def check_manifests(self) -> None:
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.require(bool(SEMVER.fullmatch(version)), f"VERSION is not strict semver: {version}")
        plugin = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.require(plugin.get("name") == "agent-engineering-team", "plugin name mismatch")
        plugin_version = plugin.get("version", "")
        self.require(bool(SEMVER.fullmatch(plugin_version)), f"plugin version is not semver: {plugin_version}")
        self.require(plugin_version.split("+")[0] == version, "plugin and VERSION base versions differ")
        self.require(plugin.get("skills") == "./skills/", "plugin skills path must be ./skills/")
        self.require("mcpServers" not in plugin and "apps" not in plugin, "unused MCP/apps fields present")
        marketplace_path = ROOT / ".agents" / "plugins" / "marketplace.json"
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))
        self.require(
            marketplace.get("name") == "agent-engineering-team-local",
            "repo marketplace must use a non-personal local name",
        )
        self.require(
            marketplace.get("interface", {}).get("displayName") == "Agent Engineering Team Local",
            "repo marketplace display name mismatch",
        )
        entries = [item for item in marketplace.get("plugins", []) if item.get("name") == plugin["name"]]
        self.require(len(entries) == 1, "marketplace must contain exactly one plugin entry")
        if entries:
            entry = entries[0]
            source = entry.get("source", {})
            resolved = (marketplace_path.parent.parent.parent / source.get("path", "")).resolve()
            self.require(source.get("source") == "local", "marketplace source must be local")
            self.require(resolved == PLUGIN.resolve(), "marketplace source path does not resolve to plugin")
            self.require(set(entry.get("policy", {})) >= {"installation", "authentication"}, "marketplace policy incomplete")
            self.require(bool(entry.get("category")), "marketplace category missing")

    def check_skill(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.require(text.startswith("---\n"), "skill frontmatter missing")
        frontmatter = text.split("---", 2)[1]
        self.require("name: orchestrate-engineering-work" in frontmatter, "skill name mismatch")
        self.require("description:" in frontmatter and "Use when" in frontmatter, "skill description lacks triggers")
        for reference in ("roles.md", "workflows.md", "quality-gates.md", "handoffs.md"):
            self.require((SKILL / "references" / reference).is_file(), f"missing skill reference: {reference}")
            self.require(f"references/{reference}" in text, f"SKILL.md does not route to {reference}")
        metadata = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.require("$orchestrate-engineering-work" in metadata, "default prompt must mention the skill")

    def check_agents(self) -> None:
        names: set[str] = set()
        for path in sorted((ROOT / "custom-agents").glob("*.toml")):
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            for key in ("name", "description", "developer_instructions"):
                self.require(isinstance(data.get(key), str) and bool(data[key].strip()), f"{path.name}: invalid {key}")
            name = data.get("name")
            if isinstance(name, str):
                self.require(name not in names, f"duplicate agent name: {name}")
                names.add(name)
                if name in READ_ONLY_AGENTS:
                    self.require(data.get("sandbox_mode") == "read-only", f"{name} must be read-only")
            self.require("model" not in data and "model_reasoning_effort" not in data, f"{path.name}: model pin reduces portability")
        self.require(names == EXPECTED_AGENTS, f"agent set mismatch: expected {sorted(EXPECTED_AGENTS)}, found {sorted(names)}")

    def check_workflows_and_templates(self) -> None:
        workflow_text = (SKILL / "references" / "workflows.md").read_text(encoding="utf-8")
        found = set(re.findall(r"^## (.+)$", workflow_text, flags=re.MULTILINE)) - {"Contents"}
        self.require(found == EXPECTED_WORKFLOWS, f"workflow set mismatch: {sorted(found)}")
        for workflow in EXPECTED_WORKFLOWS:
            section = workflow_text.split(f"## {workflow}", 1)[1]
            next_section = section.split("\n## ", 1)[0]
            self.require("Entry:" in next_section and "Done:" in next_section, f"{workflow}: missing entry/done contract")
        templates = {path.name for path in (SKILL / "assets" / "templates").glob("*.md")}
        self.require(templates == EXPECTED_TEMPLATES, f"template set mismatch: {sorted(templates)}")

    def source_files(self) -> list[Path]:
        return [
            path
            for path in ROOT.rglob("*")
            if path.is_file() and ".git" not in path.parts and "__pycache__" not in path.parts
        ]

    def check_hygiene(self) -> None:
        forbidden_names = re.compile(r"(?i)(api[-_ ]?key|secret|recovery[-_ ]?code|credentials?)")
        placeholder_marker = "[TO" + "DO"
        mac_home_marker = "/" + "Users/"
        windows_home_marker = "C:" + "\\Users\\"
        private_key_marker = "-----BEGIN " + "PRIVATE KEY-----"
        for path in self.source_files():
            relative = path.relative_to(ROOT)
            self.require(not forbidden_names.search(path.name), f"sensitive-looking filename: {relative}")
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            self.require(placeholder_marker not in text, f"placeholder remains in {relative}")
            self.require(mac_home_marker not in text and windows_home_marker not in text, f"machine-specific path in {relative}")
            self.require(private_key_marker not in text, f"private key material in {relative}")

    def check_links(self) -> None:
        link_pattern = re.compile(r"\[[^\]]+\]\((?!https?://|#|mailto:)([^)]+)\)")
        for path in self.source_files():
            if path.suffix.lower() != ".md":
                continue
            text = path.read_text(encoding="utf-8")
            for raw_target in link_pattern.findall(text):
                target = raw_target.split("#", 1)[0].strip().strip("<>")
                if not target or target.startswith("$"):
                    continue
                self.require((path.parent / target).exists(), f"broken local link in {path.relative_to(ROOT)}: {raw_target}")


if __name__ == "__main__":
    raise SystemExit(Validation().run())
