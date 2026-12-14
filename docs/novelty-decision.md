# Novelty decision (R1, second pass)

Date: 2026-12-10. Latest search date: 2026-12-14 (pass 5, before writing, `docs/search-log.md`: no hit closes either gap; decision unchanged). Inputs: `docs/prior-art.csv`, `docs/related-work.md`, `docs/charter.md`, the lead files in `leads/lead-20261208-when-three-open-source-mcp/` (prior-art.md, concepts-cycle3.md, prior-art-cycle4.md), plan Revision 1 (RV3, RV4).

## Candidate claims

- **C-loss** (orphaned effect, measured): under SIGKILL, how many executed tool calls have no line in the gateway's own log, for Docker MCP Gateway v0.44.3, agentgateway v1.8.1 and IBM ContextForge v1.1.2, against an fsynced upstream record, with SIGTERM, graceful-restart and no-restart controls. Reported as a measurement of the orphaned effect of arXiv 2611.23353, not as a concept of ours.
- **C-alias** (post-restart id aliasing, which extends CWE-694 and identifier reuse in arXiv 2610.35151; superseded on 2026-12-14 by orphaned-call id rebinding, see the round-2 addendum): after agentgateway is killed and restarted, how often does a join on `request.id` alone bind an executed pre-crash call to a different post-restart call's line, when the log configuration emits `request.id`.
- **C-mit** (mitigation, source fact plus observed counts, per RV7): joins on (`mcp.session.id`, `request.id`), on `trace.id`, or incarnation-aware joins (restart line or time window, J4) give no wrong binding.

## Closest-work matrix

| Claim | Closest works (where) | What they already do | What they do not do | Status |
|---|---|---|---|---|
| C-loss | arXiv 2611.23353 (outcome table, F5/F7); arXiv 2611.40782 (abstract; limitations "extend the matrix to the MCP gateway and egress paths"); arXiv 2611.41784 (rig section); arXiv 2609.35659 (abstract) | Define and measure the orphaned effect and lost acknowledged records under kill on self-built runtimes and recorders; 2611.41784 runs agentgateway in a log-loss rig. | None kills a third-party MCP gateway and counts executed calls missing from its native log against an effect-side record. 2611.41784 never kills the gateway. | UNTESTED (class OVERLAPS by design: we use their name) |
| C-alias | arXiv 2610.35151 (Table 4; identifier reuse passage); CWE-694; herddb #848, react-native #60712, nocloom #69 (restart-at-1 outside the domain); bifrost #9693, #5348, litellm #55084 (client-chosen duplicate ids in LLM gateway logs) | State identifier reuse as an audit hazard for host data, name the weakness class, show restart-at-1 misbinding in a database and a mobile client, and show duplicate-id log loss in LLM gateways. | None reports or measures restart-induced reuse of a gateway's own per-request id in MCP gateway access logs, or the silent unique-but-wrong join that follows. arXiv 2611.23353 has no class for intact evidence bound to the wrong call. | UNTESTED |
| C-mit | arXiv 2612.04590 (scoped id joins); systemd `_SYSTEMD_INVOCATION_ID`; W3C Trace Context Level 2 and OTel SDK (random ids); RFC 9293 quiet time | Publish the scoped-join rule, the per-incarnation field and random ids as the answer to id reuse. | No measurement of these joins on MCP gateway logs after a crash. | UNTESTED (expected to hold by construction; reported as source facts plus counts, RV7) |

No claim is REJECTED. SUPPORTED is reserved for after confirmatory results.

## Investigator persona check (RV4, charter falsifier)

The charter's falsifier has a documentation clause: C-alias fails as a claim about practice if the default documented log configuration always carries a field that the documented correlation procedure already joins on. Findings (detail and quotes in `docs/related-work.md`, "Investigator guidance"):

- agentgateway's docs and repo Markdown at v1.8.1 never mention the access-log `request.id` (0 hits).
- Documented correlation keys are the session (view.md:260), the trace id (mcp-observability.md:82, view.md:151, braintrust.md:134) and time (examples/microsoft-intune/README.md:312).
- Default level is `info` (config.rs:614-615, telemetry.rs:292-293); the default line starts with a timestamp (telemetry.rs:453, view.md:14) and has no `request.id` (log.rs:1945); a startup `version:` line marks each restart (run.rs:55).

