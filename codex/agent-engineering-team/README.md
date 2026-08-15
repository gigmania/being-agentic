# Agent Engineering Team

A user-level Codex engineering team with risk-based workflows, narrow custom
agents, independent quality gates, and thin repository overlays.

The canonical source lives in this project directory within the `being-agentic`
Git repository. The installable plugin and personal custom-agent copies are
consumers of this source; edit here, validate, then reinstall.

## What is included

- One orchestration skill covering feature, bug-fix, refactoring, review,
  security-sensitive, release-readiness, and incident workflows.
- Eight narrow custom agents: code mapper, architect, implementer, test
  engineer, code reviewer, security reviewer, release reviewer, and incident
  responder.
- Risk gates for destructive, production, cloud, identity, secrets, external
  communication, publishing, and version-control actions.
- Templates for task briefs, plans, handoffs, decisions, risk assessments,
  review findings, test evidence, releases, and incidents.
- Deterministic validation plus reversible personal-agent installation.

## Design

The parent Codex thread remains accountable for scope, user communication,
approvals, synthesis, and completion. It delegates only bounded work that is
independent enough to benefit from specialization. Read-heavy exploration and
independent reviews may run in parallel; write-heavy work has one owner at a
time.

Repository instructions take precedence over user-level defaults when they are
more specific. Copy and adapt [the overlay example](examples/repository-overlay/AGENTS.md)
inside a target repository; this project never modifies target repositories
automatically.

See [architecture](docs/architecture.md), [standards mapping](docs/standards.md),
and [ADR-0001](docs/decisions/0001-hybrid-distribution.md).

## Validate

Prerequisites are Python 3.11 or later and a Codex CLI with plugin support.

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  plugins/agent-engineering-team/skills/orchestrate-engineering-work
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py" \
  plugins/agent-engineering-team
```

## Install

From the `agent-engineering-team/` project directory:

```sh
codex plugin marketplace add "$(pwd)"
codex plugin add agent-engineering-team@agent-engineering-team-local
python3 scripts/manage_agents.py install
python3 scripts/manage_agents.py status
codex plugin list
```

Start a new Codex thread after installation so it discovers the new skill and
custom agents. Invoke the workflow explicitly with
`$orchestrate-engineering-work`, or ask Codex to use the Agent Engineering Team.

The installer refuses unknown filename conflicts. Preview changes with
`python3 scripts/manage_agents.py install --dry-run`; use `--replace` only after
reviewing the named conflict. Replaced files are backed up automatically.

## Update

After updating the canonical source and validating it:

```sh
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/update_plugin_cachebuster.py" \
  plugins/agent-engineering-team
codex plugin add agent-engineering-team@agent-engineering-team-local
python3 scripts/manage_agents.py install
python3 scripts/manage_agents.py status
```

Use the cachebuster helper rather than hand-editing marketplace configuration.
Start a new thread after reinstalling.

## Uninstall and rollback

Preview and remove only files still matching the managed installation record:

```sh
python3 scripts/manage_agents.py uninstall --dry-run
python3 scripts/manage_agents.py uninstall
codex plugin remove agent-engineering-team@agent-engineering-team-local
```

The agent manager restores backups made during an explicit `--replace`. It
leaves user-modified installed files untouched and reports them for manual
resolution. To roll back the plugin, use a clean checkout or separate Git
worktree at a known-good commit, validate that source, register that marketplace
path, and reinstall from it. Never discard uncommitted work to perform a
rollback.

## Versioning

The project uses semantic versions. `VERSION` and the plugin manifest must
share the same base version; Codex cachebuster build metadata is permitted on
the manifest during local iteration. Record user-visible changes in
`CHANGELOG.md` and document breaking changes in migration notes before release.

No software license has been selected. Do not redistribute this repository
until the owner chooses one.
