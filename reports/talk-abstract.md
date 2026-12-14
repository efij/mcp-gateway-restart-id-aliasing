DRAFT, not published (owner gate). Disclosure to agentgateway is pending; nothing here is public.

# After an MCP gateway restart, a killed call's id can point to another session

**Speaker.** Efi Jeremiah (github.com/efij)

**Format and venue.** A 30-minute talk for a DFIR or Blue Team village, or a hands-on workshop slot. It is a measurement and an investigator's join table, not a new vulnerability class, so it is not pitched to a main track.

**Abstract.**

After an incident, an investigator reads an MCP gateway's log to say which tool call ran and for which session. What does that log show when the gateway was killed in the middle of calls and came back?

We killed three open-source MCP gateways (agentgateway v1.8.1, Docker MCP Gateway v0.44.3, ContextForge v1.1.2) in 18 cells and 190 valid draws on an offline Docker network, and compared each gateway's log with an fsynced record kept by an inert stub server [R24-C01]. The in-flight calls were built by the harness, which held each one 8 s and sent the signal while it was held.

agentgateway's `request.id` and `connection.id` are per-process counters that start at 1; the access line carries them only when the `request` target logs at DEBUG [R24-C02]. This is known: the project's docs say since 2026-12-10 that both ids restart at 1 and are unique only within one proxy process [R24-C16], and MCPJam inspector PR #3633 already gives MCP log event ids a per-process nonce so they never repeat across a restart. What we add is when it bites and what catches it. A reused id of a completed call finds two access lines, which an investigator sees; a killed call never wrote its completion-time line, so its reused id finds one line, the wrong one [R24-C03, R24-C08]. At `info,request=debug` no line carried the killed call's id in any draw, so an id-only lookup found no wrong line in 30 of 30 draws [R24-C03]. At the non-default global debug level it returned another session's line exactly where a rule computed from each draw predicted, in 30 of 30 draws [R24-C04]; that agreement is deterministic and confirms the code path, not a rate. Session, duration and restart-line checks each contradicted 31 of 31 of those bindings, and timestamp order contradicted none. All four outcomes hold by construction: the session check because a wrong binding is defined as one to another session, the restart line because the bound line is a post-restart line, duration arithmetic whenever the bound line's duration is shorter than the time since the restart, and timestamp order because the access line is written at completion, so a later time fits a long call. What was measured is that the fields were in the log sink [R24-C06, R24-C07]. In the 18 draws where the id-only lookup went wrong (40 bindings), session-plus-id and restart-aware joins gave 0 wrong bindings, also by construction [R24-C12]. We call the interaction orphaned-call id rebinding; it extends the orphaned effect of arXiv 2611.23353 and CWE-694.

The second half replicates the orphaned effect of arXiv 2611.23353. agentgateway writes its access line when a call ends and had no access line for any in-flight call under SIGKILL (69 of 69 at global debug, 72 of 72 at `info,request=debug`, 14 of 14 at default `info`) [R24-C08]. Docker MCP Gateway and ContextForge, at our `LOG_LEVEL=INFO` test setting, log before forwarding and had a start line for every in-flight call the stub recorded [R24-C10]. At its default level ContextForge writes no per-call line at all [R24-C11].

Attendees leave with the join table, jq queries tested against every recorded draw, two checklists, and a harness whose report regenerates byte for byte offline from the committed input bundle (the same scoring code rerun, not a rerun of the gateways) [R24-C15].

**Demo.** Offline: `make report` regenerates every number, then a replay of one recorded global debug draw shows the killed call's id reissued to another session after the restart line.

**Not claimed.** No prevalence and no rate of the wrong binding in deployments; no harm to investigators who follow the docs; no technique to crash a gateway; nothing about host or power loss. At global debug a whole-stream id search also returns the killed call's own debug events ([limitations.md](limitations.md)).
