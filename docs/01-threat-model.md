# 01. Threat model: MCP gateway logs across a crash and restart

Date: 2026-12-10 (R3), numbered for the reading order at R9. The R3 record is [threat-model.md](threat-model.md); this copy differs only in this header and section 8. Read with [docs/protocol.md](protocol.md) (frozen at `protocol-v1`).
Inputs: `docs/charter.md`, `docs/novelty-decision.md`, `docs/related-work.md`, `docs/adversarial-review.md` (cited as AR-nn), `exploration/probe-2026-12-10/RESULT.md` and its runs, plan `~/.claude/plans/research-24/2026-12-10-study.md` (Revision 1 cited as RVn, Revision 2 as R2-n; Revision 2 wins), lead `prior-art.md` "Log ordering per gateway" in `../leads/lead-20261208-when-three-open-source-mcp/` (cited as lead-pa).

Diagrams:

- Threat model: `diagrams/rendered/threat-model.html` (interactive), `.svg`, `.png`. Source: `diagrams/src/threat-model.json`.
- Mechanism: `diagrams/rendered/orphaned-call-rebinding-sequence.html`, `.svg`, `.png`. Source: `diagrams/src/orphaned-call-rebinding-sequence.json`. Built from probe run `debug-rep1`.
- archify `finalize` passed validate, deliver, check and browser-check for both; the passing receipts are in `diagrams/rendered/review-2/` (the top-level `threat-model.finalize*.json` is the earlier run that had no browser). Automated checks only; the PNGs were looked at once, no further visual review.

Concept wording (revised 2026-12-14, publishability round 2): orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html). Definition: a call killed before its completion-time access line leaves its id, visible only in its earlier debug lines, with no access line of its own, so once the restarted counter reissues that id a lookup over access lines returns exactly one line, and it belongs to another session. Id reuse across a restart alone (the earlier name, post-restart id aliasing) is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study. The loss half is the orphaned effect of arXiv 2611.23353, measured on three third-party MCP gateways.

## 1. System in one paragraph

An MCP client opens a session with a gateway and sends `tools/call` requests. The gateway forwards each call to an upstream MCP server and writes log lines: agentgateway v1.8.1 writes its access line when the request ends (`impl Drop for DropOnLog`, log.rs:1563, lead-pa) through a 10,000-line in-memory queue to stdout (telemetry.rs:245-248); Docker MCP Gateway v0.44.3 writes "Calling tool" before forwarding, unbuffered to stderr (log_calls.go:33, log.go:10, :25-29); ContextForge v1.1.2 writes "MCP tool call started" at INFO before invoking the transport (tool_service.py:7027-7033, :7036), and its default `LOG_LEVEL` is ERROR (config_sections.py:92). agentgateway numbers requests and connections with process-static counters that start at 1 (telemetry.rs:45-46, :73-77) and prints them only when the `request` target is at DEBUG (log.rs:1945-1956). When the gateway process dies and restarts, the counter starts again at 1. After the fact, an investigator reads the gateway's log and tries to match executed effects to log lines.

## 2. Assets

| Asset | Why it matters | Where it lives in the study |
|---|---|---|
| A1 Gateway log as forensic evidence | The record an investigator cites for "which call ran, for which session, with what result". Its integrity question here is binding (does a line belong to the call it seems to describe) and completeness (does every executed call have a line). | `gw-all.log` (docker json-file logs over both incarnations), `gw-pre.log` (captured after the signal, before restart), bind-mounted file where the gateway or its entrypoint writes one (`gwlog/gw-file.log`, harness score.py) |
| A2 Upstream effect record | Ground truth of what executed. The study's oracle; in a deployment, the upstream server's own records if it keeps any. | `stub.jsonl`, one fsynced line per executed call with `call_uid` and received headers (probe `stub_mcp.py`) |
| A3 Incarnation markers | What separates the old process's lines from the restarted one's: the startup line (`version: 1.8.1`, run.rs:55, at info), per-line timestamps (telemetry.rs:453 text, :612-618 JSON), access-line `duration`. | Same sinks as A1; whether each sink keeps them is measured (H-sinks, R2-8) |
| A4 Request and connection ids beyond the log | If `request.id` or `connection.id` reach other records, the rebinding reaches them too. | Upstream request headers (stub), client response headers (driver), `/metrics`, trace or OTLP output (H-leak, R2-7) |

## 3. Trust boundaries

| Boundary | What crosses it | Who controls each side |
|---|---|---|
| T1 Gateway process lifetime | Counter state (`NEXT_REQUEST_ID`, `NEXT_CONNECTION_ID`) lives in process memory only; it does not cross a restart. | Gateway code; the operator who restarts it. |
| T2 Gateway to log sink | Log lines, written at call start (Docker MCP Gateway, ContextForge at INFO) or at completion (agentgateway). A user-space queue sits between write call and sink for agentgateway. | Gateway code writes; Docker or the file system keeps. |
| T3 Gateway to upstream server | The executed effect. Once the upstream server acts, the effect exists whether or not the gateway logs it. | Upstream server operator. |
| T4 Log store to investigator | Lines read after the fact, possibly filtered to access lines, possibly aggregated with lines from other processes. | Investigator and their tooling. |
| Network boundary (study only) | Nothing: the `r24-*` Docker network is `--internal`, no egress (charter "Safety and isolation"). | Owner. |

## 4. Actors

