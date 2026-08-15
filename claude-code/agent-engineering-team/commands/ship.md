---
description: Pre-merge gate — tests green, lint clean, security pass, no leftover debug artifacts, changelog updated
argument-hint: [optional: notes about what is shipping]
disable-model-invocation: true
---

Run the pre-merge gate on the current branch. Context from the user: $ARGUMENTS

Every check below must pass. Run them all even if an early one fails, then report the complete picture. Do not merge, commit, or push — this command gates; the user ships. The only file it may write is a missing changelog entry (check 5).

## Checks

1. **Tests.** Find the project's real test command (CLAUDE.md, package.json scripts, Makefile, CI config — never guess) and run the full suite. Record actual pass/fail output.
2. **Lint & typecheck.** Same discovery approach; run whatever the project defines (lint, format check, typecheck). Skip only checks the project genuinely does not define, and say so.
3. **Security.** Spawn the **security-reviewer** agent on the branch diff. Wait for its completion notification; a `critical` or `high` finding fails the gate.
4. **Hygiene scan.** Search the branch diff for: hardcoded secrets/tokens/keys, leftover debug statements (print/console.log/debugger and project equivalents), newly added TODO/FIXME/HACK markers, and accidentally committed large or generated files.
5. **Changelog.** If the project keeps a changelog, verify it has an entry covering this change; if the entry is missing, spawn the **docs-writer** agent to add one — pass it the branch diff summary and the list of files changed explicitly (docs-writer has no Bash and cannot run git itself) — and wait for it. If the project has no changelog, note that and move on.

## Final report to the user

**Gate:** `PASS` | `FAIL`
Then one line per check with its real result (commands run, counts, findings). For a FAIL, list exactly what must be fixed, ranked by severity. Never report PASS unless every check actually ran and passed.
