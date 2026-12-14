# Related work: what the closest sources do, in their own words

R1 second pass, 2026-12-10. Every ID below was re-opened on 2026-12-10 (`docs/search-log.md`, rows V-1 to V-5). Quotes are copied from the source; where a quote was taken by the lead run and not re-read today, the row says so in `docs/prior-art.csv`.

Two claims are under test (full wording in `docs/novelty-decision.md`):

- **C-loss**: under SIGKILL, executed MCP tool calls that are in flight have no line in the gateway's own log. This is a measurement of the orphaned effect of arXiv 2611.23353 on third-party MCP gateways, reported under that name.
- **C-alias** (renamed orphaned-call id rebinding on 2026-12-14, see the round-2 addendum): post-restart id aliasing, which extends CWE-694 and identifier reuse in arXiv 2610.35151 to MCP gateway access logs. After a restart, agentgateway reissues `request.id` values from 1, so a join on that id alone can bind an executed pre-crash call to a different post-restart call's line.

## 1. arXiv 2611.23353, "Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions" (Song Xu)

What it measures. Ten fault classes injected into the author's own agent tool-action runtime, scored against a target-side oracle kept apart from the runtime ledger.

Outcome classes, from its outcome table: "Orphaned effect: The oracle observes an external effect but the ledger has no terminal record" (faults F5, F7); "Ambiguous outcome: The runtime cannot determine whether an external effect occurred"; F9 "Replay or duplicate delivery" leads to "Duplicate effect".

Bearing. C-loss is this paper's orphaned effect on a different system under test: three third-party MCP gateways instead of a self-built runtime. The class, the oracle design and the name are theirs. None of its classes covers intact evidence that binds to the wrong call, and its full text has no occurrence of "misattribut" (re-checked 2026-12-10), so it does not cover C-alias.

## 2. arXiv 2610.35151, "SoK: Timestamps Are Not a Time Model: Rethinking Temporal Reasoning in Host-Based Intrusion Detection" (Rene Heinzl, Markus Nissl), and CWE-694

What it says. The SoK lists identity assumptions that audit-based conclusions depend on. Full text: "Only Ko addresses identifier reuse, identifying files by inode and generation number [183], and none states how process identity is maintained under reuse". Table 4 lists the condition "process identifiers are not reused within the horizon".