- **The fault (not an attacker).** A process kill (SIGKILL), a termination followed by restart (SIGTERM), or a planned restart. The study injects these itself; no technique to force a crash is studied or written (charter "Out of scope").
- **An attacker who can crash the gateway gains no further capability.** Killing the gateway already needs host access or a denial-of-service bug. The weakness is forensic integrity (CWE-694 pattern, probe RESULT.md "Security relevance"): it degrades what the log can prove afterwards, it grants no access, data or execution. The study makes no claim about such an attacker beyond that sentence.
- **The investigator.** Joins gateway log lines to executed effects after an incident. Two personas, kept apart (RV4, novelty-decision.md "Investigator persona check"):
  - Docs-following: correlates by time, session or trace id, which is what agentgateway's docs show (view.md:260, mcp-observability.md:82, examples/microsoft-intune/README.md:312). At website 8d21a74, read in R1 on 2026-12-10, the docs did not mention `request.id` (search-log D-2, D-5); website commits 3160e47 and 5fb0070 of the same day now document both ids as per-process counters that restart at 1 [R24-C16]. This persona does not make the id-only join; R1 recorded this as the charter falsifier's documentation clause being met.
  - Field-reading: has turned on debug output (debug.md:84 shows how), sees `request.id` on access lines and treats it as a per-request key. Nothing in the docs says it restarts at 1. This is the persona the rebinding half studies.
    - Update 2026-12-14 [R24-C16]: this records the agentgateway docs at website 8d21a74, as read in R1, and stays as written. Website commits 3160e47 and 5fb0070 (2026-12-10) now document `request.id` and `connection.id`: "The count restarts at 1 when the proxy restarts", and both ids are unique only within one proxy process (`docs/evidence/agw-website-5fb0070-attribute-reference.md:62`, `docs/related-work.md` addendum 2026-12-14). Applies to "Nothing in the docs" in the line above.
- **The operator.** Chooses the log level and sink, and restarts the gateway. The log configuration decides whether `request.id` appears at all (default `info`: it does not, log.rs:1945).

## 5. Entry points

| Id | Entry point | Condition | Measured by |
|---|---|---|---|
| E1 | Process kill with k calls in flight | SIGKILL after the stub has recorded the in-flight calls | H-loss, H-alias, H-info |
| E2 | Termination then restart | SIGTERM, wait, start | H-loss (two-sided), J1 |
| E3 | Planned restart with no call in flight | stop with nothing in flight, start | J1 only (no in-flight call exists) |
| E4 | Counter reissue after restart | post-restart request count reaches a pre-crash id (draw-only rule, protocol section 4) | H-alias |
| E5 | Log level that prints the id | global `debug` or `info,request=debug` | H-alias vs H-info |
| E6 | Ids leaving the log | headers, `/metrics`, traces | H-leak |

## 6. Mechanism (probe evidence)

From `exploration/probe-2026-12-10/runs/debug-rep1/gw-all.log` (exploratory, never reused as pilot or confirmatory data):

- :172, 00:37:59.326721Z: debug event of the in-flight `tools/call`, `request.id` 11, `connection.id` 11, session header of session A.
- No access line with `request.id` 11 before the kill; the stub recorded and executed the call (`stub.jsonl`).
- :178, 00:38:00.946742Z: `version: 1.8.1`, the restart line.
- :357, 00:38:03.602878Z: access line, `request.id` 11, `connection.id` 11, `http.status` 200, `mcp.method.name` tools/call, session B, `duration` 49ms.

A lookup over access lines for id 11 returns that one line, from session B. An id search over the whole stream also returns 7 pre-crash and 9 post-restart lines with id 11 (AR-01), so the duplicate is visible outside the access lines; the protocol counts which checks contradict it (D1 to D4). Same outcome in 5 of 5 debug crash runs, 0 of 5 at `info,request=debug`, 0 of 2 no-kill controls (RESULT.md table).

## 7. Out of scope

- Any technique that forces a gateway to crash, and any payload beyond benign canary strings and integers (charter).
- Hosted gateways, third-party MCP servers, live deployments.
- Host or VM power loss: none of the three gateways fsyncs (lead-pa "Implications"), and a process kill does not drop page-cache data, so the study measures user-space ordering and buffering only.
- Multiple gateway replicas. The counter is a process static, so any aggregated multi-replica stream already shows duplicate ids with no restart, inferred from source and not tested (AR-16, R2-15); stated as a limitation, no replica arm.
- Client-chosen duplicate ids (ContextForge keeps a client `X-Correlation-ID`, lead prior-art-cycle4.md; bifrost #9693, litellm #55084): adjacent work, not measured.
- Log tampering by an attacker with write access to the sink.

## 8. What the confirmatory runs showed

Results against these entry points are in [03-results.md](03-results.md). Diagrams: [threat-model.svg](../diagrams/rendered/threat-model.svg), [orphaned-call-rebinding-sequence.svg](../diagrams/rendered/orphaned-call-rebinding-sequence.svg). E5 decided the rebinding half: J2 = 0 in 30 of 30 draws at `info,request=debug` [R24-C03] and rule concordance in 30 of 30 draws at global debug [R24-C04]. E1 decided the loss half for agentgateway: 69 of 69, 72 of 72 and 14 of 14 in-flight calls had no access line [R24-C08]. E6: no id header upstream or in responses in 95 of 95 draws; no trace sink was configured [R24-C13].
