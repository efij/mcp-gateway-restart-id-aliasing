# 04. Controls

What gateway maintainers, operators and investigators can do about the two results. Each control names the measured result it rests on; where a control was not tested in this study, the row says so. Claim ids point to [../reports/claim-ledger.csv](../reports/claim-ledger.csv).

Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study. The loss half is a replication of the orphaned effect of arXiv 2611.23353.

## Investigators

| Control | Why | Evidence |
|---|---|---|
| Never join gateway lines to effects by `request.id` or `connection.id` alone across a restart | At `info,request=debug` J2 was 0 in 30 of 30 draws, but at global debug the id-only lookup bound 31 in-flight ids to another session's line | [R24-C03, R24-C05] |
| Join by session plus id (J3) | 0 wrong bindings in the 18 draws where the id-only lookup gave one (40 bindings at global debug) | [R24-C12] |
| Split the stream into incarnations at each startup line and join within one (J4a) | 0 wrong bindings in the same 18 draws; zero by construction once the startup line is kept (AR-12) | [R24-C12] |
| Compute each access line's start (time minus `duration`) and drop lines that started after the restart (J4b, D2) | J4b 0 wrong bindings; D2 contradicted 31 of 31 at global debug (by construction while the line's duration is shorter than the time since the restart) | [R24-C06, R24-C12] |
| Compare the session header in the call's own debug events with the bound line's session (D1) | Contradicted 31 of 31 at global debug (by construction once the header is logged) | [R24-C06] |
| Do not treat "the line came after the call started" as confirmation (D4) | Timestamp order contradicted 0 of 31 at global debug | [R24-C07] |
| Treat a missing agentgateway access line as "outcome unknown", not "did not run" | Every in-flight call under SIGKILL had no access line, at all three log configurations; 25 of 25 held calls under SIGTERM | [R24-C08, R24-C09] |
| Get an independent record of what ran (the upstream server's own log) before concluding anything from the gateway log | The loss counts above were only visible against the stub's own record | [R24-C08, R24-C10] |

Step-by-step version: [../checklists/investigator.md](../checklists/investigator.md). Queries: [../detections/queries.md](../detections/queries.md).

## Operators

| Control | Why | Evidence |
|---|---|---|
| Keep the gateway's startup line and per-line timestamps in the sink you will investigate from | D2, D3 and J4a read them; at global debug they were available for 31 of 31 bindings in docker logs | [R24-C06] |
| Know your log level: agentgateway default `info` prints no `request.id`; `info,request=debug` prints it on access lines only | J2 = 0 at `info,request=debug` in 30 of 30 draws | [R24-C02, R24-C03] |
| Avoid global debug in production for this reason among others: it logs full request headers and bodies | Protocol section 16 (AR-15); limitation 4 | [../reports/limitations.md](../reports/limitations.md) |
| For ContextForge, set `LOG_LEVEL=INFO` if you need per-call lines | At the default level 232 calls the stub recorded left no per-call line. INFO was our test setting; the v1.1.2 docs disagree on a production level (limitation 17) | [R24-C11] |
| Do not aggregate several agentgateway replicas into one stream and join by id | The counter is a process static, so replicas share ids with no restart at all (limitation 6, not run) | [R24-C02] |
| Prefer a gateway or configuration that writes a per-call line before forwarding when completeness after a crash matters | Docker MCP Gateway and ContextForge at INFO had a start line for every call the stub recorded; agentgateway, which writes at completion, had no line for any in-flight call | [R24-C08, R24-C10] |

Step-by-step version: [../checklists/gateway-operator.md](../checklists/gateway-operator.md).

## Gateway maintainers (not tested here)

These follow from the mechanism; no patched gateway was run.

| Control | Rationale | Prior use |
|---|---|---|
| Add a per-process start identifier (random, or a start epoch) to every line, or make the request id unique across restarts | Removes the duplicate key; J4a shows the restart line already separates incarnations when kept | systemd `_SYSTEMD_INVOCATION_ID`; herddb #848 fixed transaction id reuse with an epoch; MCPJam inspector #3633 (merged 2026-08-02) already mints MCP RPC log event ids as a per-process nonce plus counter, "so ids never repeat across a restart" ([06-references.md](06-references.md)) |
| Document that `request.id` and `connection.id` restart at 1 | Done upstream: website commits 3160e47 and 5fb0070 (2026-12-10) state that the count restarts at 1 when the proxy restarts and that both ids are unique only within one proxy process. At 8d21a74, read in R1, the docs did not mention the access-log `request.id` [R24-C16] | |
| Write a start line before forwarding a call, as Docker MCP Gateway and ContextForge at INFO do | Those two had a start line for every call the stub recorded under SIGKILL [R24-C10] | arXiv 2609.38266 (record before effect) |

The agentgateway private report was sent on 2026-12-14 (GHSA-rrxm-f7vr-v5xj); its text is in [disclosure.md](disclosure.md).