CWE-694 (https://cwe.mitre.org/data/definitions/694.html): "The product uses multiple resources that can have the same identifier, in a context in which unique identifiers are required."

Bearing. These are the two parents of C-alias. The SoK states identifier reuse as a hazard for host audit data (process ids), and CWE-694 names the weakness class in general terms. Neither names a log counter, a gateway or a restart. C-alias applies the same hazard to MCP gateway access logs across a crash and restart and measures it there.

## 3. arXiv 2611.41784, "Estimating the agent actions that no log recorded: six conditions for capture-recapture over incomplete logs" (Caio Theodoro)

What it measures. A capture-recapture estimate of agent actions that every log missed, from a live rig in which one plane runs through an unmodified agentgateway and its access log serves as one witness.

Rig, in its words: "only the two relays and the originators are ever killed." Linkage is "by a call id the harness writes into the trace and the gateway log, or by the ledger id".

Bearing. The only prior work found that puts agentgateway inside a log-loss experiment. The gateway is never killed, the loss comes from relays, the result is an estimate, and records are linked by a harness-written id, so the restart counter never comes into play. Closest on the C-loss system; no overlap with C-alias.

## 4. arXiv 2611.40782, "No Decision Without a Record: Fail-Closed Evidence Completeness and Its Cost in an Agent Policy Decision Point" (Animesh Shaw)

What it measures. Fault injection, SIGKILL included, on the author's own policy decision point, which commits each decision to a PostgreSQL hash chain; a client oracle compares requests with the chain. "A control with asynchronous commit lost 7 acknowledged decisions in 5/5 runs while every chain still verified."

Its limitations section names this study's target: "Remedy: extend the matrix to the MCP gateway and egress paths".

Bearing. Same fault and oracle idea as C-loss on a self-built component, with requests rather than executed effects as ground truth. No identifier reuse.

## 5. arXiv 2612.04590, "Which Read Supplied That Reply? Auditing Shared and Cached MCP Work" (Jie Pan, Weicheng Wang)

What it says (lead quote, concepts-cycle3.md P1): "The request ID identifies the request within its connection. Another connection may reuse the same numeric ID ... We therefore join IDs by connection, type, and value".

Bearing. The closest statement of the join rule that H3 tests: MCP JSON-RPC ids are hop-local and must be joined with a scope. It treats concurrent reuse across connections, not a gateway's own log counter repeating after a restart.

## 6. Restart-at-1 identifier reuse outside the domain

| Source | Domain | In its words | Bearing |
|---|---|---|---|
| github.com/diennea/herddb/pull/848 | database transactions | "Transaction ids restarted from 1 at every boot and at every leader change"; fix seeds the counter with "epoch << 32" | Same mechanism and wrong-owner binding; fixed with an epoch |
| github.com/react/react-native/issues/60712 | mobile client networking | "The counter restarts at 1 in every JS runtime ... the new runtime delivers them to whichever new XMLHttpRequest has the same id." | Same mechanism and misattribution for request ids |
| github.com/vowstar/nocloom/issues/69 | hardware NoC | "A late response from an earlier session must never complete a new transaction that reuses its numeric ID." | Same hazard as a requirement |
| RFC 9293 | TCP | "keep quiet for an MSL before assigning any sequence numbers upon starting up or recovering from a situation where memory of sequence numbers in use was lost" | Classic crash-reuse fix |
| systemd.journal-fields | host logs | "_SYSTEMD_INVOCATION_ID= The invocation ID for the runtime cycle of the unit the message was generated in" | Shipped per-incarnation field; model for the H3 incarnation-aware join |
| OpenTelemetry Tracing SDK; W3C Trace Context Level 2 | tracing | "The SDK MUST by default randomly generate both the TraceId and the SpanId" | Random ids do not repeat after a restart |

The mechanism is well known. What these sources do not cover is the MCP gateway access log and the silent unique-but-wrong join it allows.

## 7. Duplicate request ids in AI gateway logs (adjacent domain)

| Source | In its words | Why it is not a prior application of C-alias |
|---|---|---|
| github.com/maximhq/bifrost/issues/9693 | "Bifrost trusts a client-supplied `x-request-id` header as the **primary key of the logs table**. If a client reuses the same ID across distinct requests ... every request after the first is **silently dropped at insert time**" | LLM gateway; the client chooses the id; the harm is loss, not a wrong binding; no restart |
| github.com/maximhq/bifrost/pull/5348 | "unrelated requests can collide in the logging store and appear missing or overwritten" | Client placeholder id; loss or overwrite; no restart |
| github.com/BerriAI/litellm/pull/55084 | title: "give each row its own id when the client picks x-litellm-call-id" | Client-chosen id as row key; no restart; not MCP |

These show that CWE-694-type harm already reaches AI gateway audit records when clients reuse ids. They differ from C-alias on the cause (client input against a gateway-internal counter reset by restart), the gateway type (LLM routing against MCP tool calls) and the effect (dropped or overwritten rows against a unique-but-wrong join). The study cites them as adjacent work.

## Investigator guidance

Question (plan RV4): does agentgateway's published guidance point an investigator at `request.id`, at `trace.id` or at timestamps? What is the default log level, and does the default access log line carry a timestamp and `request.id`?

Sources read on 2026-12-10: the agentgateway.dev docs at website commit 8d21a7455d1909d093bdb19ba91e8e5310e76b4b (`content/docs/standalone/latest`, the 1.8 docs per release-notes.md:14), the live pages at the URLs below, and every Markdown file in the agentgateway repo at tag v1.8.1 (commit b22a72a024a29699b559ea8df2deb32c7bcb4ccf).

### Answers

| Question | Answer | Evidence |
|---|---|---|
| Does guidance point at `request.id`? | No. The docs never mention the access-log field. | grep of the 1.8 docs and of all repo Markdown at v1.8.1 for `request.id` and `connection.id`: 0 hits in the 1.8 docs and the repo (search-log D-2, D-5). |
| Does guidance say "request ID" for anything else? | Yes, for a different identifier. The request-log database lists a UUID per LLM record as its ID. | view.md:129 "Each record shows the status, duration, provider, model, tokens, cost, and request ID."; example IDs at :139-141 are UUIDs such as `01a15ae4-7924-7147-89b4-8dde2ae7404b`; :127 "Agentgateway records only LLM requests in the database. For startup errors, configuration reloads, and the access logs of HTTP or MCP traffic, use the logs of the gateway process or container." |
| Does guidance point at `trace.id`? | Yes, in examples and integrations. | mcp-observability.md:82 shows a tools/call line ending `mcp.session.id=6b497ee9-3710-428a-96d2-31ebeab73dcd trace.id=286cb6c44380a45e1f77f29ce4d146fd span.id=f7f30629c29d9089`; view.md:151 "To find the requests of a recorded trace, use `--trace-id`."; integrations/llm/observability/braintrust.md:134 "Copy the `trace.id` value from the agentgateway request log." |
| Does guidance point at the session? | Yes, and it is the only field the access-log docs call out for correlation. | view.md:260 "Agentgateway logs the agent session of each request in the `agentgateway.session` field, so you can correlate requests from the same session."; mcp-observability.md:92 "`mcp.session.id` \| The unique session identifier for the MCP connection." |
| Does guidance point at timestamps? | Yes, in one repo example. | agentgateway v1.8.1 examples/microsoft-intune/README.md:312 "Correlate the request by time in the agentgateway access log". |
| Default log level | `info`. The docs pages read do not state the default; the source does. | config.rs:614-615 an unset `logging.level` becomes `""`; core/src/telemetry.rs:292-293 an empty level becomes `"info"`; :299 `RUST_LOG` overrides it. debug.md:77 lists the levels and :84 shows `curl -X POST "http://localhost:15000/logging?level=debug"` to raise them at runtime. |
| Default line has a timestamp? | Yes, on every line in both formats. | view.md:14 default example begins `2025-12-12T21:56:02.809082Z	info	request gateway=agentgateway ...`; telemetry.rs:453 `SystemTime.format_time(&mut writer)?` starts each text line; the JSON format writes a `time` key (telemetry.rs:612-618). |
| Default line has `request.id`? | No. The access line carries it only when the `request` target is at DEBUG (R11 round 3 note: the formatter, `core/src/telemetry.rs:386-395, :620-626`, also adds it to any other in-scope event whose level is enabled). | telemetry/log.rs:1945 `let emit_ids = agent_core::telemetry::enabled("request", &Level::DEBUG);` gates both `connection.id` (:1948) and `request.id` (:1955); the default example at view.md:14-18 has neither. |
| Is there a restart marker in the same stream? | Yes, at the default level, for standalone runs. | agentgateway-app/src/commands/run.rs:55 `info!("version: {}", version::BuildInfo::new().version);` at startup (the Kubernetes branch at :52-53 also logs at info). |

Live page URLs (titles checked 2026-12-10): https://agentgateway.dev/docs/standalone/latest/observability/access-logs/view/ ("View and customize logs"), https://agentgateway.dev/docs/standalone/latest/mcp/mcp-observability/ ("MCP observability"), https://agentgateway.dev/docs/standalone/latest/operations/debug/ ("Debug your setup"). Engine snapshots of the three live pages: src-2b7bd108, src-c7408d53, src-6c0dad55.

### What this means for H1

The documented ways to correlate an agentgateway access line are time, session and trace id. None of them is `request.id`, and the default configuration never prints `request.id`. An investigator who follows the docs makes a time-, session- or trace-based join, and the default stream also carries a startup line that marks each restart.

So, per RV4, H1 is framed as a hazard of the `request.id` field, not of documented practice. The field appears when an operator raises the log level to debug (globally, as debug.md:84 shows, or for the `request` target). It looks like a per-request key, nothing in the docs says it restarts at 1 with the process, and the code makes it do so (telemetry.rs:46, :77). The study measures what an id-only join on that field does after a restart, and J4 (timestamp plus restart line) is reported as the realistic baseline (RV3). No copy may say that agentgateway's guidance leads investigators to the wrong call.

One caveat on the documented keys: the trace id is present only when the request is sampled or the client sent `traceparent` (lead cycle 4, trc.rs:703-710 and log.rs:1892-1898), and `agentgateway.session` only when a recognized agent header is present (view.md:260). With neither key and no time window, an investigator is left with the fields the line carries; the study reports how often that is the case in its runs rather than assuming it.

## Addendum 2026-12-14: agentgateway docs changed on 2026-12-10

The table above records the docs at website commit 8d21a74 (committed 2026-12-09, read 2026-12-10) and stays as written. Check C of claim R24-C16 found a later change, which we confirmed with `gh api` on 2026-12-14 (outputs in `docs/evidence/`):

- Website commit 3160e47 (2026-12-10T10:27Z) and 5fb0070 (2026-12-10T21:15Z) changed `assets/agw-docs/pages/observability/traces/attribute-reference.md`. For versions 1.3 and later (so for 1.8) the trace attribute table now lists `connection.id`: "The proxy prints the same `connection.id` on its own log lines, so you can match the span to them. The count restarts at 1 when the proxy restarts, so the number is unique only within one proxy process." and `request.id`: "Like `connection.id`, the number is unique only within one proxy process." (`docs/evidence/agw-website-5fb0070-attribute-reference.md`:62-63).
- At 8d21a74 the same file has 0 hits for `request.id` (`docs/evidence/agw-website-8d21a74-attribute-reference.md`).
- The agentgateway repo's `schema/tracing.md` (added on main in 718b211, 2026-12-04, after v1.8.1) lists both ids, with no restart note.

What changes: the docs now name both ids as keys for matching spans to log lines and state the restart at 1 and the per-process scope. The sentence "nothing in the docs says it restarts at 1" in "What this means for H1" was true at 8d21a74 and is not true of the current docs. What does not change: the documented correlation keys in the table, the default level and the default line. The project's statement agrees with our measurement; our contribution narrows to the measured conditions of the wrong binding and the per-check contradiction counts.

## Addendum 2026-12-14: MCPJam inspector PR #3633 (found by the publishability review)

Source: https://github.com/MCPJam/inspector/pull/3633, by chelojimenez, merged 2026-08-02T23:38Z at merge commit 1c88b8a3 (read with `gh pr view` and `gh api` on 2026-12-14; `docs/evidence/mcpjam-inspector-pr3633.json`, `docs/evidence/mcpjam-inspector-1c88b8a3-rpc-log-event-id.ts.txt`; engine source `src-0025571a`).

| Question | Answer |
|---|---|
| What it does | Every MCP RPC traffic-log event in the MCPJam inspector gets an `eventId` from `nextRpcLogEventId()`, a per-process nonce plus a counter (`rpc:<nonce>:<n>`). The browser store keys rows on it, so a replayed or re-ingested event updates its row instead of adding a duplicate. |
| In its words | "The nonce is per PROCESS, so ids never repeat across a restart (a reconnecting browser must not mistake a brand-new frame for one it already rendered)" (`rpc-log-event-id.ts`); PR body: "The nonce prevents id reuse across a restart." |
| Bearing on C-alias | It states, inside MCP tooling, the parent idea that a per-process counter id must not repeat across a restart, and ships the remedy this study recommends (a per-start identifier on every id). It predates the study by about four months. |
| What it does not do | It is an inspector's traffic-log UI, not a gateway access log used as evidence; the bug it fixed was replay duplication, not an observed restart reuse; it measures no lookup that binds a killed call to another session. |

Effect: together with the agentgateway docs change (3160e47, 5fb0070), the concept is stated and a fix is shipped in the MCP ecosystem before this study. The concept stays an extension of CWE-694 and arXiv 2610.35151 and is credited to them and to these sources; it is not a contribution of this study. The contribution is the measurement: the conditions under which agentgateway's id lookup bound a killed call to another session (non-default global debug, a held in-flight call, enough post-restart traffic) and the joins and checks that prevent it. The MCPJam nonce is listed as prior use of the per-start identifier control in `docs/04-controls.md`.

## Addendum 2026-12-14 (publishability round 2): what is left after the vendor docs

The agentgateway docs (5fb0070:62-63) state id reuse across a restart for exactly these ids, so C-alias as originally worded (reuse plus a wrong join) is CWE-694 applied in the domain by the vendor itself. Section 1 above already records that arXiv 2611.23353 has no outcome for intact evidence that binds to the wrong call. The extension this study keeps is the interaction of the two: the orphaned effect removes the killed call's completion-time access line, so its reused id finds exactly one line, of another session, where a completed call's reused id finds two. The concept is renamed orphaned-call id rebinding and credited to arXiv 2611.23353 and CWE-694 (`docs/novelty-decision.md`, addendum for round 2).
