# 05. Decision matrix: what a gateway log record lets you conclude

Use this after an incident, when you have a gateway log that spans a restart and want to say which executed call a line describes. Rows are the records you may hold; columns are the conclusions. Claim ids point to [../reports/claim-ledger.csv](../reports/claim-ledger.csv).

Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study.

## Binding a line to a call (agentgateway v1.8.1)

| You hold | You looked up | Conclude | Do not conclude | Evidence |
|---|---|---|---|---|
| Access lines at `info,request=debug`, one restart | The killed call's id | Nothing from the id: the killed call has no line, and any hit is a later call (J2 = 0 in 30 of 30 draws, so no unique wrong hit was seen) | That the hit is the killed call | [R24-C03] |
| Access lines at global debug, one restart | The killed call's id, and it returned one line | Run D1, D2 or D3 before using it; each contradicted 31 of 31 wrong bindings, by construction once its fields are logged | That the line belongs to the call because it is the only hit or because it is later in time (D4 contradicted 0 of 31) | [R24-C04, R24-C06, R24-C07] |
| Access lines with `mcp.session.id` | (session, id) | The line belongs to that session's request with that id | | [R24-C12] |
| Lines with startup lines kept | (incarnation, id) | The line belongs to that process's request | That ids match across incarnations | [R24-C12] |
| Access lines with `time` and `duration` | Start time against the restart line | A line that started after the restart is not the killed call | | [R24-C06, R24-C12] |
| Two or more access lines with the same id | id | Lines of different requests, possibly different processes (J1-access: 437 at `info,request=debug` over 30 draws) | That they are retries of one call | [R24-C03] |

## Completeness (all three gateways)

This half is a replication of the orphaned effect of arXiv 2611.23353 on three third-party gateways.

| Gateway and configuration | No line for a call | Line with no completion | Evidence |
|---|---|---|---|
| agentgateway, any level tested, SIGKILL | Outcome unknown: every in-flight call ran and had no access line | n/a | [R24-C08] |
| agentgateway, SIGTERM then restart | Outcome unknown: 25 of 25 held calls had no access line | n/a | [R24-C09] |
| Docker MCP Gateway `--log-calls`, SIGKILL | Not seen: every call the stub recorded had a start line | The call started; whether it completed is unknown (54 of 54 in-flight calls) | [R24-C10] |
| ContextForge `LOG_LEVEL=INFO`, SIGKILL | Not seen: every call the stub recorded had a start line | As above (84 of 84) | [R24-C10] |
| ContextForge default `LOG_LEVEL` | Expected for every call: no per-call line exists at that level | n/a | [R24-C11] |

In every row, an independent record of executed effects (the upstream server's own log) is what turns "unknown" into an answer. agentgateway sent no request or connection id header upstream in 95 of 95 draws, so the upstream log cannot be joined to agentgateway by that id [R24-C13].
