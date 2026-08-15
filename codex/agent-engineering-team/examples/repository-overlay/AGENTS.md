# Project Engineering Overlay

This file specializes the user-level Agent Engineering Team for this repository.
Keep generic workflow rules at user level; record only project facts here.
More-specific repository instructions override generic defaults, but must not
silently weaken user-approval, security, or production safeguards.

## System context

- Purpose: `<what this repository provides>`
- Architecture: `<key components and boundaries>`
- Owners: `<teams or people by area>`
- Supported environments: `<local, test, staging, production>`

## Commands

- Bootstrap: `<command>`
- Format: `<command>`
- Lint/static analysis: `<command>`
- Unit tests: `<command>`
- Integration/contract tests: `<command>`
- End-to-end tests: `<command>`
- Build/package: `<command>`

## Change rules

- Compatibility guarantees: `<APIs, schemas, clients, data>`
- Required generated files: `<paths and generator commands>`
- Dependency policy: `<manager, pinning, approval expectations>`
- Documentation expectations: `<paths and triggers>`
- Areas requiring specialist review: `<security, data, platform, domain>`

## Release and operations

- Release process: `<reference; do not embed credentials>`
- Required approvals: `<owners and environments>`
- Observability: `<dashboards/signals/runbooks>`
- Rollback: `<supported mechanism and trigger>`

Do not let the Agent Engineering Team modify this or any other target repository
merely as part of installation. Adopting an overlay is an explicit project
change owned by that repository.

