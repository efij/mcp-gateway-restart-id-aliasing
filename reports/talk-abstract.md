DRAFT, not published (owner gate). Disclosure to agentgateway is pending; nothing here is public.

# Request ids that restart with the process: MCP gateway logs after a crash

**Speaker.** Efi Jeremiah (github.com/efij)

**Abstract.**

An MCP gateway sits between agents and tool servers, and after an incident its log is what an investigator reads to say which call ran, for which session. What happens to that log when the gateway process dies in the middle of tool calls and comes back?

We killed three open-source MCP gateways, agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and ContextForge v1.1.2, pinned by digest, in 18 cells and 190 of 190 valid draws, and compared each gateway's log with an fsynced record of every call the upstream server executed [R24-C01]. Everything ran offline on an internal Docker network with an inert stub server and synthetic calls.

agentgateway tags access lines with `request.id` and `connection.id`, per-process counters that start at 1, printed only when the `request` target logs at DEBUG [R24-C02]. When we read its docs on 2026-12-10 (website 8d21a74) they did not mention that field, so the result is about the field, not about documented practice; the same day the project documented that both ids restart at 1 and are unique only within one proxy process, which agrees with our measurement [R24-C16]. At `info,request=debug`, an id-only lookup of a killed call returned no wrong binding in 30 of 30 draws [R24-C03]. At global debug, it returned exactly one access line from another session, and that matched a prediction computed from the draw alone in 30 of 30 draws [R24-C04]. Session, duration and restart-line checks each contradicted 31 of 31 of those bindings at global debug under SIGKILL; timestamp order contradicted 0 of 31 [R24-C06, R24-C07]. In the 18 draws where the id-only lookup gave a wrong binding (40 bindings), session-plus-id and restart-aware joins gave 0 [R24-C12]. We call this post-restart id aliasing; it extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html) and identifier reuse in arXiv 2610.35151 to MCP gateway access logs.

The second half replicates the orphaned effect of arXiv 2611.23353 on these gateways. agentgateway writes its line when a call ends and had no access line for any in-flight call under SIGKILL (69 of 69 at global debug, 72 of 72 at `info,request=debug`, 14 of 14 at default `info`); the two gateways that log before forwarding, ContextForge at our `LOG_LEVEL=INFO` test setting, had a start line for every call the stub recorded [R24-C08, R24-C10]. ContextForge at its default level writes no per-call line at all [R24-C11].

Attendees leave with a join table that says which key or check prevents the wrong binding, jq queries tested against every recorded draw, two checklists, and a harness whose report regenerates byte for byte offline [R24-C15].

**Demo.** Offline: `make report` regenerates every number, then a replay of one recorded global debug draw shows the killed call's id reissued to another session after the restart line.

**Not claimed.** No prevalence and no rate of aliasing in deployments; no harm to investigators who follow the docs; no technique to crash a gateway; nothing about host or power loss. At global debug a whole-stream id search also returns the killed call's own debug events ([limitations.md](limitations.md)).
