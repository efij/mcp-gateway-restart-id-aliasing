# Limitations

Research 24, MCP gateway logs after a crash and restart. Each item says what the study does not show and where the evidence for that boundary sits. Items 1 to 6 are the "Not claimed" list of the frozen protocol (`docs/protocol.md` section 16).

## From the frozen protocol

1. **No prevalence.** We give no rate of post-restart id aliasing in deployments and no J2 rate across draws. N, M and k were drawn from a distribution the experimenter chose (protocol section 5), so the 31 J2 ids at global debug in 15 of 30 draws describe that distribution, not any gateway in use. Post-restart id aliasing extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html) and identifier reuse in arXiv 2610.35151; this study measured it in one gateway's access logs, nowhere else.
2. **The binding is visible beyond access lines.** At global debug, the only configuration where J2 occurred, a whole-stream search for the id also returns the killed call's own pre-crash debug events (`docs/adversarial-review.md` AR-01). The wrong binding exists only for a lookup restricted to access lines.
3. **No harm to doc-following investigators.** agentgateway's docs never mention `request.id`; they correlate by session, trace id and time (`docs/related-work.md`, "Investigator guidance"). The charter falsifier's documentation clause was met in R1, and the claim was narrowed to the field after that result.
4. **No production frequency of crashes, restarts or debug logging.** We measured what happens given a restart and a log level, not how often either occurs. Global debug logs full request headers and bodies (AR-15), which makes it an unlikely production setting; `info,request=debug` prints the id without bodies and gave J2 = 0 in 30 of 30 draws.
5. **No host or power loss.** The fault is a process signal (SIGKILL or SIGTERM). None of the three gateways fsyncs its log, and a process kill does not drop page-cache data, so this study says nothing about lines lost when a host or VM goes down.
6. **Multi-replica streams show the same duplicates without a restart.** The counter is a process static (`telemetry.rs:45-46`, AR-16). Any aggregated stream from several replicas carries duplicate `request.id` values with no crash at all. We ran no replica arm.

## From the runs and the setup

7. **agentgateway file sink not measured.** No agentgateway cell had a file sink (`harness/cells.json` sets `file_log: null`), so H-sinks for agentgateway covers docker logs only. Found after the runs and logged in `analysis/discrepancy-log.md`; no run was added.
8. **One host.** Every draw ran on one macOS host under Docker (Intel i5, 8 logical CPUs, 16 GiB; `docs/charter.md` "Environment"), with a load gate at 1-minute load 10. Timing-dependent results (SIGTERM order, reissue seconds) may differ on other hosts.
9. **One version per gateway.** agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and ContextForge v1.1.2, each at one pinned digest. Another version may number, buffer or place its log line differently.
10. **Experimenter-chosen draws.** N uniform on 1 to 30, M on 0 to 40, k in {1, 4}. Small N makes reissue after restart quick; a gateway that served many requests before a crash needs as many post-restart requests before an id is reused (protocol section 4, derived, not measured).
11. **Reissue timing is the harness's request rate.** The bound line came 1.9 to 4.0 s after the restart line (median 2.5 s) because the driver sends calls back to back. Seconds in a deployment follow its own request rate.
12. **SIGTERM result without an explanation.** agentgateway lost 25 of 25 held calls under SIGTERM, inside the registered two-sided range; the pilot lost 8 of 12. The source fixes no order between a forced connection end and process exit, so the count is reported, not explained.
13. **Source facts, not tests.** J3, J4a and J4b give no wrong binding by construction (random session UUID, startup line). We counted them; they are not evidence that any investigator uses them.
14. **No trace sink.** No gateway had tracing or OTLP export configured, so H-leak says nothing about trace attributes.
15. **ContextForge client-supplied correlation id not run.** ContextForge keeps an unvalidated client `X-Correlation-ID` (source fact, `docs/standards-mapping.md` S4). No run measured an effect from it.
16. **Exploratory probe excluded.** The probe in `exploration/probe-2026-12-10/` shaped the design and is never counted as data.

## Review

17. **AI reviews are not the human challenge.** The adversarial review (R2), and the reproduction (R7) were done by AI agents, and the A, B and C claim checks are assigned to AI agents too. Gate G02 part 2, an independent human challenge of the question and design, has not happened and is listed as an owner gate.
