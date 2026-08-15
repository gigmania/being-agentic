# Engineering Workflows

## Contents

- Feature development
- Bug diagnosis and repair
- Refactoring
- Code review
- Security-sensitive change
- Release readiness
- Incident and hotfix

All workflows inherit the safety invariants and gates in `SKILL.md` and
`quality-gates.md`. The parent lead owns entry, exit, and escalation decisions.

## Feature development

Entry: the user requests new or changed behavior.

1. Frame user-visible acceptance criteria, non-goals, compatibility, and
   operational expectations.
2. Use `aet_code_mapper` when ownership or impact is uncertain.
3. Use `aet_solution_architect` for new interfaces, data models, migrations, or
   cross-component behavior. Obtain plan approval when material risk applies.
4. Give one `aet_implementer` a small, coherent slice and its required tests.
5. Have `aet_test_engineer` trace tests to acceptance criteria and run affected
   checks. Add security review when the threat surface changes.
6. Have `aet_code_reviewer` independently assess the diff and evidence.
7. Fix blocking findings, rerun affected checks, and report completion evidence.

Done: behavior matches acceptance criteria; compatibility, tests, docs, and
rollback needs are addressed; no blocking review findings remain.

## Bug diagnosis and repair

Entry: observed behavior differs from expected behavior.

1. Capture a reproducible symptom, expected result, environment, frequency, and
   impact. Separate diagnosis from implementation if the user only asked why.
2. Use `aet_code_mapper` to trace the actual path and rank hypotheses by
   evidence. Avoid edits until the failure is understood.
3. Add or identify a test that fails for the bug when feasible.
4. Give `aet_implementer` the narrowest root-cause fix; avoid adjacent cleanup.
5. Use `aet_test_engineer` to verify the regression test, neighboring behavior,
   and relevant negative cases.
6. Use independent code review for medium/high-risk fixes.

Done: the root cause is explained, the original symptom no longer reproduces,
regression evidence exists, and collateral behavior remains intact.

## Refactoring

Entry: structure should improve without intended behavior change.

1. State invariants and the measurable maintainability problem.
2. Establish characterization tests before editing if behavior is weakly covered.
3. Use an architect only for boundary changes; otherwise keep the plan local.
4. Separate mechanical moves/renames from semantic changes where practical.
5. Have one implementer work in small checkpoints that keep the build usable.
6. Run focused and broader regression tests; review for accidental behavior,
   API, configuration, performance, or dependency changes.

Done: stated invariants hold, no unapproved behavior changed, and the resulting
code is demonstrably easier to understand, test, or change.

## Code review

Entry: a diff, branch, patch, or implementation needs independent assessment.

1. Establish the comparison base and intended behavior; do not infer intent only
   from the diff.
2. Use a mapper for cross-cutting paths and a security reviewer when applicable.
3. Have `aet_code_reviewer` inspect correctness, regressions, data/error paths,
   concurrency, compatibility, maintainability, and missing tests.
4. Report findings first, ordered by severity, with precise evidence and a
   reproduction path where possible. Label uncertain findings.
5. If no findings exist, state that clearly and list residual test/coverage gaps.

Done: the report is actionable and evidence-backed. Review alone does not
authorize fixes, commits, pushes, or deployment.

## Security-sensitive change

Entry: identity, authorization, secrets, cryptography, sensitive data,
untrusted input, dependency integrity, network exposure, or build/release trust
changes.

1. Treat as high risk when auth/IAM, secrets, production data, or externally
   reachable trust boundaries are affected; obtain plan approval before action.
2. Identify assets, actors, entry points, trust boundaries, abuse cases, and
   security requirements. Use `aet_solution_architect` for design review.
3. Implement least privilege, secure defaults, explicit validation, safe failure,
   and auditability without logging sensitive content.
4. Use `aet_test_engineer` for positive and negative security cases and the
   repository's available static, dynamic, and dependency checks.
5. Give `aet_security_reviewer` a clean, independent threat/diff review.
6. Resolve high-severity findings and document accepted residual risk with the
   authorized owner.

Done: security requirements and abuse cases map to controls and tests, no
unresolved high-severity findings remain, and rollback/recovery are credible.

## Release readiness

Entry: a versioned change is being considered for deployment or publication.

1. Confirm exact source/artifact version, scope, approvals, and environment.
2. Collect build, test, security, migration, and code-review evidence.
3. Define staged rollout, compatibility, observability, owner, rollback trigger,
   rollback procedure, and post-release verification.
4. Have `aet_release_reviewer` issue a ready/not-ready verdict with blockers.
5. Resolve blockers and rerun affected checks.

Done: readiness evidence is complete and independently reviewed. Deployment or
publication still requires explicit authority and is not part of the verdict.

## Incident and hotfix

Entry: active outage, degradation, suspected breach, or urgent user impact.

1. Establish severity, incident owner, impact, start time, current state, and a
   decision log. Use `aet_incident_responder` to coordinate evidence.
2. Stabilize impact through the safest authorized containment or rollback before
   optimizing for full diagnosis. Preserve evidence.
3. Rank hypotheses, assign one investigator per independent path, and time-box
   loops. Communicate facts separately from hypotheses.
4. If a hotfix is necessary, keep it minimal, test the exact failure and rollback,
   and obtain required production/change authority.
5. Verify recovery through user-visible signals and critical dependencies.
6. Schedule an independent review and blameless post-incident analysis with
   owners and follow-up dates.

Done: impact is stabilized and verified, ownership is clear, evidence is
preserved, and durable follow-up is recorded. Urgency never silently grants
production authority.

