---
description: Full feature pipeline — architect plans, plan-reviewer gates, user approves, implementer builds, test-engineer verifies, code-reviewer must approve
argument-hint: [feature description]
disable-model-invocation: true
---

Run the feature-development pipeline for this request:

**Feature:** $ARGUMENTS

Follow these stages strictly in order. Each stage's structured report is the input to the next — pass it along verbatim, do not summarize it away. Subagents run in the background: after spawning each one, wait for its completion notification before starting the next stage. Never fabricate or anticipate a pending agent's results.

## Stage 1 — Plan
Spawn the **architect** agent with the feature description and any relevant context from this conversation. Wait for its plan.

## Stage 2 — Plan review gate
Spawn the **plan-reviewer** agent with the architect's full plan. Wait for its verdict.
- `approve` → continue to Stage 3.
- `approve-with-changes` → send the required changes back to the architect (SendMessage to the same architect agent) for revision, then re-run the plan-reviewer on the revised plan. Maximum 2 revision cycles; if still not approved, stop and report the impasse to the user.
- `rework` → stop and present both the plan and the reviewer's objections to the user for a decision.

## Stage 3 — Human checkpoint
Present the approved plan (with the reviewer's verdict) to the user via AskUserQuestion and get explicit approval before any code is written. This checkpoint runs in the main conversation — subagents cannot ask the user questions. Do not proceed without approval.

## Stage 4 — Implement
Spawn the **implementer** agent with the approved plan. Wait for its report. If it reports blockers that invalidate the plan, return to Stage 1 with the new information — this draws from the same 2-cycle revision budget as Stage 2, so the pipeline always terminates.

## Stage 5 — Test verification
Spawn the **test-engineer** agent with the implementer's report, asking it to verify coverage for the new feature and add missing tests. Wait for its report. If it reports product bugs, send them to the implementer to fix, then re-run test verification. Maximum 2 fix cycles.

## Stage 6 — Code review gate
Spawn the **code-reviewer** agent on the resulting diff. Wait for its verdict.
- `approve` → done.
- `request-changes` → send blocking findings to the implementer, then re-run test-engineer and code-reviewer on the fix. Maximum 2 fix cycles; if still blocked, stop and report the remaining findings to the user.

## Final report to the user
Summarize: what was built (files changed), test results (real output), review verdict, and any deviations from the approved plan. Do not declare the feature done unless the code-reviewer approved and tests actually passed.
