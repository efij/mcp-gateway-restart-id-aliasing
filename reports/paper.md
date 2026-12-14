# After an MCP gateway restart, a killed call's id can point to another session

Efi Jeremiah (github.com/efij). Draft, 2026-12-14. Research id `research-24`, repository efij/mcp-gateway-restart-id-aliasing (private).

Claim ids in square brackets point to rows in `reports/claim-ledger.csv`, which gives the evidence file, line and run ids for each. PDF: not built (no offline tool; pandoc, typst and LaTeX are not installed).

## Abstract

We killed three open-source MCP gateways in the middle of tool calls and compared each gateway's own log with an fsynced record of every call the upstream server executed: agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and IBM ContextForge v1.1.2, pinned by digest, 190 valid draws of 190 in 18 cells [R24-C01]. The study had two halves.

The rebinding half asks what agentgateway's `request.id` points to after a restart. The field is a per-process counter that starts at 1 [R24-C02]. The charter's pre-stated falsifier had a documentation clause, and R1 found it met: the agentgateway docs at website commit 8d21a74, read on 2026-12-10, did not mention `request.id`, and the default `info` level does not print it, so no investigator following those docs made an id-only join. We narrowed the claim after that result, from investigative practice to the field itself. The same day, the project changed its docs (website commits 3160e47 and 5fb0070, 2026-12-10): they now name `connection.id` and `request.id` as keys for matching spans to the proxy's log lines, and state that the count restarts at 1 when the proxy restarts and is unique only within one proxy process [R24-C16]. That agrees with what we measured. MCPJam inspector PR #3633 (merged 2026-08-02) had already given MCP RPC log event ids a per-process nonce so they never repeat across a restart. Id reuse across a restart and a fix were therefore stated in the MCP ecosystem before this study; our contribution is its interaction with the orphaned effect, the conditions under which the wrong binding occurred, and the joins and checks that prevent it. At `info,request=debug`, the narrower configuration that prints the id, an id-only lookup of the in-flight call returned no wrong binding (J2 = 0) in 30 of 30 draws: no line at that level carried the killed call's id in any draw, which we observed rather than derived, since the formatter would tag any enabled in-scope event; given that absence, J2 = 0 follows from the join's definition [R24-C03]. At global debug, the observed J2 ids matched a prediction computed from the draw alone in 30 of 30 draws [R24-C04]. That concordance is deterministic: it confirms the counter code path under our harness, not a rate of anything in deployments. The in-flight calls are built by the harness, which holds each one 8 s (`hold_s`) and signals while it is held, and the wrong binding needs the non-default global debug level. At global debug there were 31 J2 ids over 69 in-flight calls in 15 of 30 draws, a count set by our draw distribution and not a rate [R24-C05]. At global debug, three checks an investigator can run (session header, duration arithmetic, restart line) each contradicted 31 of 31 J2 bindings, and timestamp order alone contradicted 0 of 31; all four hold by construction: the session check and the restart line because a wrong binding is a post-restart line of another session, duration arithmetic whenever the bound line's duration is shorter than the time since the restart, and timestamp order because the access line is written at completion [R24-C06, R24-C07]. Where the id-only lookup gave a wrong binding (40 bindings in 18 draws at global debug, SIGKILL and SIGTERM), session-scoped and restart-aware joins gave 0, also by construction [R24-C12]. The wrong binding is silent because of an interaction: a completed pre-crash call's reused id finds two access lines, which an investigator sees, but the killed call never wrote its completion-time line, so its reused id finds exactly one [R24-C03, R24-C08]. We call this orphaned-call id rebinding; it extends the orphaned effect of arXiv 2611.23353 and CWE-694.

The loss half is a replication of the orphaned effect of arXiv 2611.23353 on three third-party gateways. agentgateway writes its access line when a call ends and had no access line for any in-flight call under SIGKILL at three log configurations (69 of 69, 72 of 72 and 14 of 14) or for any held call under SIGTERM (25 of 25) [R24-C08, R24-C09]. Docker MCP Gateway and ContextForge at `LOG_LEVEL=INFO` write a line before forwarding and had a start line for every call the stub recorded, with only the completion lines missing [R24-C10]. ContextForge at its default log level writes no per-call line at all, a configuration fact [R24-C11]. Source reading predicted the registered directions before the confirmatory runs, and every result fell inside them, except the agentgateway file sink, which was not measured. The contribution is not id reuse across a restart, which the agentgateway docs and MCPJam #3633 already state or fix, but its interaction with the orphaned effect, the measured conditions of the wrong binding, the joins and checks that prevent it, and an analysis that the same scoring code reruns offline from the committed input bundle byte for byte (the gateways were not rerun) [R24-C15].

