# Repository Working Agreements

## Scope

This project directory is the canonical source for the Agent Engineering Team
plugin, custom-agent definitions, workflow references, templates, and management
tools. Edit source files here; never edit installed copies as the source of
truth.

## Change discipline

- Keep changes small, focused, and independently reviewable.
- Preserve backward compatibility unless a migration is documented.
- Do not add secrets, credentials, private data, generated caches, or local
  machine paths.
- Do not add a license, remote, publish, deploy, push, or modify unrelated
  repositories without explicit user direction.
- Treat plugin installation and personal-agent installation as separate steps.
- Never overwrite a conflicting personal agent without an explicit replace
  action and a recoverable backup.

## Verification

Run these checks after changes:

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  plugins/agent-engineering-team/skills/orchestrate-engineering-work
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py" \
  plugins/agent-engineering-team
```

Report the exact commands and results. A review is not a substitute for tests,
and tests are not a substitute for an independent review.
