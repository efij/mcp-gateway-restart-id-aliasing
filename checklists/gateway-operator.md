# Gateway operator checklist: logs that survive a restart

For teams running an MCP gateway whose logs may become incident evidence. Results are from agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and ContextForge v1.1.2 at pinned digests [R24-C01]; check your own version before relying on them. Claim ids are rows in [../reports/claim-ledger.csv](../reports/claim-ledger.csv). Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study.

## Log configuration

- [ ] Decide which per-call line you need and confirm your level writes it. agentgateway default `info` prints no `request.id` [R24-C02]; ContextForge default `LOG_LEVEL` (ERROR) wrote no per-call line for 232 calls the stub recorded [R24-C11]. We ran ContextForge at INFO as a test setting; its v1.1.2 docs disagree on a production level ([limitations](../reports/limitations.md) item 17).
- [ ] If you turn on agentgateway ids, prefer `info,request=debug` to global debug: it gave J2 = 0 in 30 of 30 draws [R24-C03], and global debug also logs full request headers and bodies ([limitations](../reports/limitations.md) item 4).
- [ ] Keep `mcp.session.id`, `time` and `duration` on access lines; the joins and checks that prevented every wrong binding read them [R24-C06, R24-C12].

## Sinks and retention

- [ ] Ship the startup line with the access lines. Filtering to access lines only removes the incarnation boundary D3 and J4a need [R24-C06, R24-C12].
- [ ] Keep one stream per replica, or add a replica field before aggregation: the agentgateway counter is per process (limitations item 6).
- [ ] Note that the agentgateway file sink was not measured in this study; docker logs kept restart lines and timestamps in 95 of 95 draws ([results.md](../analysis/results/results.md) "H-sinks").

## Restarts and crashes

The loss results below are a replication of the orphaned effect of arXiv 2611.23353 on these gateways.

- [ ] Record each restart (time, reason, replica) outside the gateway log, so investigators can find the boundary even if a sink drops lines.
- [ ] Expect agentgateway to leave no access line for calls in flight at a SIGKILL (69 of 69 at global debug, 72 of 72 at `info,request=debug`, 14 of 14 at default `info`) or held through a SIGTERM restart (25 of 25) [R24-C08, R24-C09].
- [ ] Keep the upstream MCP servers' own call records: they were the only place the calls with no gateway line showed up [R24-C08].

## Monitoring

- [ ] Alert on [Q2](../detections/queries.md) hits after a restart: an in-flight id reissued by the restarted process [R24-C05, R24-C06].
- [ ] Treat Q1 hits after a restart as expected (J1-access 437 at `info,request=debug` over 30 draws) [R24-C03]; they mean id-only joins are unsafe, not that something broke.