## 1. Introduction

An MCP gateway sits between agents and tool servers. After an incident, an investigator matches what the tool servers did against what the gateway logged. Two things can go wrong in that log when the gateway process dies: a call that ran may have no line, and a line may seem to describe a call it does not.

agentgateway v1.8.1 tags each access line, when the `request` target logs at DEBUG, with `request.id` and `connection.id`. Both come from process-static counters that start at 1, and the log formatter also adds them to any other event inside the request's scope whose level is enabled, such as the debug events at global debug [R24-C02]. When the process is killed and restarted, the counters start again. A call that was in flight at the kill never gets an access line, because agentgateway writes that line when the call ends. Once enough post-restart requests have arrived, a post-restart call from another session gets the same id. A lookup of the killed call's id over access lines then returns exactly one line, and it belongs to a different session.

The id reuse alone is CWE-694 ("The product uses multiple resources that can have the same identifier, in a context in which unique identifiers are required", https://cwe.mitre.org/data/definitions/694.html) and the identifier reuse hazard stated for host audit data in arXiv 2610.35151, and agentgateway's docs now state it for these ids (section 2.4). What makes the lookup silent is its interaction with the orphaned effect of arXiv 2611.23353. A completed pre-crash call's reused id finds two access lines, which an investigator sees. The killed call never wrote its line, so its reused id finds exactly one, and it belongs to another session. The same crash-and-reuse wrong binding is described for protocol replies in arXiv 2611.23811, where a rebooted client reuses a request id and takes a late reply to the old request for the new one [24]. We call its appearance in gateway access logs orphaned-call id rebinding; it extends the orphaned effect and CWE-694. An earlier draft named the plain reuse "post-restart id aliasing"; because the vendor docs state that, we no longer treat it as a concept of this study (`docs/novelty-decision.md`, addendum for publishability round 2). The reuse mechanism itself is old: databases, mobile clients and TCP have all hit counters that restart at 1 (section 2).

Three limits shape everything below. The docs we read at R1 did not point investigators at `request.id`, so this is a property of a field, not of documented practice; since 2026-12-10 the docs name the id as a log join key and state that it is unique only within one proxy process (section 2.4). The default log level does not print the id. And at global debug, the only configuration where the wrong binding occurs, a whole-stream search for the id also returns the killed call's own debug events, so the duplicate is visible to anyone who looks beyond access lines.

The questions, hypotheses, predictions, cells and sample sizes were frozen in `docs/protocol.md` (tag `protocol-v1`, sha256 `1e9a5be8...5385`) after a pilot and before any confirmatory draw.

## 2. Background and related work

### 2.1 Identifier reuse (the parents of the rebinding half)

arXiv 2610.35151 (Heinzl and Nissl, SoK on temporal reasoning in host intrusion detection) lists identity assumptions that audit conclusions rest on; its Table 4 names the condition "process identifiers are not reused within the horizon", and its text notes that "none states how process identity is maintained under reuse". CWE-694 names the weakness in general terms. Neither names a log counter, a gateway or a restart. Outside the MCP domain, the same restart-at-1 mechanism and a wrong-owner binding are reported for database transaction ids (herddb #848, fixed with an epoch), for request ids in a mobile client runtime (react-native #60712) and as a design requirement in a hardware NoC project (nocloom #69). RFC 9293 answers crash reuse in TCP with a quiet time. In proxy logs, an nginx user reported in 2015 that the connection id resets on restart and complicates log analysis [25]. The closest statement of the full interaction is arXiv 2611.23811 [24]: after a client reboot its volatile request-id counter repeats, and a delayed reply to the earlier request is taken as the reply to the new one; the fix is a per-boot UUID.

Adjacent, and not a prior application: LLM gateways that key their log stores on a client-chosen request id drop or overwrite rows when clients reuse it (bifrost #9693 and #5348, litellm #55084). The cause there is client input, not a counter reset by a restart, and the effect is loss, not a wrong binding.

We found no prior work that reports or measures restart-induced reuse of a gateway's own request id in MCP gateway access logs, searched on 2026-12-14 (`docs/search-log.md` passes 5 and 6; the domain ledger is in `docs/novelty-decision.md`). After pass 5 an independent review found MCPJam inspector PR #3633, which prevents restart reuse of MCP log event ids without reporting or measuring it (section 2.3), and the G02 prior-art challenge (pass 6) found arXiv 2611.23811, which states the crash-and-reuse wrong binding for protocol replies. The contribution here is the measurement in MCP gateway logs and the join controls, not the mechanism.

### 2.2 Orphaned effects (the parent of the loss half)

arXiv 2611.23353 (Song Xu) injects ten faults into a self-built agent tool-action runtime and scores outcomes against a target-side oracle. Its outcome table defines the orphaned effect: "The oracle observes an external effect but the ledger has no terminal record". Our loss half is that measurement on a different system under test, three third-party MCP gateways, using their name and their oracle design. arXiv 2611.40782 (Shaw) kills its own policy decision point and names "extend the matrix to the MCP gateway and egress paths" as future work. arXiv 2611.41784 (Theodoro) runs an unmodified agentgateway in a capture-recapture rig but never kills it. None of the three counts executed calls missing from a third-party gateway's own log after a kill.

### 2.3 Fixes that already exist

The joins that avoid the wrong binding are prior work, and we credit them. arXiv 2612.04590 (Pan and Wang) states for MCP that "Another connection may reuse the same numeric ID ... We therefore join IDs by connection, type, and value"; our session-plus-id join (J3) follows that rule. systemd's journal carries `_SYSTEMD_INVOCATION_ID`, "the invocation ID for the runtime cycle of the unit", which is the per-start field our restart-aware join (J4a) imitates with agentgateway's startup line. W3C Trace Context and the OpenTelemetry SDK generate random trace ids, which do not repeat after a restart. Inside the MCP ecosystem, MCPJam inspector PR #3633 (merged 2026-08-02) mints RPC traffic-log event ids as a per-process nonce plus counter, because "The nonce is per PROCESS, so ids never repeat across a restart" (`docs/evidence/mcpjam-inspector-1c88b8a3-rpc-log-event-id.ts.txt`). It is an inspector's UI log, its bug was replay duplication, and it measures no wrong binding, but it states the parent idea in MCP tooling and ships the per-start identifier fix (`docs/related-work.md`, `docs/novelty-decision.md`, addenda 2026-12-14). Our contribution on these joins and fixes is only the count on these logs.

### 2.4 What agentgateway's docs tell investigators

We read the agentgateway 1.8 docs (website commit 8d21a74) and every Markdown file in the repo at v1.8.1. The docs correlate access lines by session (`agentgateway.session`, "so you can correlate requests from the same session"), by trace id and, in one example, by time. At that revision they did not mention the access-log `request.id` (0 hits). The default level is `info`, every default line starts with a timestamp, and a `version:` line marks each start (`docs/related-work.md`, "Investigator guidance") [R24-C16].

The charter's falsifier said the rebinding claim fails if the default documented configuration always carries a field that the documented correlation procedure already joins on. For documented practice that clause was met in R1. We did not drop the claim; we narrowed it to what remains: a field that looks like a per-request key once an operator turns on debug output, that restarts at 1 with the process, and whose restart behavior the docs did not mention at R1. An adversarial review (`docs/adversarial-review.md`, AR-03) called this narrowing goalpost moving; we accept the label for the original framing and report the narrowed claim only.

**Docs change on 2026-12-10.** Two agentgateway website commits dated 2026-12-10, the day of our R1 read, changed the trace attribute reference (`attribute-reference.md`, shown for versions 1.3 and later, so for 1.8): 3160e47 (10:27 UTC) and 5fb0070 (21:15 UTC). The page now says the proxy prints the same `connection.id` and `request.id` on its own log lines, "so you can match the span to them", that "the count restarts at 1 when the proxy restarts, so the number is unique only within one proxy process", and that `request.id` is unique only within one proxy process too (`docs/evidence/`). So the project documents the restart and the per-process scope that our counter rule assumes. Our R1 finding holds only for revision 8d21a74. What the study adds is the measured conditions of the wrong binding (global debug, a killed in-flight call, enough post-restart traffic), the counts and which checks catch it [R24-C16].

## 3. Threat model

There is no attacker in the experiments. The fault is a process signal the harness sends: SIGKILL with calls in flight, SIGTERM followed by a restart, or a planned restart with nothing in flight. Any technique to force a gateway to crash is out of scope, and an attacker able to kill the gateway gains no access, data or execution from the id behavior. The harm is to forensic integrity: what the log can prove afterwards.

The asset is the gateway log as evidence of which call ran, for which session, with what result. The ground truth is the upstream effect record. The incarnation markers that separate one process's lines from the next are the startup line, per-line timestamps and the access line's `duration`.

We keep two investigator personas apart. The docs-following investigator correlates by time, session or trace id and never makes the id-only join. The field-reading investigator has turned on debug output, sees `request.id` on access lines and treats it as a key. The rebinding half concerns only the second persona. Full model, diagram and out-of-scope list: `docs/threat-model.md`, `diagrams/rendered/threat-model.svg`, `diagrams/rendered/orphaned-call-rebinding-sequence.svg`.

## 4. Method

**Targets.** agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and ContextForge v1.1.2, each run from an image pinned by digest (`harness/cells.json`), on an internal Docker network with no egress; an egress test passed before the batch [R24-C01].

**Oracle.** An inert stub MCP server appends one fsynced line per executed call with a unique call id and the request headers it received. A driver opens sessions and sends `tools/call` requests. The data are synthetic canary strings and integers.

**Draws.** Each draw sets N pre-crash calls (uniform 1 to 30), M post-restart calls (uniform 0 to 40) and k calls in flight at the signal (1 or 4), from a seeded generator that rejects duplicate draws within a cell. Seeds were written into each run record before the run. The experimenter chose this distribution, so no count across draws is a prevalence.

**Cells.** A cell is a gateway, a log configuration and a restart arm: K (SIGKILL after the stub recorded the k in-flight calls, then start), T (SIGTERM, wait for exit, then start), G (planned restart, nothing in flight) and C (no restart). agentgateway ran at `info,request=debug` and global `debug` in all four arms and at default `info` in K. Docker MCP Gateway ran with `--log-calls --log <file>`, ContextForge at `LOG_LEVEL=INFO` with a file sink, both in all four arms, and ContextForge at its default level in K. Primary cells (agentgateway `info,request=debug` K and global debug K, Docker MCP Gateway K, ContextForge INFO K) got 30 draws, the 14 secondary cells 5 each: 190 draws.

**Mechanism rule.** agentgateway ids count requests since process start, and each session sends `initialize` and `notifications/initialized` before its calls. From the draw alone, the in-flight ids are N + 3 to N + 2 + k, the post-restart request count is M + 2, and the predicted J2 ids are the in-flight ids i with i ≤ M + 2 at global debug, none at `info,request=debug`. A draw is concordant when the observed J2 ids equal this prediction. The prediction never reads the log being scored.

**Definitions.** An access line is the per-call record an investigator would cite (agentgateway `scope":"request"`, Docker MCP Gateway "Calling tool", ContextForge "MCP tool call started"). J1-access counts post-restart access lines whose id also appears on a pre-crash access line. J2 is the set of in-flight ids for which a lookup over access lines returns exactly one line, from a different session. J3 joins on (session, id); J4a on (incarnation by restart line, id); J4b keeps only access lines whose start time (line time minus `duration`) is within τ = 1 s of the in-flight call. For each J2 binding we score four checks, each as available (the sink holds the fields) and contradicting (the check shows the bound line belongs to another call; the protocol and scorer call this `exposes`): D1 session header in the killed call's debug events against the bound line's session; D2 duration arithmetic; D3 a restart line between the call and the bound line; D4 timestamp order alone. Loss is executed calls minus per-call lines in a phase, floored at 0; extra is the reverse. A missing line is never-written if the gateway's write path had not reached it at the signal, written-but-lost if its write was due before. A missing completion line (Docker "took", ContextForge "completed") is counted apart and is not loss. Every join is scored for `request.id` and `connection.id` separately.

**Statistics.** Exact counts per cell with n, no hypothesis tests on deterministic outcomes, no pooling across gateways or configurations, and no J2 rate. The protocol registered Wilson 95% intervals for proportions; `make report` keeps them in `analysis/results/stats.json` and prints counts only in `analysis/results/results.md`, because these outcomes are fixed by the code and the draw, so an interval would describe sampling variation that does not exist (`analysis/discrepancy-log.md`). All numbers come from `make report` over the committed, redacted input bundle (`runs/confirm-inputs.tar.gz`).

## 5. Results

190 of 190 draws were valid; no draw was excluded or replaced [R24-C01]. The M + 2 check held in 95 of 95 agentgateway draws. Tables are taken from `analysis/results/results.md` (counts only; section 4, Statistics); decisions against each registered direction are in `docs/03-results.md`.

### 5.1 H-info: `info,request=debug`, SIGKILL (reported before global debug)

| Measure | Result |
|---|---|
| Draws with J2 = 0, `request.id` | 30 of 30 |
| Draws with J2 = 0, `connection.id` | 30 of 30 |
| Draws with J1-access = min(N, M) + 2 | 30 of 30; 437 J1-access lines in total |

At this level the pre-crash debug events that carry the id are not printed and the in-flight call has no access line, so the lookup finds nothing to bind: J2 = 0 by construction at this level. It does find duplicates between completed pre-crash calls and post-restart calls: every draw gave J1-access = min(N, M) + 2, as registered [R24-C03]. A lookup by id there returns two access lines, which an investigator sees.

### 5.2 H-alias: global debug, SIGKILL

| Measure | Result |
|---|---|
| Rule concordance | 30 of 30 draws; mismatch 0 of 30 |
| J2 ids at global debug | 31 observed, 31 predicted, over 69 in-flight calls; draws with any J2: 15 of 30 |
| `connection.id` J2 equals `request.id` J2 | 30 of 30 draws |

At global debug the counter rule predicted every wrong binding draw for draw [R24-C04]. This is a deterministic outcome: given the code, the draw fixes the ids, so 30 of 30 confirms that the harness exercised the code path the source predicts. It is not an estimate of how often the wrong binding happens anywhere, and every in-flight call was one the harness held for 8 s on purpose. The 31 J2 ids at global debug occurred in the 15 draws where post-restart traffic reached an in-flight id; in the other 15 it did not, and the rule predicted none [R24-C05]. `analysis/results/fig-concordance.svg` plots every in-flight call at global debug, id against post-restart requests: bound calls sit on or above y = x, unbound calls below it.

For 31 of 31 bindings at global debug, the bound line was the i-th post-restart request, where i is the in-flight id. In these draws it came 1.9 to 4.0 s after the restart line (median 2.5 s), at the harness's request rate [R24-C14]. That timing is a property of our harness. The rule says a call in flight after the crashed process served R requests is reissued after R + 1 post-restart requests; for a gateway that had served many requests before the crash, reissue needs about as many again. That statement is derived from the rule, not measured.

### 5.3 H-disamb: which checks contradict a binding

| Check | Available | Contradicts |
|---|---|---|
| D1 session header vs bound line's session | 31 of 31 | 31 of 31 (by construction) |
| D2 duration arithmetic | 31 of 31 | 31 of 31 (by construction while the bound line's duration is shorter than the time since the restart) |
| D3 restart line in between | 31 of 31 | 31 of 31 (by construction once the startup line is in the sink) |
| D4 timestamp order alone | 31 of 31 | 0 of 31 (by construction) |

All counts are for docker logs at global debug. Each of D1, D2 and D3 contradicted every J2 binding at global debug [R24-C06]. D1 holds by construction once the session header is available: a J2 binding is defined as one to another session, so D1's measured content is that the header was there. D4 holds by construction too: the bound line is a post-restart line, so it is always later than the killed call. D3 holds by construction once the startup line is in the sink: the bound line is a post-restart line, so a startup line lies between it and the killed call. D2 holds by construction whenever the bound line's `duration` is shorter than the time since the restart, because the line's start (time minus `duration`) then falls after the restart line; every bound line here came 1.9 s or more after the restart [R24-C14]. So none of D1 to D3 is a measured detection rate: what was measured is that the session header, the startup line and the line times and durations were in the docker logs sink for all 31 bindings. Timestamp order alone contradicted none, as registered: an access line is written at completion, so a line timestamped after the killed call looks like a long call that finished later [R24-C07]. Duration arithmetic, the line time minus its `duration`, does separate them.

In the 18 draws where the id-only lookup gave a wrong binding (40 bindings: 31 in 15 global debug SIGKILL draws, 9 in 3 global debug SIGTERM draws), J3 (session plus id), J4a (restart line) and J4b (time window, τ = 1 s) gave 0 wrong bindings [R24-C12]. The other 77 agentgateway draws had no id-only wrong binding, so their zeros say nothing. These zeros confirm the joins' definitions on these logs, not a measured performance: J3 is zero by construction, since a join keyed on session cannot return another session's line (the session id embeds a random UUID), and J4a is zero by construction once the startup line marks each restart (`docs/adversarial-review.md`, AR-12). J4b depends on the 1 s window (section 6).

### 5.4 H-loss: executed calls with no line

| Cell | Draws | In flight | Never-written | Written-but-lost | Extra | Missing completions |
|---|---|---|---|---|---|---|
| agentgateway global debug, K | 30 | 69 | 69 | 0 | 0 | n/a |
| agentgateway `info,request=debug`, K | 30 | 72 | 72 | 0 | 0 | n/a |
| agentgateway default `info`, K | 5 | 14 | 14 | 0 | 0 | n/a |
| agentgateway global debug, T | 5 | 11 | 11 | 0 | 0 | n/a |
| agentgateway `info,request=debug`, T | 5 | 14 | 14 | 0 | 0 | n/a |
| Docker MCP Gateway, K | 30 | 54 | 0 | 0 | 0 | 54 |
| Docker MCP Gateway, T | 5 | 17 | 0 | 0 | 0 | 10 |
| ContextForge INFO, K | 30 | 84 | 0 | 0 | 0 | 84 |
| ContextForge INFO, T | 5 | 14 | 0 | 0 | 0 | 0 |

agentgateway had no access line for any in-flight call under SIGKILL at all three log configurations, all never-written: the call had not ended, so its line had not been written [R24-C08]. Under SIGTERM none of the 25 held calls had one. The registered direction for SIGTERM was two-sided (0 to k per draw), because the source fixes no order between the forced end of a held connection and process exit; 25 of 25 sits at the upper end of that range, the pilot had 8 of 12 without a line, and we report the count without an explanation [R24-C09]. Docker MCP Gateway and ContextForge at INFO write their call line before forwarding and had a start line for every call the stub recorded under SIGKILL; what the kill removed was the completion line, for every in-flight call [R24-C10]. Under SIGTERM, ContextForge completed every held call, and Docker MCP Gateway left 10 of 17 completion lines missing.

ContextForge at its default `LOG_LEVEL` (ERROR) wrote no per-call line for any of 232 calls the stub recorded in 5 draws, crash or not [R24-C11]. We report this as a configuration fact, not as crash loss: at the default level, the gateway's own log cannot show that any call ran. `LOG_LEVEL=INFO` in our INFO cells is a test setting, not a claim about deployments: the v1.1.2 docs list INFO as the default and the security guide and Helm chart set it, while the scaling guide recommends ERROR for production (`docs/evidence/contextforge-v1.1.2-log-level.txt`).

Planned restart and no-restart controls (40 draws) gave loss 0 and extra 0 in every draw; agentgateway planned restarts gave J1-access 63 (global debug) and 68 (`info,request=debug`) and J2 0, and no-restart controls J1 0 and J2 0. `analysis/results/fig-loss.svg` shows in-flight calls with no per-call line per gateway, configuration and signal.

### 5.5 H-leak and H-sinks

agentgateway sent no request or connection id header upstream or back to the client in 95 of 95 draws, and its `/metrics` output carried no id in any of the 95 scrapes [R24-C13]. The rebinding therefore stays inside the gateway's own log in our setup. ContextForge sends an `x-correlation-id` upstream and back to the client; it is a uuid, not a counter. No gateway had a trace sink configured.

agentgateway docker logs kept the restart line and per-line timestamps in 95 of 95 draws. The agentgateway file sink was not measured: no agentgateway cell had one (`analysis/discrepancy-log.md`). Docker MCP Gateway `--log-calls` lines carry no timestamp in either sink (0 of 45). ContextForge INFO kept restart lines and timestamps in both sinks in 45 of 45 draws; at the default level it writes no start line.

### 5.6 SIGTERM at global debug (descriptive)

With no draw-only prediction registered for SIGTERM, we report the count only: 9 J2 ids in 3 of 5 draws at global debug, equal to the rule's reach in 5 of 5.

## 6. Sensitivity (not pre-registered)

| Variation | Result |
|---|---|
| τ = 0.5 s and 2 s instead of 1 s | J4b wrong bindings 0 at both; D2 available and contradicting 31 of 31 at both (its restart half does not use τ) |
| Only draws with no load-gate wait | Concordance at global debug 27 of 27; lost of in flight 67 of 67 and 63 of 63 (agentgateway K), 0 of 49 (Docker MCP Gateway K), 0 of 74 (ContextForge K) |
| k = 1 against k = 4 | J2 ids at global debug: 9 in 17 draws at k = 1, 22 in 13 draws at k = 4; agentgateway K loss equals k at both; missing completions equal k in every Docker MCP Gateway and ContextForge K draw |

None of these changes a decision in section 5.

## 7. Reproduction

This is a rerun of the same scoring code on the same committed input bundle, not an independent reproduction of the gateway runs. A fresh agent that wrote none of the code cloned the repository at `f580bda`, read only the README, and ran `make test` and `make report` under a macOS sandbox profile that denies all network access. Tests passed (33 analysis, 26 harness), all 8 result files matched the committed SHA-256 hashes, and `git diff --exit-code analysis/results` was empty. A separate stdlib script recomputed the headline counts from `scores.jsonl` and matched every one (`analysis/reproduction.md`) [R24-C15].

## 8. Standards mapping

Every ID was re-opened on its official source on 2026-12-14 (`docs/standards-mapping.md`). Orphaned-call id rebinding maps to CWE-694 Use of Multiple Resources with Duplicate Identifier (Base, mapping usage ALLOWED); the concept extends that entry and the orphaned effect of arXiv 2611.23353. Executed calls with no line, and per-call lines with no joinable key, map to CWE-778 Insufficient Logging. All rows map to OWASP MCP08:2025 Lack of Audit and Telemetry. The OWASP Top 10 for LLM Applications 2025 and for Agentic Applications 2026 have no risk entry for audit logs; the closest controls are LLM06:2025's "Log and monitor the activity of LLM extensions and downstream systems" and ASI02 mitigation 8, "Maintain immutable logs of all tool invocations". MITRE ATLAS has no technique that fits, since no adversary acts here; the closest mitigation is AML.M0024 AI Telemetry Logging and Monitoring, which asks to "distinguish requested actions from those actually executed, using independent service records". ATT&CK: no good fit; T1070 Indicator Removal was checked and rejected because nothing deletes or alters a record. A ContextForge source fact, that it keeps a client-supplied `X-Correlation-ID` without validation, also maps to CWE-694; no run measured an effect from it.

## 9. Limitations

The full list is in `reports/limitations.md`. The ones that bound every claim above: no prevalence or rate of the wrong binding anywhere, since we chose the draws; global debug logs full request headers and bodies and is not a production setting; the docs we read at R1 did not point investigators at `request.id` (since 2026-12-10 they name it as a log join key with its per-process scope), so we claim nothing about harm to investigators who follow them; ContextForge `LOG_LEVEL=INFO` is our test setting, and its docs do not agree on a production level; the fault is a process signal, not host or power loss; any aggregated multi-replica stream would show the same duplicate ids with no restart (inferred from source, not tested); one host, one version per gateway; the agentgateway file sink was not measured; the reissue timing is our harness's request rate; and the independent human challenge of the design (gate G02 part 2) has not happened, since the adversarial review was done by an AI agent.

## 10. Ethics and disclosure

All targets are open-source software run locally from pinned images by the author, on an internal network with no egress, with synthetic data. No third-party system, hosted service or deployment was touched. The agentgateway restart counter behavior is kept as a private finding in a private repository. `docs/disclosure.md` records the project's private vulnerability reporting channel (its `SECURITY.md` asks for a private report and no public issue) and holds the report as sent: the author filed it privately on 2026-12-14 (GHSA-rrxm-f7vr-v5xj) and stated a planned publication date of 2026-12-28, 14 days later, because the id scope is already in the project's public docs. The id behavior gives an attacker no capability, so the maintainers may treat it as a bug rather than a vulnerability; the private channel applies either way.

## 11. Conclusion

agentgateway v1.8.1's `request.id` and `connection.id` restart at 1 with the process. At `info,request=debug` that produced no wrong binding for a killed call in 30 of 30 draws. At global debug an id-only lookup over access lines bound a killed call to another session's line exactly where the counter rule predicted, in 30 of 30 draws. The session header, duration arithmetic and the restart line each contradicted every one of those bindings, and timestamp order alone contradicted none. Joins scoped by session or by incarnation gave no wrong binding in the 18 draws where the id-only lookup did. agentgateway documented the restart at 1 and the per-process uniqueness on 2026-12-10, the same day as our R1 check; that agrees with our measurement. What this study adds is the interaction with the orphaned effect, which leaves the killed call's reused id with one line instead of two, when the wrong binding occurred, and which checks catch it; we call it orphaned-call id rebinding, extending the orphaned effect of arXiv 2611.23353 and CWE-694. On the loss side, where a gateway writes its call line decides what a kill erases: agentgateway, which writes at completion, had no line for any in-flight call; Docker MCP Gateway and ContextForge at INFO, which write before forwarding, had a start line for every call; ContextForge at its default level logs no call at all.

For gateway maintainers, the fix the related work already names applies: put a per-start instance id on every line (as systemd does, and as MCPJam inspector #3633 does for MCP log event ids) or make request ids random. For investigators: join on session or trace id, and if you use `request.id`, scope it to one process start using the restart line or duration arithmetic.

## References

1. Song Xu. Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions. arXiv 2611.23353, 2026. https://arxiv.org/abs/2611.23353
2. Rene Heinzl, Markus Nissl. SoK: Timestamps Are Not a Time Model: Rethinking Temporal Reasoning in Host-Based Intrusion Detection. arXiv 2610.35151, 2026. https://arxiv.org/abs/2610.35151
3. MITRE. CWE-694: Use of Multiple Resources with Duplicate Identifier. CWE List 5.0. https://cwe.mitre.org/data/definitions/694.html
4. MITRE. CWE-778: Insufficient Logging. CWE List 5.0. https://cwe.mitre.org/data/definitions/778.html
5. Jie Pan, Weicheng Wang. Which Read Supplied That Reply? Auditing Shared and Cached MCP Work. arXiv 2612.04590, 2026. https://arxiv.org/abs/2612.04590
6. systemd project. systemd.journal-fields (`_SYSTEMD_INVOCATION_ID`). https://www.freedesktop.org/software/systemd/man/latest/systemd.journal-fields.html
7. Animesh Shaw. No Decision Without a Record: Fail-Closed Evidence Completeness and Its Cost in an Agent Policy Decision Point. arXiv 2611.40782, 2026. https://arxiv.org/abs/2611.40782
8. Caio Theodoro. Estimating the agent actions that no log recorded: six conditions for capture-recapture over incomplete logs. arXiv 2611.41784, 2026. https://arxiv.org/abs/2611.41784
9. W3C. Trace Context Level 2. https://www.w3.org/TR/trace-context-2/
10. OpenTelemetry. Tracing SDK specification. https://opentelemetry.io/docs/specs/otel/trace/sdk/
11. W. Eddy (ed.). RFC 9293: Transmission Control Protocol (TCP). IETF, 2022. https://www.rfc-editor.org/rfc/rfc9293.html
12. diennea/herddb pull request 848. https://github.com/diennea/herddb/pull/848
13. react/react-native issue 60712. https://github.com/react/react-native/issues/60712
14. vowstar/nocloom issue 69. https://github.com/vowstar/nocloom/issues/69
15. maximhq/bifrost issue 9693 and pull request 5348. https://github.com/maximhq/bifrost/issues/9693, https://github.com/maximhq/bifrost/pull/5348
16. BerriAI/litellm pull request 55084. https://github.com/BerriAI/litellm/pull/55084
17. agentgateway v1.8.1 source, commit b22a72a0. https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf
18. agentgateway docs: View and customize logs; MCP observability; Debug your setup. https://agentgateway.dev/docs/standalone/latest/
19. OWASP. MCP Top 10, MCP08:2025 Lack of Audit and Telemetry. https://owasp.org/www-project-mcp-top-10/
20. MITRE ATLAS v2026.11, AML.M0024 AI Telemetry Logging and Monitoring. https://github.com/mitre-atlas/atlas-data
21. agentgateway/website commits 3160e47 and 5fb0070 (2026-12-10), `assets/agw-docs/pages/observability/traces/attribute-reference.md`. https://github.com/agentgateway/website/commit/5fb0070dacaa0f54f8ee116d2e0bc0d362c95886
22. IBM/mcp-context-forge v1.1.2 docs: securing.md, scale.md, logging.md; charts/mcp-stack/values.yaml. https://github.com/IBM/mcp-context-forge/tree/v1.1.2
23. MCPJam/inspector pull request 3633 (chelojimenez), merged 2026-08-02, merge commit 1c88b8a3: stable RPC log event ids from a process nonce plus counter. https://github.com/MCPJam/inspector/pull/3633
24. Geng et al. Stephen: Verifying Sequencer-Aided Coordination Systems with Cross-View Prophecy. arXiv 2611.23811, 2026. https://arxiv.org/abs/2611.23811
25. nginx mailing list, 2015-09-23: connection id reset on restart. https://mailman.nginx.org/pipermail/nginx/2015-September/048727.html

antislop: PASS | reports/paper.md, reports/limitations.md, reports/claim-ledger.csv, docs/search-log.md (pass 5), docs/novelty-decision.md | fixed: "(reported first)" -> "(reported before global debug)"; "from a new clone" -> "from a fresh clone"; "155 of 155" -> "69 of 69, 72 of 72 and 14 of 14"; "macOS laptop" -> "macOS host" | kept: none | unsourced numbers 0 (counts from analysis/results/results.md, stats.json, docs/03-results.md, docs/confirmatory.md, analysis/reproduction.md; search hits from engine snapshots)

antislop: PASS | reports/paper.md, reports/limitations.md, reports/claim-ledger.csv, docs/disclosure.md, docs/novelty-decision.md, docs/related-work.md, docs/03-results.md, docs/evidence/contextforge-v1.1.2-log-level.txt (R9 fix, 2026-12-14) | fixed: "exposed" -> "contradicted"; "lost" -> "had no access line"; "executed calls" -> "calls the stub recorded"; "docs never mention" -> "at website 8d21a74 the docs did not mention" plus the 2026-12-10 docs change; "in our first pass" -> "on 2026-12-10"; tautological "contradicting (the check contradicts the binding)" -> "shows the bound line belongs to another call" | kept: none | unsourced numbers 0 (40 bindings in 18 draws from analysis/results/stats.json "secondary" and scores.jsonl; docs quotes from docs/evidence/)
