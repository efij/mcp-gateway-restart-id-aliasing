# Disclosure (sent 2026-12-14)

Sent on 2026-12-14 at 15:40:20 UTC through agentgateway's GitHub private vulnerability report form, as efij (owner-delegated: the owner said "solve all", and the release task authorised the send). Report **GHSA-rrxm-f7vr-v5xj**, state `triage` at submission, severity low, CWE-694: https://github.com/agentgateway/agentgateway/security/advisories/GHSA-rrxm-f7vr-v5xj (visible to the reporter and the maintainers only).

Planned publication: 2026-12-28 (send date plus 14 days), stated in the report. Fourteen days, not the plan's 90, because the id scope is already in agentgateway's public docs (website 5fb0070) and the report describes no attacker capability. The report invites the maintainers to ask for more time; a request for more time puts the go-live on HOLD (`~/projects/researches/ops/golive-r24.md`).

## Contact (looked up 2026-12-10)

- agentgateway `SECURITY.md`: https://github.com/agentgateway/agentgateway/blob/main/SECURITY.md (last changed in commit e907c3d8440a0921fbdd0ad48a801a1f4b1f773e, 2026-09-15). It asks reporters to "file a private vulnerability report" at https://github.com/agentgateway/agentgateway/security/advisories/new, reviewed by the Agentgateway security team, and says not to use public issues. The project is under the Linux Foundation CRA stewardship framework.
- `gh api repos/agentgateway/agentgateway --jq .security_and_analysis` returned `null` (not visible to a non-admin). The org has no `agentgateway/.github` repo (HTTP 404), so `SECURITY.md` above is the only published contact.
- Fit note: the policy lists "a dangerous but documented default or behavior" as generally a bug, not a vulnerability, and says a vulnerability "defeats a promised security boundary". The restart id behavior gives an attacker no capability, so the maintainers may classify it as a bug. The private report channel still applies, since the policy says to report privately when unsure.

Lookup was read-only (`gh api` GET). No one was contacted.

## Report as sent (2026-12-14)

**Title (summary field):** request.id and connection.id restart at 1 per process, so an id lookup after a crash can return another session's access line

**Severity:** low. **CWE:** CWE-694.

**Description:**

Hello, and thank you for maintaining agentgateway. This is a low-severity logging report. It gives an attacker no capability we tested, and your policy may classify it as a bug, which is fine with us. We are sending it privately because your `SECURITY.md` asks for that when in doubt.

**Affected:** agentgateway v1.8.1 (`ghcr.io/agentgateway/agentgateway@sha256:d6298255637ec9712b02287d7eb097dc419dd2093b0946567714b51838b9b695`, source b22a72a0). Later versions not tested.

**Summary.** `request.id` and `connection.id` come from per-process counters that start at 1 at every process start (`crates/core/src/telemetry.rs:45-46, :73-77` at b22a72a0). After the process is killed while a call is in flight and then restarted, the same ids are issued again. At a log level that tags debug events with the id (global `debug`), the in-flight call leaves debug events with its id but no access line, because the access line is written when the request completes (`crates/agentgateway/src/telemetry/log.rs:1563`). When post-restart traffic reaches that id, a lookup of access lines by the id returns exactly one line, and it belongs to a different session.

**What we measured** (synthetic stub MCP server, isolated Docker network, no external effect; 30 randomized draws per primary cell):

- At global `debug`, SIGKILL: the observed wrong bindings matched a prediction from the draw alone in 30 of 30 draws (31 wrong bindings at global debug, over 69 in-flight calls).
- At `info,request=debug`: no wrong binding in 30 of 30 draws, since the in-flight call leaves no line with its id; ids still repeat across the restart (437 post-restart access lines over 30 draws carry an id that a pre-crash access line also carries).
- Under SIGKILL every in-flight call that the upstream server recorded had no access line (69 of 69, 72 of 72 and 14 of 14 across three log configurations). Under SIGTERM all 25 held calls also had none: the 5 s default drain deadline force-terminates them, and in all 10 draws the process exited before their lines were written (the source fixes no order between the two).
- The restart line (`version:` at info), per-line timestamps with `duration`, and the `mcp-session-id` header in debug events each contradict every wrong binding we saw. In the 18 draws with a wrong binding (40 bindings at global debug, SIGKILL and SIGTERM), joining on (session, id) or splitting by restart line gave 0 wrong bindings.

**Why it may matter.** An investigator or a SIEM rule that joins on `request.id` alone across a restart can attribute an executed call to the wrong session. When we read your docs on 2026-12-10 (website 8d21a74) they did not mention `request.id`. Website commits 3160e47 and 5fb0070 of the same day now document that the count restarts at 1 when the proxy restarts and that both ids are unique only within one proxy process, which matches what we measured. We describe this as a property of the field; what we add is the conditions under which the wrong binding occurred and which checks catch it.

**Suggestions** (either helps): a process instance id field on every log line, so a reader can scope an id to one process start; or a per-process random prefix or start-time component in the ids. Your docs already state the per-process scope (website 5fb0070), so we no longer suggest a docs note.

**Not included:** any crash technique. The study sends the signal itself from the harness.

**Timeline.** We plan to publish a write-up on 2026-12-28, 14 days from this report. We chose a short window because the id scope is already in your public docs (website 5fb0070) and the report describes no attacker capability. If you would like more time, a review of the wording, or a mention of a fix, please reply here and we will gladly take it into account. The write-up and harness are available to you before then on request.

**Reporter:** Efi Jeremiah (github.com/efij).
