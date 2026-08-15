---
description: Bug-fix pipeline — debugger reproduces and root-causes, implementer fixes with a regression test, code-reviewer gates the result
argument-hint: [bug description]
disable-model-invocation: true
---

Run the bug-fix pipeline for this report:

**Bug:** $ARGUMENTS

Follow these stages strictly in order. Each stage's structured report is the input to the next — pass it along verbatim. Subagents run in the background: after spawning each one, wait for its completion notification before starting the next stage. Never fabricate or anticipate a pending agent's results.

## Stage 1 — Reproduce and root-cause
Spawn the **debugger** agent with the bug description. Its job here is reproduction, root cause, and the minimal fix, per its own discipline. Wait for its report.
- If it could not reproduce the bug, stop and report to the user exactly what was tried — do not proceed to a speculative fix.

## Stage 2 — Regression test
Spawn the **test-engineer** agent with the debugger's report. It must add a regression test that provably fails against the pre-fix behavior (or explain why that cannot be demonstrated) and passes with the fix. Wait for its report.
- If the debugger's fix was incomplete (regression test still fails), send the evidence to the **implementer** agent to complete the fix, then re-run the regression test. Maximum 2 fix cycles; if still failing, stop and report to the user.

## Stage 3 — Code review gate
Spawn the **code-reviewer** agent on the resulting diff (fix + regression test). Wait for its verdict.
- `approve` → done.
- `request-changes` → send blocking findings to the implementer, re-run the regression test, then re-review. Maximum 2 fix cycles; if still blocked, stop and report the remaining findings to the user.

## Final report to the user
Summarize: root cause (mechanism, with file:line), the fix (files changed), regression-test evidence (failed before, passes after — real output), and the review verdict. Do not declare the bug fixed without a passing regression test and reviewer approval.
