# Agent Engineering Team (Claude Code)

A user-level agent team and workflow commands for Claude Code: eight
single-responsibility agents plus four pipeline commands that chain them with
explicit review gates. Built plan-first, with the plan and the finished
implementation each reviewed by a separate Opus 5 agent (2026-08-15).

## Contents

```
agents/     -> install to ~/.claude/agents/
commands/   -> install to ~/.claude/commands/
```

### Agents

| Agent | Model | Access | Role |
|---|---|---|---|
| architect | opus | read-only | Implementation plans: goals, constraints, file-level tasks, risks, test strategy |
| plan-reviewer | opus | read-only | Gates plans before any code is written; verifies plan claims against the codebase |
| implementer | sonnet | read/write | Executes an approved plan or explicit change list; small diffs; runs tests |
| test-engineer | sonnet | read/write | Writes/repairs tests; regression tests must fail-before/pass-after |
| code-reviewer | opus | read-only | Correctness review; severity-ranked, verified findings only |
| security-reviewer | opus | read-only | Injection, authn/authz, secrets, input validation, dependency checks |
| debugger | sonnet | read/write | Reproduce-first debugging; root cause before minimal fix |
| docs-writer | haiku | docs-only | READMEs, docstrings, changelogs; source-verified, no Bash |

### Workflow commands

- `/feature <desc>` — architect → plan-reviewer gate → human approval → implementer → test-engineer → code-reviewer gate
- `/bugfix <desc>` — debugger reproduces and fixes → regression test → code-reviewer gate
- `/team-review [scope]` — code-reviewer + security-reviewer in parallel; merged severity-ranked report
- `/ship [notes]` — pre-merge gate: tests, lint, security review, hygiene scan, changelog

## Install

```sh
mkdir -p ~/.claude/agents ~/.claude/commands
cp agents/*.md ~/.claude/agents/
cp commands/*.md ~/.claude/commands/
```

Restart Claude Code afterwards — the first files in a new `~/.claude/agents/`
directory are not picked up by `/reload-plugins` alone. Verify with `/agents`.

## Design principles

- Single responsibility per agent; structured Process / Output format / Rules prompts
- Least privilege: reviewers get no write tools (`tools:` + `disallowedTools:`,
  which holds regardless of the session's permission mode)
- Model tiering: Opus for judgment, Sonnet for execution, Haiku for docs
- Verification gates: tests must actually run; findings must cite real code;
  no fabricated results
- Bounded retry loops (max 2 fix cycles) so every pipeline terminates
- Side-effect commands carry `disable-model-invocation: true` — they run only
  when the user types them
