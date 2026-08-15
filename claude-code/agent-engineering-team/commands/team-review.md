---
description: Parallel correctness + security review of the current diff — merged, severity-ranked report
argument-hint: [optional: files, branch, or scope — defaults to current diff]
---

Run a combined review. Scope: $ARGUMENTS (if empty, review the current working-tree diff; if the working tree is clean, review the current branch's diff against the default branch).

## Process

1. Spawn **both** reviewer agents in parallel, in a single message: the **code-reviewer** agent and the **security-reviewer** agent, each given the same scope.
2. Both run in the background. **Wait until completion notifications for both have arrived before writing anything.** Do not merge, summarize, or predict results while either is still running — a merged report written early is fabrication.
3. Merge the two reports into one severity-ranked list (critical first). The two agents use different scales — map them as: code-reviewer critical → critical, major → high, minor → low; security-reviewer's critical/high/medium/low pass through unchanged. Where both reviewers flag the same code, combine into a single entry noting both angles. Keep each finding's `file:line` citation and concrete failure/attack path — do not compress findings into vague one-liners.

## Final report to the user

- **Overall verdict:** pass, or the count of findings by severity.
- **Findings:** the merged severity-ranked list.
- **Coverage:** one line each on what the correctness review and the security review checked that came up clean.

This command is read-only: report findings, do not fix anything.
