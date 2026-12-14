# Investigator checklist: MCP gateway logs that span a restart

For an incident where you match what MCP tool servers did against a gateway log, and the gateway restarted in the window. Each item points to the result behind it; claim ids are rows in [../reports/claim-ledger.csv](../reports/claim-ledger.csv). Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study.

## Collect

- [ ] Copy the gateway log for the whole window, including the lines of every process before and after each restart. From docker, `docker logs` without `--timestamps`.
- [ ] Keep the startup lines (agentgateway `version: ...`, Docker MCP Gateway `- Reading configuration...`, ContextForge `Starting ContextForge services`). They are the incarnation boundaries D3 and J4a need [R24-C06, R24-C12].
- [ ] Get the upstream MCP servers' own records of what executed. The gateway log alone cannot show a call that has no line [R24-C08].
- [ ] Note the gateway version and its log level at the time. agentgateway's access line carries `request.id` only when the `request` target is at DEBUG, and other events in the request's scope carry it whenever their own level is enabled [R24-C02]; ContextForge at its default level writes no per-call line [R24-C11].
- [ ] If several replicas wrote into one stream, split it per replica before joining (the agentgateway counter is per process; [limitations](../reports/limitations.md) item 6).

## Join

- [ ] Do not look up a call by `request.id` or `connection.id` alone. At global debug, that lookup bound 31 killed calls to another session's line [R24-C05].
- [ ] Join by session plus id, or by incarnation plus id. Both gave 0 wrong bindings in 95 agentgateway draws [R24-C12].
- [ ] Run [Q1, Q2 and Q3](../detections/queries.md). A Q2 hit is a killed call whose id the restarted process reissued.

## Before you cite a line as the record of a call

- [ ] Session: the call's own `mcp-session-id` (from its debug events or the client side) equals the line's `mcp.session.id` (D1 contradicted 31 of 31 wrong bindings at global debug) [R24-C06].
- [ ] Start time: the line's time minus its `duration` is before the restart line, if the call was in the old process (D2 contradicted 31 of 31 at global debug, by construction while the line's duration is shorter than the time since the restart) [R24-C06].
- [ ] Restart line: no startup line lies between the call's events and the line (D3 contradicted 31 of 31 at global debug, by construction once the startup line is kept) [R24-C06].
- [ ] Do not accept "the line is later than the call started" as confirmation. Timestamp order alone contradicted 0 of 31 at global debug [R24-C07].

## Write it up

- [ ] For an executed call with no agentgateway access line, write "outcome not recorded by the gateway", not "did not run". Every in-flight call under SIGKILL had no access line, at all three log configurations tested, a replication of the orphaned effect of arXiv 2611.23353 [R24-C08].
- [ ] For a Docker MCP Gateway or ContextForge start line with no completion line, write "started; completion not recorded" [R24-C10].
- [ ] State the join key you used and the checks you ran, so a reviewer can repeat them.