Result: for documented practice the falsifier clause is met. No investigator following the docs would make the id-only join. The clause is not met for the field itself: the docs show how to turn on debug (debug.md:84), at debug the line carries `request.id`, the docs do not say it restarts at 1, and the code makes it restart (telemetry.rs:46, :77). The concept stands as a hazard of that field.

> Update 2026-12-14 [R24-C16]: this records the agentgateway docs at website 8d21a74, as read in R1, and stays as written. Website commits 3160e47 and 5fb0070 (2026-12-10) now document `request.id` and `connection.id`: "The count restarts at 1 when the proxy restarts", and both ids are unique only within one proxy process (`docs/evidence/agw-website-5fb0070-attribute-reference.md:62`, `docs/related-work.md` addendum 2026-12-14). Applies to the first bullet and to "the docs do not say it restarts at 1" above; see also "Addendum 2026-12-14" below.

## Concept check: post-restart id aliasing

| Field | Value |
|---|---|
| Name | post-restart id aliasing |
| Definition | After an MCP gateway crash and restart, its per-process request counter reissues pre-crash request ids, so a join on request id binds an executed pre-crash call to a different post-restart call's line with no duplicate to warn the investigator. |
| Extends | CWE-694 (https://cwe.mitre.org/data/definitions/694.html); identifier reuse as stated in arXiv 2610.35151 |
| Domain | MCP gateway access logs across a gateway crash and restart |
| Nearest term | identifier reuse across restarts (arXiv 2610.35151; CWE-694) |
| How it differs | The parents state the hazard for host audit data (2610.35151) or in general (CWE-694); the restart-at-1 reports concern a database and a mobile client; here the hazard is measured in MCP gateway access logs, where it yields a unique-but-wrong join that the fault classes of arXiv 2611.23353 do not cover. |
| Measure | Per randomized draw (RV1), whether an id-only join binds the executed in-flight call to a post-restart line, against the pre-registered mechanism rule and no-restart controls; J4 reported alongside as the realistic baseline. |
| Verdict | extension |

### Domain ledger

Searches of the parent idea (identifier reuse, duplicate or reset request ids) in the MCP and AI gateway log domain. Full rows in `docs/search-log.md`.

| Ledger rows | What was searched | Result in the domain |
|---|---|---|
| Lead C6, C13, C23 (alphaXiv) | request id reuse after restart; identifier reuse restart incarnation; gateway restart request counter collision | no gateway log id reuse (2611.26665, 2611.41784, 2612.10023 off-domain) |
| Lead D1 to D8 (alphaXiv), D9, D10 (arXiv) | audit misattribution identifier reuse; PID reuse provenance; request identifier uniqueness log correlation agent gateway; and five more | 2610.35151 (host audit, parent); no gateway hit |
| Lead G1, G2 (GitHub) | agentgateway issues on request id, request.id, connection.id; restart id collision across GitHub | no agentgateway report; herddb, react-native, bifrost #5348, nocloom (off-domain or client id) |
| Pass 4 A1 to A6 (alphaXiv, arXiv) | MCP gateway audit log crash; agent gateway request id restart log correlation; MCP proxy logging forensics; LLM gateway audit trail integrity; request counter reset after restart log identifier duplicate | no paper on gateway log id reuse |
| Pass 4 G-a, G-d, G-c, G-k, G-e, G-l, G-b (GitHub, 7 repos, 4 queries each plus 2 extra on agentgateway) | request id restart; request_id reset; request id duplicate log; access log restart | no restart-induced id reuse report in any of the seven; client-chosen duplicate id reports in bifrost #9693 and litellm #55084 |

`prior_application_in_domain`: false. Stated plainly: CWE-694-type harm from duplicate request ids is already reported in LLM gateway log stores (bifrost #9693 and #5348, litellm #55084). Those reports are about ids that clients choose, in LLM gateways, with lost or overwritten rows as the effect. None concerns a gateway's own counter reset by a restart, an MCP gateway, or a join that silently binds to the wrong call. If a later pass finds a report of restart-induced request id reuse in any MCP gateway's logs, the verdict becomes rename-of-existing and the study uses that report's term.

## Decision: NARROW

1. The measurement gap holds for both claims. No work kills one of the three gateways and counts executed calls missing from its own log, and no work reports or measures restart-induced `request.id` reuse in MCP gateway logs (searched 2026-12-10).
2. The investigator check narrows C-alias. agentgateway's guidance correlates by time, session and trace id, never by `request.id`, and the default line has no `request.id`. C-alias is therefore a claim about the `request.id` field when an operator enables debug output, not about documented investigative practice. Not GO: the charter question as written implies the id-only join is a practice; it is a hazard of a field.
3. Not REPLICATE: no prior measurement on these gateways exists to replicate.
4. Not STOP: the falsifier's documentation clause is met only for documented practice; the field hazard remains measurable and undocumented.

   > Update 2026-12-14 [R24-C16]: this records the agentgateway docs at website 8d21a74, as read in R1, and stays as written. Website commits 3160e47 and 5fb0070 (2026-12-10) now document `request.id` and `connection.id`: "The count restarts at 1 when the proxy restarts", and both ids are unique only within one proxy process (`docs/evidence/agw-website-5fb0070-attribute-reference.md:62`, `docs/related-work.md` addendum 2026-12-14). "Undocumented" in item 4 describes the docs at 8d21a74; the field hazard remains measurable (see "Addendum 2026-12-14" below).


Narrowed question (supersedes the charter wording for C-alias; R3 writes it into the protocol):

> After SIGKILL and restart of agentgateway v1.8.1 with a log configuration that emits `request.id` (global debug, or `info,request=debug`), how often does a join on `request.id` alone bind an executed pre-crash call to a different post-restart call's line, compared with a timestamp plus restart-line join (J4) and session or trace joins? And, separately, how many executed calls are missing from each of the three gateways' own logs under SIGKILL (orphaned effect, arXiv 2611.23353)?

Binding wording limits:

- (Superseded on 2026-12-14 by the round-2 addendum below.) Every text that names post-restart id aliasing says it extends CWE-694 and identifier reuse in arXiv 2610.35151. Never "new", "novel", "first", a new class, zero-day or breakthrough.
- No text says agentgateway's docs or guidance lead investigators to a wrong binding. The docs say nothing about `request.id`; that silence, and the field's restart behavior, is what may be stated.
- The default configuration (info) emits no `request.id`; results at debug carry that condition in the same sentence (RV3, RV5).
- J4 is the realistic baseline for every C-alias number (RV3).
- The loss half is called the orphaned effect and credited to arXiv 2611.23353.
- Code reading predicts most cells (lead red-team finding 1). No predicted result is presented as a surprise.

## Stop rule

- **Negative result for C-alias**: if J2 (unique-but-wrong) is 0 in every crash draw where the mechanism rule predicts it, at every log configuration that emits `request.id`, the paper reports a null result for the field hazard.
- **Documented-practice null (already recorded)**: the docs-following investigator does not make the id-only join. This is reported in the paper as a finding, not hidden.
- **Confirmation result**: if observed J2 matches the pre-registered mechanism rule draw for draw, the paper says the code predicted it and the contribution is the measured rate, time-to-reissue and the harness.
- **Negative result for C-loss**: if every executed call is logged at every kill point on a gateway, that gateway's loss result is reported as zero.
- **Replication**: if a later pass finds a work that kills one of these gateways and counts executed calls missing from its log, C-loss moves to REPLICATE for that gateway.
- **Stop**: if a later pass finds a published report of restart-induced request id reuse in MCP gateway logs that also measures the wrong join, C-alias is a rename and its claim is dropped; the study continues only if C-loss still holds.

Next search pass is due after R2 adversarial review and again before writing.

Pass 5 (2026-12-14, before writing): done, nothing found that closes the gap for C-loss or C-alias (`docs/search-log.md` rows P5-1 to P5-7). The concept definition in the table above is the R1 wording; protocol section 1 (R2-1) replaces it, and the paper uses the R2-1 definition.

antislop: PASS | docs/prior-art.csv, docs/search-log.md, docs/related-work.md, docs/novelty-decision.md | fixed: prior-art.csv "the first async audit queue" -> "the initial async audit queue", search-log.md "its first attempt" -> "its initial attempt" | kept: novelty-decision.md "novel", "first" inside the wording rule that bans them; "first" inside the quoted bifrost #9693 text ("every request after the first") | unsourced numbers 0

## Addendum 2026-12-14: agentgateway docs change (check C of R24-C16)

The persona check above records the docs at website 8d21a74, read 2026-12-10, and stays as written. On the same day, website commits 3160e47 and 5fb0070 (2026-12-10) documented `connection.id` and `request.id` as keys for matching spans to log lines, the count restarting at 1 when the proxy restarts, and uniqueness only within one proxy process (`docs/related-work.md`, addendum 2026-12-14; `docs/evidence/`).

Effect on the decision:

- The stop rule needs a report that also measures the wrong join. The docs change states the mechanism and measures nothing, so the stop rule is not met and the measurement gap for C-alias holds.
- The project now states the restart behavior in the domain itself. Our contribution narrows to the measured conditions of the wrong binding (global debug, a killed in-flight call, enough post-restart traffic), the counts and which checks catch it. Copy no longer says the docs do not mention the restart.
- Open for the owner: whether a vendor docs statement of per-process uniqueness, dated the day of R1, counts as a prior application of the parent in the domain for the engine's `prior_application_in_domain: false` on the concept record. This pass did not change the engine topics record.

## Addendum 2026-12-14 (publishability review): MCPJam inspector PR #3633

The independent publishability review found MCPJam inspector PR #3633 (merged 2026-08-02, https://github.com/MCPJam/inspector/pull/3633), which no earlier pass hit: the GitHub passes searched gateway repos, not MCP inspectors or clients. Read with `gh` on 2026-12-14 (`docs/related-work.md`, addendum on MCPJam). It mints MCP RPC traffic-log event ids as a per-process nonce plus counter "so ids never repeat across a restart".

Reassessment of `prior_application_in_domain` for the recorded domain, "MCP gateway access logs across a gateway crash and restart":

- In favour of true: MCPJam applies the parent idea (no id reuse across a restart) to MCP traffic-log ids, and the agentgateway docs (3160e47, 5fb0070) state the per-process scope of these exact ids.
- In favour of false: MCPJam is an inspector's UI log, its id is minted for dedupe, it reports no reuse and no binding of one call to another session's line; the agentgateway docs state the scope and measure nothing. Neither is an application of the parent to gateway access lines as evidence after a crash.
- Decision: stays false, and the verdict stays `extension`, crediting CWE-694 and arXiv 2610.35151 as parents. The engine topics record now lists MCPJam (`src-0025571a`) in `domain_ledger` and `evidence_ids` with this reasoning in its summary (seq 2253), and a prior-art record (index github) names it as the closest work. The stop rule is not met: neither source measures the wrong join.
- Wording consequence: copy must not present the concept, or the per-start identifier fix, as ours. The contribution is the measured conditions of the wrong binding and the join controls. The owner confirms this verdict before release (`release-checklist.md`).

## Addendum 2026-12-14 (publishability round 2): the concept is redefined around the interaction

Round 2 of the R11 gate (`docs/publishability/round-2.md`) found that "post-restart id aliasing", as defined above, is a CWE-694 instance that the vendor already states in the domain: agentgateway's attribute reference says the count "restarts at 1 when the proxy restarts, so the number is unique only within one proxy process" (`docs/evidence/agw-website-5fb0070-attribute-reference.md:62-63`). The parent is applied in the domain, so for that definition `prior_application_in_domain` is true and it is a rename, not an extension.

What remains is the interaction of two parents. A completed pre-crash call whose id is reused finds two access lines, which an investigator sees (J1-access = min(N, M) + 2 in 30 of 30 draws at `info,request=debug`, R24-C03). A call killed in flight never writes its completion-time access line, the orphaned effect of arXiv 2611.23353 (R24-C08). So its reused id finds exactly one access line, and it belongs to another session (R24-C04, R24-C14). This needs a level that prints the killed call's id before completion: at `info,request=debug` no line carries it, so J2 = 0 by construction (`analysis/score.py:55`).

| Field | Value |
|---|---|
| Name | orphaned-call id rebinding |
| Definition | A call killed before its completion-time access line leaves its id, visible only in its earlier debug lines, with no access line of its own, so once the restarted counter reissues that id a lookup over access lines returns exactly one line, and it belongs to another session. |
| Extends | the orphaned effect (arXiv 2611.23353, `src-fc353d1c`) and CWE-694 (`src-644f230e`) |
| Nearest terms | identifier reuse across restarts (CWE-694, stated for these ids in agentgateway docs 5fb0070); the orphaned effect |
| Difference | Each parent alone leaves a signal: a reused id of a completed call finds two lines, and an orphaned effect leaves a call with no line. Together, the orphaned effect removes the line that would have shown the duplicate. Neither parent states this for logs; the Stephen paper (arXiv 2611.23811) states the same crash-and-reuse wrong binding for protocol replies (G02 addendum below). |
| Domain | MCP gateway access logs across a gateway crash and restart |
| Domain ledger | the earlier ledger plus searches of 2026-12-14 stored by `engine search`: arXiv `all:"orphaned effect"` (1 hit, 2611.23353 itself), `all:"orphaned effect" AND all:restart` (0), `all:"request id" AND all:restart AND all:log` (0), `all:"identifier reuse" AND all:log` (0); alphaXiv interaction query (23 hits; nearest by title 2611.26665, settlement flags after restart, and 2612.00477, session recovery for crashed agents, both read by abstract: neither binds a reused id to another session) |
| prior_application_in_domain | false: the interaction follows from two documented facts, but no source found states or measures it |
| Verdict | extension (engine topics record 2026-12-14; the old name is recorded as `rename-of-existing` with `prior_application_in_domain: true`) |

Wording rule from here on: copy names the concept "orphaned-call id rebinding" and says it extends the orphaned effect of arXiv 2611.23353 and CWE-694. Plain id reuse across a restart is credited to CWE-694, the agentgateway docs and MCPJam #3633. The release copy does not use the old name. The owner confirms this verdict before release (`release-checklist.md`).

## Addendum 2026-12-14 (G02 prior-art challenge, owner-delegated)

G02 challenge: owner-delegated 2026-12-14, performed by agent (one fresh independent adversarial prior-art challenger with web search; not a human review). Verdict: **novel only as narrowed**. Arxiv 2611.23811 (Geng et al., "Stephen: Verifying Sequencer-Aided Coordination Systems with Cross-View Prophecy", 2026-11-18) already describes the combination outside logs: a client's volatile request-id counter is lost in a crash, the id is reused after reboot, and a delayed reply to the earlier request is taken as the reply to the new one; their fix is a per-boot UUID (quote re-checked from the HTML full text on 2026-12-14). Reuse of restart-reset proxy ids in logs is also older than the MCP sources: an nginx mailing-list post of 2015-09-23 says the restart resets the connection id and complicates log analysis, Oracle Endeca MDEX docs describe a request id that starts at 1 on each start, and Apache mod_unique_id and Kong correlation-id use per-start seeds.

Consequence: the concept "orphaned-call id rebinding" is a domain transfer of a known crash-and-reuse mechanism to MCP gateway logs. The contribution stays the measured conditions on three MCP gateways plus the join controls. Release render v12 credits the nginx report and the Stephen paper in the FAQ "Is id reuse after a restart a new idea?" and says the study measures the interaction rather than adds it. The engine topic verdict stays `extension`, and the table above keeps it: what is new is the domain (gateway access logs) and the orphaned-effect half, not the crash-and-reuse mechanism, which is credited to arXiv 2611.23811 in every release copy from render v13. The owner can downgrade the verdict.
