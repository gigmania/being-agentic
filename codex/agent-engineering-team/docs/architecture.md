# Architecture

## Components

The system deliberately separates four concerns:

1. The Git repository is the canonical, reviewable source.
2. The skills-only plugin teaches Codex when and how to orchestrate work.
3. Personal custom-agent TOML files provide narrow, reusable role definitions.
4. Repository `AGENTS.md` overlays supply project-specific commands and rules.

The plugin does not pretend to package custom-agent files: current Codex plugin
packages distribute skills and connectors, while personal custom agents are
loaded separately from `~/.codex/agents/`. `scripts/manage_agents.py` bridges
that gap without making installed files the source of truth.

## Control flow

The parent thread owns the task and selects the smallest adequate workflow. It
classifies risk before delegating. For material-risk work, planning and user
approval occur before tools, delegation, or changes. After approval, read-only
roles may explore or review independently. Exactly one implementation owner
edits a given area at a time. The parent consolidates evidence and decides
whether the definition of done has been met.

## Trust boundaries

- Agents do not gain authority beyond the parent task.
- Read-only roles declare `sandbox_mode = "read-only"`.
- The implementer inherits the parent sandbox and approval policy.
- No role may commit, push, deploy, publish, message externally, alter secrets,
  or make destructive changes without explicit approval.
- A reviewer reports findings; it does not silently repair its own findings.
- Installation refuses unknown conflicts and records hashes for safe removal.

## Extension points

Add new roles only when they have a distinct decision boundary and reusable
contract. Add workflows by defining entry criteria, ordered stages, gates,
evidence, stop conditions, and a definition of done. Project details belong in
repository overlays rather than the user-level skill.

