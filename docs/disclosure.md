# Disclosure (draft, not sent)

Nothing in this file has been sent. Only the owner sends it.

## Contact (looked up 2026-12-10)

- agentgateway `SECURITY.md`: https://github.com/agentgateway/agentgateway/blob/main/SECURITY.md (last changed in commit e907c3d8440a0921fbdd0ad48a801a1f4b1f773e, 2026-09-15). It asks reporters to "file a private vulnerability report" at https://github.com/agentgateway/agentgateway/security/advisories/new, reviewed by the Agentgateway security team, and says not to use public issues. The project is under the Linux Foundation CRA stewardship framework.
- `gh api repos/agentgateway/agentgateway --jq .security_and_analysis` returned `null` (not visible to a non-admin). The org has no `agentgateway/.github` repo (HTTP 404), so `SECURITY.md` above is the only published contact.
- Fit note: the policy lists "a dangerous but documented default or behavior" as generally a bug, not a vulnerability, and says a vulnerability "defeats a promised security boundary". The restart id behavior gives an attacker no capability, so the maintainers may classify it as a bug. The private report channel still applies, since the policy says to report privately when unsure.

Lookup was read-only (`gh api` GET). No one was contacted.
