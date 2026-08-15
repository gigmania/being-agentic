# Standards and Practice Mapping

This team adapts recognized practices rather than claiming certification or
automatic compliance.

| Practice in this repository | Basis |
| --- | --- |
| Security requirements, secure design, verification, vulnerability response | [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) |
| Security integrated into every SDLC phase | [OWASP secure development guidance](https://devguide.owasp.org/en/02-foundations/02-secure-development/) |
| Supply-chain provenance and incrementally stronger integrity controls | [SLSA 1.2](https://slsa.dev/spec/v1.2/about) |
| Small batches, robust tests, and explicit AI-use guidelines | [DORA 2024 findings](https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report) |
| Small, focused changes with related tests | [Google engineering practices](https://google.github.io/eng-practices/review/developer/small-cls.html) |
| Review for improving code health rather than stylistic perfection | [Google code-review standard](https://google.github.io/eng-practices/review/reviewer/standard.html) |
| Structured incident coordination and blameless learning | [Google SRE incident response](https://sre.google/workbook/incident-response/) and [postmortem culture](https://sre.google/sre-book/postmortem-culture/) |
| Layered personal and repository instructions | [OpenAI AGENTS.md guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| Narrow custom agents with explicit tool boundaries | [OpenAI subagent guidance](https://learn.chatgpt.com/docs/agent-configuration/subagents) |

The framework intentionally uses risk-based gates rather than applying maximum
ceremony to every change. A project overlay may strengthen any gate, but should
not silently weaken user approval, security, or production safeguards.

