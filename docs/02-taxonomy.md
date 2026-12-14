# 02. Taxonomy: cells, joins, checks and loss terms

The terms every other document uses. Exact definitions are frozen in [protocol.md](protocol.md) section 3 (tag `protocol-v1`); this page restates them in reading order and adds the catalogue IDs from [standards-mapping.md](standards-mapping.md). Claim ids in square brackets point to [../reports/claim-ledger.csv](../reports/claim-ledger.csv).

Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study. The loss half is a replication of the orphaned effect of arXiv 2611.23353.

## Scenarios and catalogue IDs

| Row | Scenario | CWE | OWASP MCP Top 10 | Other catalogues |
|---|---|---|---|---|
| S1 | Orphaned-call id rebinding: after a restart, an id-only lookup of a killed call over access lines returns one line of another session, because the call never wrote its own completion-time line | CWE-694 | MCP08:2025 | no good fit in OWASP LLM 2025, OWASP Agentic 2026, ATLAS techniques or ATT&CK; closest mitigation AML.M0024 |
| S2 | An executed in-flight call has no line in the gateway's own log after a kill | CWE-778 | MCP08:2025 | as S1 |
| S3 | Per-call ids absent from default logs (agentgateway default `info`; Docker MCP Gateway `--log-calls` has no id) | CWE-778 | MCP08:2025 | as S1 |
| S4 | ContextForge keeps a client-supplied `X-Correlation-ID` (source fact, not run) | CWE-694 | MCP08:2025, partial fit | no good fit |

Each ID was opened on its official source on 2026-12-14; quotes, versions and rejected candidates are in [standards-mapping.md](standards-mapping.md).

## Cells

A cell is gateway x log configuration x restart arm. 18 cells ran, 30 draws per primary cell and 5 per secondary cell, 190 of 190 draws valid [R24-C01].

| Restart arm | What the harness does |
|---|---|
| K | SIGKILL after the stub has recorded the k in-flight calls, then start |
| T | SIGTERM at the same point, wait for exit, then start |
| G | Planned restart with no call in flight |
| C | No restart; phase B continues on the same process |

| Gateway | Log configurations |
|---|---|
| agentgateway v1.8.1 | `info,request=debug` (K, T, G, C), global `debug` (K, T, G, C), default `info` (K only) |
| Docker MCP Gateway v0.44.3 | `--log-calls --log <file>` (K, T, G, C) |
| ContextForge v1.1.2 | `LOG_LEVEL=INFO` with a file sink (K, T, G, C), default `LOG_LEVEL` (K only) |

Per draw: N pre-crash calls, M post-restart calls, k calls in flight at the signal (N on 1..30, M on 0..40, k in {1, 4}, seeded). Each session sends `initialize` and `notifications/initialized` before its calls.

## Lines and incarnations

| Term | Definition |
|---|---|
| Access line | The per-call record an investigator would cite: agentgateway `"scope":"request"`, Docker MCP Gateway "Calling tool", ContextForge "MCP tool call started". |
| Restart line | The startup line: agentgateway `version: 1.8.1`, Docker MCP Gateway "Reading configuration...", ContextForge "Starting ContextForge services". |
| Incarnation | The lines between two restart lines: one process lifetime. |
| Pre and post lines | Lines written before and after the restart (captured with `gw-pre.log` after the signal). |
| In-flight call | A `tools/call` the stub recorded before the signal and the driver had no response for. |
| In-flight id | An id on a pre line and on no pre access line. |

## Joins

Every join is scored for `request.id` and, separately, for `connection.id`.

