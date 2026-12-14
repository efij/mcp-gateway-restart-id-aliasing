# Signals: request ids across an agentgateway restart

Three signals over one agentgateway v1.8.1 log stream (docker logs or a file sink, JSON lines). Each is a jq query in this folder; [queries.md](queries.md) has the commands, the output fields and a run over every committed trace. Claim ids point to [../reports/claim-ledger.csv](../reports/claim-ledger.csv).

Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study.

The stream must keep the startup line (`version: 1.8.1`), the `time` and `duration` fields, and lines from both processes. The access line carries `request.id` only when the `request` target logs at DEBUG [R24-C02]; at default `info` our runs printed no id, so there is nothing to query.

| Signal | Query | What it flags | Meaning | What to do | Evidence |
|---|---|---|---|---|---|
| Q1 id seen in two incarnations | [id-incarnations.jq](id-incarnations.jq) | A `request.id` on access lines in more than one incarnation (J1-access) | Normal after any restart with traffic: the counter starts at 1 again. An id-only lookup returns lines of two processes | Join by session plus id or by incarnation, never by id alone | Over the committed traces Q1 equals the scorer's J1-access per cell (437 at `info,request=debug` K, 404 at global debug K) [R24-C03]; [results.md](../analysis/results/results.md) "Secondary joins" |
| Q2 in-flight id bound across a restart | [inflight-rebound.jq](inflight-rebound.jq) | An id with events but no access line in one incarnation, whose only access line sits in a later incarnation (J2), with D1, D2 and D3 per hit | The id-only lookup would bind the killed call to another session's line | Report the killed call's outcome as unknown from the gateway log; use the upstream record | Q2 equals the scorer's J2 ids in every agentgateway draw: 31 at global debug K, 9 at global debug T, 0 elsewhere; D1, D2 and D3 true for 31 of 31 at global debug K [R24-C05, R24-C06] |
| Q3 access line that started before its restart line | [start-before-restart.jq](start-before-restart.jq) | A post-restart access line whose start (time minus `duration`) precedes the latest restart line | Only a call that outlived the old process could produce it; such a line would be a real carry-over, not an alias | Investigate that line by hand | 0 lines in all 95 agentgateway draws; consistent with J4b 0 wrong bindings [R24-C12] |

## Not covered

- Docker MCP Gateway `--log-calls` lines carry no id and no timestamp ([results.md](../analysis/results/results.md) "H-sinks"), so there is nothing to alias; the signal there is a "Calling tool" line with no "took" line (missing completion, 54 of 54 in-flight calls under SIGKILL [R24-C10]).
- ContextForge generates uuid correlation ids, which do not repeat after a restart; its client-supplied `X-Correlation-ID` was not run ([../docs/standards-mapping.md](../docs/standards-mapping.md) S4).
- Calls with no line (the orphaned effect of arXiv 2611.23353, replicated here): no log query can show a call with no line. Compare against the upstream server's own record [R24-C08].
- Multi-replica streams: Q1 fires with no restart because the counter is per process (limitation 6 in [../reports/limitations.md](../reports/limitations.md)). Split by replica before running the queries.
