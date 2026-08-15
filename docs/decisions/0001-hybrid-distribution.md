# ADR-0001: Hybrid user-level team with repository overlays

- Status: Accepted
- Date: 2026-08-15

## Context

Reusable roles and workflows should behave consistently across projects, while
commands, architecture, ownership, and deployment constraints vary by
repository. Codex also distributes skills through plugins but loads custom
personal agents from a separate configuration directory.

## Decision

Maintain one canonical Git repository. Distribute orchestration as a local
skills-only plugin, install narrow agent definitions at user level, and provide
an opt-in repository overlay template. More-specific repository instructions
override generic user-level defaults.

## Consequences

The design is portable and keeps project knowledge close to each codebase. It
requires two reversible installation steps and validation that prevents the
plugin, agent definitions, and documentation from drifting apart.