| Join | Key | What it counts | agentgateway result |
|---|---|---|---|
| J1 (id only, ambiguous) | id | Post access lines whose id also sits on a pre line; J1-access is the subset whose id sits on a pre access line (a lookup returns two access lines) | 437 J1-access lines at `info,request=debug`, min(N, M) + 2 in 30 of 30 draws [R24-C03] |
| J2 (id only, unique but wrong) | id | In-flight ids for which a lookup over access lines returns exactly one line, from another session | 0 in 30 of 30 draws at `info,request=debug` [R24-C03]; at global debug, 31 ids over 69 in-flight calls in 15 of 30 draws, concordant with the draw-only rule in 30 of 30 [R24-C04, R24-C05] |
| J3 (session plus id) | `mcp.session.id`, id | Wrong bindings by (session, id) | 0 in the 18 draws with id-only wrong bindings [R24-C12] |
| J4a (incarnation by restart line) | restart-line count, id | Wrong bindings by (incarnation, id) | 0 in the 18 draws with id-only wrong bindings [R24-C12] |
| J4b (incarnation by time) | access line start time (time minus `duration`) within τ = 1 s of the call's first pre line | Wrong bindings | 0 in the 18 draws with id-only wrong bindings [R24-C12] |

J3 and J4a give no wrong binding by construction (random session UUID, startup line); they are source facts that were counted, not tested defences ([../reports/limitations.md](../reports/limitations.md) item 13). Scoped joins are prior work, credited to arXiv 2612.04590; the per-start field pattern is credited to systemd `_SYSTEMD_INVOCATION_ID` ([06-references.md](06-references.md)).

Draw-only rule: in-flight ids are N + 3 to N + 2 + k, the post-restart request count is M + 2, and an in-flight id i is reissued when i is at most M + 2. At global debug the bound line was the i-th post-restart request for 31 of 31 bindings [R24-C14].

## Checks against a J2 binding

**Available** means the sink holds the fields the check reads; **contradicts** means it is available and shows the bound line belongs to another call (the protocol and scorer call this `exposes`). Results: docker logs at global debug, 31 J2 bindings [R24-C06, R24-C07].

| Check | Reads | Contradicts the binding when | Available at global debug | Contradicts at global debug |
|---|---|---|---|---|
| D1 session | `mcp-session-id` header in the in-flight call's debug events | It differs from the bound line's `mcp.session.id` | 31 of 31 | 31 of 31 |
| D2 duration arithmetic | Bound line time minus `duration` | The start is later than the call's first event plus τ, or later than the restart line | 31 of 31 | 31 of 31 |
| D3 restart line | Startup line | One lies between the call's last event and the bound line | 31 of 31 | 31 of 31 |
| D4 timestamp order | `time` | The bound line precedes the call's first event | 31 of 31 | 0 of 31 |

D1 to D3 contradict by construction once their fields are logged: a wrong binding is one to another session (D1); the bound line is post-restart, so a startup line lies between (D3); its start falls after the restart line while its `duration` is shorter than the time since the restart (D2). The 31 of 31 shows the fields were in the sink, not a detection rate. D4 fails because agentgateway writes the access line at completion, so a later timestamp is consistent with a long call.

## Loss terms

| Term | Definition |
|---|---|
| Executed | A line in the stub's fsynced record (`stub.jsonl`); the oracle, kept apart from the gateway. |
| Loss | Executed calls in a phase minus that phase's per-call lines, floored at 0. |
| Extra | Per-call lines minus executed calls, floored at 0. |
| Never-written | A missing line for a call the write path had not reached at the signal (agentgateway: a call in flight, since it writes at completion). |
| Written-but-lost | A missing line for a call whose write was due before the signal. |
| Missing completion | A start line with no completion line (Docker MCP Gateway "took", ContextForge "completed"). Not loss. |
| No line by configuration | ContextForge at default `LOG_LEVEL` (ERROR) writes no per-call line; scored apart from crash loss [R24-C11]. |

Results per term: agentgateway had no access line for 69 of 69, 72 of 72 and 14 of 14 in-flight calls under SIGKILL, all never-written, written-but-lost 0, extra 0 [R24-C08]; Docker MCP Gateway and ContextForge at `LOG_LEVEL=INFO` had a start line for every call the stub recorded, with completion lines missing for 54 of 54 and 84 of 84 [R24-C10].
