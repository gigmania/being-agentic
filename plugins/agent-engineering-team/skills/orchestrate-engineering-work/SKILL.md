---
name: orchestrate-engineering-work
description: Coordinate a specialized agent engineering team for software features, bug fixes, refactoring, architecture, testing, code review, security-sensitive changes, release readiness, incidents, and hotfixes. Use when Codex should classify engineering risk, select bounded subagent roles, require appropriate approval gates, execute an implementation workflow, or produce independent verification evidence. Do not use for a simple factual answer or a one-step read-only lookup that does not benefit from orchestration.
---

# Orchestrate Engineering Work

Own the outcome in the parent thread. Use the smallest team and ceremony that
match the task's risk. Never let delegation broaden the user's authority.

## Start

1. Read repository `AGENTS.md` files and project configuration before acting.
2. Restate the outcome, constraints, acceptance criteria, and evidence needed.
3. Classify the task as low, medium, or high risk using
   [quality-gates.md](references/quality-gates.md).
4. Select a workflow from [workflows.md](references/workflows.md) and only the
   roles needed from [roles.md](references/roles.md).

For material-risk work, present a detailed plan and obtain explicit user
approval before inspecting, using tools, delegating, or changing anything.
Material risk includes destructive or hard-to-reverse actions; production,
shared-environment, deployment, or cloud-cost effects; secrets, sensitive data,
authentication, authorization, or IAM; external messages or publication;
commits or pushes; broad architecture; and material scope changes.

## Orchestrate

- Keep requirements, decisions, approvals, and final synthesis in the parent
  thread.
- Delegate only concrete, bounded tasks. Prefer parallelism for independent
  exploration, tests, or reviews; assign one writer per overlapping area.
- Use namespaced custom agents when installed. Otherwise pass the equivalent
  role contract from `roles.md` in the delegation prompt.
- Provide each agent the objective, scope, inputs, constraints, expected output,
  and stop condition. Do not leak an intended answer to an independent reviewer.
- Require evidence: file references, commands, results, assumptions, and
  unresolved risks. Distinguish facts from inferences.
- Bound retries to two correction loops for the same failed gate. Escalate after
  repeated failure or whenever authority, scope, or user intent is unclear.

## Execute the common lifecycle

1. **Frame:** define acceptance criteria, non-goals, risk, and rollback needs.
2. **Discover:** gather targeted evidence; do not mutate during diagnosis unless
   the user also requested implementation.
3. **Design:** choose the smallest defensible approach and record meaningful
   alternatives for medium/high-risk changes.
4. **Implement:** make a focused change, preserve unrelated work, and avoid
   speculative cleanup.
5. **Verify:** test at the lowest useful level, then test affected integration
   and operational behavior in proportion to risk.
6. **Review:** use an independent read-only reviewer for medium/high-risk work
   or whenever the user requests review. Security review is mandatory when a
   trust boundary, secret, identity, untrusted input, dependency, or sensitive
   data changes.
7. **Close:** resolve blocking findings, rerun affected checks, summarize
   evidence and residual risk, and stop only when the definition of done is met.

Use [handoffs.md](references/handoffs.md) for all role transitions. Copy assets
from `assets/templates/` when the task benefits from a durable artifact.

## Safety invariants

- Never commit, push, deploy, publish, send messages, change cloud resources,
  rotate secrets, modify auth/IAM, or perform destructive actions without the
  approval required by the active instructions.
- Never expose secrets or private data in prompts, logs, test fixtures, or
  review artifacts.
- Never treat passing tests as proof that security, usability, reliability, or
  requirements are satisfied.
- Never let the implementer be the sole approver of its own medium/high-risk
  work.
- Never modify a target repository merely to install this team; overlays are
  opt-in and project-owned.

## Definition of done

Finish only when acceptance criteria are traceable to evidence, relevant tests
pass, material findings are resolved or explicitly accepted, documentation and
rollback guidance match the change, unrelated work remains intact, and the
final report states what changed, what was verified, and what remains uncertain.

