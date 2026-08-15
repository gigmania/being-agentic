# Risk and Quality Gates

## Risk classification

| Level | Typical scope | Required path |
| --- | --- | --- |
| Low | Read-only analysis, docs, isolated test, or small reversible edit | Parent may work directly; run focused verification |
| Medium | Behavior change, multi-file fix, dependency update, public API, data migration rehearsal | Written acceptance criteria, mapper/architect as needed, implementer, tests, independent review |
| High | Production/shared systems, cloud cost, destructive/data-loss risk, auth/IAM/secrets, sensitive data, external publication, commit/push/deploy, broad architecture | Detailed plan and explicit approval before tools or delegation; specialist review, rollback, release gate |

Use the highest applicable level. If scope or side effects materially change,
pause and obtain renewed approval.

## Universal gates

### Requirements gate

- Observable acceptance criteria and non-goals exist.
- Assumptions and constraints are explicit.
- Authority covers the intended actions and systems.

### Design gate

- The change is the smallest coherent solution.
- Interfaces, compatibility, failure modes, data handling, and rollback are
  considered in proportion to risk.
- Material alternatives and tradeoffs are recorded.

### Implementation gate

- One writer owns each overlapping area.
- Unrelated user changes are preserved.
- Inputs are validated at trust boundaries; errors fail safely.
- Dependencies are necessary, pinned according to project policy, and reviewed.

### Verification gate

- Tests map to acceptance criteria and likely failure modes.
- Unit tests cover logic; integration/contract tests cover boundaries; end-to-end
  checks cover only critical user journeys where valuable.
- Negative, edge, concurrency, migration, and rollback cases are added according
  to risk.
- Commands and results are recorded; pre-existing failures are identified.

### Security and privacy gate

- Threat-model deltas cover assets, actors, entry points, trust boundaries, and
  abuse cases.
- Secrets and sensitive data are not logged, embedded, or copied into fixtures.
- Least privilege, secure defaults, dependency integrity, and failure behavior
  are reviewed.
- Relevant static, dynamic, dependency, or manual security checks run when the
  repository supports them.

### Review gate

- An independent reviewer sees intent, diff, and test evidence.
- Findings state impact and evidence, not just preference.
- Blocking findings are fixed or explicitly accepted by the authorized user.

### Release gate

- Artifact/source version, approvals, rollout owner, rollback trigger, and
  post-release checks are explicit.
- Monitoring covers user-visible symptoms and critical dependencies.
- No deployment or publication occurs merely because readiness was reviewed.

## Completion evidence

Report scope delivered, files changed, validation commands and outcomes,
reviewers and findings, assumptions, residual risks, rollback instructions, and
any action still requiring user authority.

