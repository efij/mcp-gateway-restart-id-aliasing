# Protocol (pre-registration)

Status: FROZEN at tag `protocol-v1` (2026-12-10, after the pilot in `docs/pilot.md`). Changes follow section 14.
Date: 2026-12-10. Binding inputs: `docs/charter.md`, `docs/novelty-decision.md`, `docs/related-work.md`, `docs/adversarial-review.md` (cited as AR-nn), `docs/threat-model.md`, plan `~/.claude/plans/research-24/2026-12-10-study.md` (Revision 1 cited as RVn, Revision 2 as R2-n; Revision 2 wins where they differ). Source facts carry file:line at agentgateway v1.8.1 (b22a72a0), Docker MCP Gateway v0.44.3 (7e0f3427) and ContextForge v1.1.2 (ddc60dad), as read in the lead's `prior-art.md` (cited as lead-pa) and `prior-art-cycle4.md` (lead-pa4) and in R1. Harness references are to branch `r4-harness` at d485774 (`analysis/score.py`, `analysis/parsers.py`), which is still being built; section 13 lists what the harness must match before the pilot.

Labelling (RV11): the confirmatory work is a pre-registered replication and extension of the exploratory probe in `exploration/probe-2026-12-10/`, not a discovery. Probe runs are never pilot or confirmatory data.

## 1. Research question (narrowed)

Statement of record (R2-3): the charter's falsifier has a documentation clause. R1 found it met: agentgateway's docs never mention `request.id`, they correlate by time, session and trace id, and the default `info` level prints no `request.id` (novelty-decision.md "Investigator persona check"). The aliasing claim was narrowed after that result, from a claim about investigative practice to a claim about the field. The abstract of every paper draft says so.

Question, as narrowed by novelty-decision.md and R2-1:

1. **Aliasing (field semantics).** On agentgateway v1.8.1 with a log configuration that prints `request.id` (`info,request=debug`, reported first, and global `debug`), after SIGKILL and restart, does a lookup of the in-flight call's id over access lines return exactly one access line that belongs to a different session, as the source rule predicts draw for draw? Which checks (session, duration arithmetic, restart line, timestamp order) expose that binding, and which sinks keep what those checks need?
2. **Loss (orphaned effect, replication of arXiv 2611.23353).** Under SIGKILL, SIGTERM then restart, a planned restart and no restart, how many executed calls have no line in each gateway's own log, and how many lines describe calls that never executed, on each runnable gateway?

Concept: post-restart id aliasing extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html) and identifier reuse in arXiv 2610.35151. Definition (R2-1): after a gateway restart, a lookup of the in-flight call's id over access lines returns exactly one access line, and it belongs to a different session. Earlier wording that called the binding unwarned is dropped (AR-01).

## 2. Hypotheses and registered directions

No hypothesis test is run on a deterministic outcome (R2-4). Each item is a count with a pre-stated direction; proportions carry Wilson 95% intervals (section 9).

| Id | Statement | Registered direction | Reported as |
|---|---|---|---|
| H-info | agentgateway at `info,request=debug`, SIGKILL arm: J2 wrong bindings | J2 = 0 in every draw: the in-flight call leaves no line tagged with its id (probe: 0 of 5). J1 access duplicates > 0 whenever post-restart traffic exists: J1-access = min(N, M) + 2 per draw. | Reported before H-alias (R2-14). J2 count, J1 count per draw, both for `request.id` and `connection.id`. |
| H-alias | agentgateway at global `debug`, SIGKILL arm: observed J2 ids per draw equal the draw-only prediction (section 4) | Concordance in every draw (probe: 5 of 5 debug crash runs gave the predicted J2 at id 11). | Concordance x of n draws, Wilson 95% upper bound on the mismatch rate. Every J2 number carries "at global debug" in the same sentence. No J2 prevalence rate (R2-4). |
| H-disamb | For each J2 wrong binding: which of D1 to D4 is available in the sink and which exposes it | D1, D2 and D3 available and exposing in every wrong binding in docker logs at global debug; D4 exposes none (an access line is written at completion, so a later timestamp is consistent with a long call, AR-02). | Per check: available a of n, exposes e of n wrong bindings. |
| H-loss | Per runnable gateway and restart arm: executed calls with no per-call line (loss) and per-call lines with no executed call (extra) | Source-based prediction per gateway, table below, stated before any run. | Per draw counts; never-written vs written-but-lost; loss and extra separately; draws with both nonzero flagged (R2-10, R2-11). |
| H-leak | Do `request.id` or `connection.id` reach upstream request headers, client response headers, `/metrics`, or trace or OTLP output | Absent from upstream headers (probe `debug-rep1/stub.jsonl:1` lists no id header). Response headers, `/metrics` and traces: no prediction from source. | Present or absent per sink per gateway (R2-7). |
| H-sinks | Do the restart line and per-line timestamps survive in each sink | Both survive in docker logs and in a file sink for agentgateway (restart line at info, run.rs:55; JSON `time` key, telemetry.rs:612-618). Docker MCP Gateway `--log-calls` lines carry no timestamp (parsers.py `dmg` docstring, log_calls.go:33, :43). | Present or absent per sink per gateway (R2-8). |

### H-loss predictions from source (stated before runs, R2-10)

Terms are defined in section 3. "k" is the number of calls in flight at the signal.

| Gateway and config | Where the per-call line is written | SIGKILL prediction | SIGTERM then restart | Planned restart, no call in flight | No restart |
|---|---|---|---|---|---|
| agentgateway, `info,request=debug`, global `debug`, default `info` | At request end, `impl Drop for DropOnLog` (log.rs:1563), through a 10,000-line non-blocking queue to stdout (telemetry.rs:245-248) | loss = k per draw, all never-written (the calls never completed). Written-but-lost: 0 expected at these rates, not excluded by source. Extra: 0. | Per held call, either an error-status access line or none; loss between 0 and k, not fixed by source (pre-pilot decision P1); reported two-sided. | loss 0, extra 0 | loss 0, extra 0 |
| Docker MCP Gateway, `--log-calls --log <file>` | Before forwarding: "Calling tool" (log_calls.go:33), unbuffered `fmt.Fprintf` to stderr (log.go:10, :25-29), tee to file with `--log` (run.go:150-160); "took" line only on success (:43) | loss 0. Missing "took" completion lines = k, counted as missing completions, not loss. Extra: 0 in this design, because the signal is sent only after the stub has recorded every in-flight call (a call killed before reaching the server would be extra, lead-pa "Implications"). | Two-sided. | loss 0, extra 0 | loss 0, extra 0 |
| ContextForge, `LOG_LEVEL=INFO` | "MCP tool call started" before `invoke_mcp_transport` (tool_service.py:7027-7033, :7036); "completed" after (:7040) | loss 0; missing "completed" lines = k, counted as missing completions. Extra 0. | Two-sided. | loss 0, extra 0 | loss 0, extra 0 |
| ContextForge, default `LOG_LEVEL` (ERROR, config_sections.py:92) | No per-call line (INFO lines off) | No per-call line exists for any executed call, crash or not: a configuration fact, scored as `config_no_line`, never as written-but-lost or never-written (pre-pilot decision P2), reported apart from crash loss (lead red-team finding 3). | same | same | same |

### Source facts, not tests (RV7)

- Session-scoped join (J3): `mcp.session.id` embeds a random UUID (probe RESULT.md "Not affected"), so (session, id) pairs do not repeat across sessions; scoped joins are prior work, credited to arXiv 2612.04590 ("We therefore join IDs by connection, type, and value", AR-13).
- Incarnation-aware join (J4a): agentgateway prints `version:` at startup at info (run.rs:55); the per-start field pattern is credited to systemd `_SYSTEMD_INVOCATION_ID` (R2-13).
- Docker MCP Gateway writes no per-call id (log_calls.go:33, lead-pa4), so there is nothing to alias. ContextForge generates `uuid4().hex` correlation ids (utils/correlation_id.py:93-109, lead-pa4), so generated ids do not repeat after a restart; it keeps a client-supplied id unvalidated (lead-pa4), which is out of scope (threat model section 7).
- These are reported with observed counts when a gateway runs, and are not part of any claim of a test.

## 3. Definitions

Notation per draw: N pre-crash calls, M post-restart calls, k calls in flight at the signal. "Pre" lines are the first `wc -l gw-pre.log` lines of `gw-all.log` (captured after the signal, before the restart); "post" lines are the rest (score.py docstring). An access line is the per-call record an investigator would cite: agentgateway `scope":"request"`, Docker MCP Gateway "Calling tool", ContextForge "MCP tool call started" (parsers.py). Every join is scored for `request.id` and, separately, for `connection.id` (R2-9).

- **In-flight call**: a `tools/call` the stub recorded (in `stub.jsonl`) before the signal and for which the driver had no response at the signal.
- **In-flight id**: an id that appears on a pre line and on no pre access line (score.py `inflight`).
- **J1 (id-only, ambiguous)**: count of post access lines whose id also appears on a pre line. J1-access is the subset whose id appears on a pre access line: a lookup by that id returns two access lines.
- **J2 (id-only, unique-but-wrong)**: for an in-flight id i, the lookup "access lines with id = i" over the whole stream returns exactly one line, and that line's session (`mcp.session.id`) differs from the in-flight call's session (from the driver record). J2 per draw is the set of such ids.
- **J3 (session plus id)**: lookup by (`mcp.session.id`, id). Count of post access lines whose pair matches a pre access line, and count of in-flight calls for which the lookup returns a line of another call.
- **J4a (incarnation by restart line)**: each line gets an incarnation index from the count of restart lines above it; lookup by (incarnation, id). Count of wrong bindings.
- **J4b (incarnation by time)**: lookup by id, keeping only access lines whose start time (line time minus `duration`) is within tolerance τ = 1 s after the in-flight call's first pre line. Count of wrong bindings.
- **D1 session check**: the in-flight call's `mcp-session-id` request header in its debug events differs from the bound line's `mcp.session.id`. Available only where the debug event carries the header.
- **D2 duration arithmetic**: the bound line's time minus its `duration` is later than the in-flight call's first event plus τ, or later than the restart line.
- **D3 restart line**: a restart line lies between the in-flight call's last event and the bound line in the same sink.
- **D4 timestamp order only**: the bound line's timestamp precedes the in-flight call's first event. Expected never to expose (section 2).
- For each D check: **available** = the sink holds the fields the check reads; **exposes** = available and the check contradicts the binding.
- **Executed**: a `stub.jsonl` line, with its phase from `call_uid` (`-A-` pre, `-B-` post).
- **Loss**: executed calls in a phase minus that phase's per-call lines, floored at 0, and by identity where the line carries the call's arguments (Docker MCP Gateway arguments summary). **Extra**: per-call lines minus executed calls, floored at 0. Both reported per phase; a draw with loss > 0 and extra > 0 is flagged (AR-11).
- **Never-written**: a missing line for a call the gateway's write path had not reached at the signal. For agentgateway (writes at completion), a missing line for a call in flight at the signal. **Written-but-lost**: a missing line for a call whose write was due before the signal: for agentgateway, a call the driver saw complete before the signal; for Docker MCP Gateway and ContextForge INFO (write before forward), any executed call. The file sink and `docker logs` are compared per draw where both exist (RV8).
- **Missing completion**: a call with a start line and no completion line (Docker "took", ContextForge "completed"). Not loss.

## 4. Mechanism rule (draw-only prediction, R2-5)

For agentgateway, ids count requests since process start (telemetry.rs:45-46, :73-77). Each session sends `initialize` and `notifications/initialized` before its calls, so:

- in-flight ids predicted from the draw: N + 3 to N + 2 + k (score.py `draw_inflight_ids`);
- post-restart request count: M + 2 (score.py `post_requests`); the harness checks per draw that the counted post-restart requests equal M + 2 and logs every draw where they do not;
- predicted J2 ids: in-flight ids i with i ≤ M + 2 (score.py `draw_reach`), at a config that tags pre-crash events with the id (global `debug`); none at `info,request=debug`.
- **Concordant** draw: observed J2 ids equal predicted J2 ids. The concordance field compares `draw_reach` with observed J2, never ids read from the log being scored (AR-05).
- SIGTERM arm: no draw-only prediction (P1). `predicted_j2` and `concordant` are null; observed J2 ids are reported per draw as a descriptive count, next to `draw_reach`.

Time to reissue (R2-6), labelled derived in every copy: a call in flight after the crashed process served R requests carries id R + 1 and is reissued after R + 1 post-restart requests, so at a steady request rate r the reissue comes about (R + 1) / r after restart. Checked against runs: per draw, the time from the restart line to the bound access line against (N + 3) over the observed phase B rate. Any statement about long-running gateways is derived from this rule, not measured (AR-06).

## 5. Units, draws and seeds

- Unit of analysis: one randomized draw, run once in one cell (RV2). Identical (N, M, k) draws within a cell are rejected by the generator and redrawn, so no unit is counted twice.
- Draw distribution: N uniform on 1..30, M uniform on 0..40, k uniform on {1, 4}, from Python `random.Random(seed)`.
- Seeds: the string `r24|<phase>|<cell>|<index>`, phase `pilot` or `confirm`. Pilot and confirmatory seeds never overlap. Seeds and draws are written into each `run.json` before the run starts.
- Arms where no call is in flight (planned restart, no restart) record `k_applied = 0`.

## 6. Cells

Cell = gateway x log config x restart arm. Restart arms (RV6): **K** SIGKILL after the stub has recorded the k in-flight calls, then start; **T** SIGTERM at the same point, wait for exit, then start; **G** planned restart with no call in flight; **C** no restart (phase B continues on the same process).

| Gateway | Log config | K | T | G | C |
|---|---|---|---|---|---|
| agentgateway v1.8.1 | `info,request=debug` | primary | secondary | secondary | secondary |
| agentgateway v1.8.1 | global `debug` | primary | secondary | secondary | secondary |
| agentgateway v1.8.1 | default `info` | secondary (loss and sinks only) | | | |
| Docker MCP Gateway v0.44.3 | `--log-calls --log <file>` | primary (loss) | secondary | secondary | secondary |
| ContextForge v1.1.2 | `LOG_LEVEL=INFO`, `LOG_TO_FILE=true` | primary (loss) | secondary | secondary | secondary |
| ContextForge v1.1.2 | default `LOG_LEVEL` | secondary (configuration fact) | | | |

A gateway that cannot run offline after the bounded bring-up (D5, RV9) has its cells marked source-only with the attempt recorded in `docs/harness.md` and the failure ledger. H-leak and H-sinks are recorded in every run of every runnable cell.

## 7. Sample size

Fixed at the pilot freeze: **30 draws per primary cell, 5 per secondary cell**, 4 primary and 14 secondary cells (section 6), **190 draws**; all three gateways run (`harness/cells.json` `n`). The R3 placeholder was 10 per secondary cell (260 draws). Pilot projection (`docs/pilot.md`): mean wall time per draw including load-gate waits, times n, gives 7.13 h at 30/10 and 4.86 h at 30/5; runtime without waits gives 3.08 h at 30/10. Applying the rule below to wall time (load waits are part of the wall time a batch takes), secondary cells were cut to 5. Primary cells keep 30; no further cut is written, so the 4.86 h projection stands above the 4 h target. Reason for 30: with 30 of 30 concordant draws the Wilson 95% upper bound on the mismatch rate is 11.4% (3.8416 / 30 / (1 + 3.8416 / 30)); a smaller n would leave a bound too wide to say anything. If pilot runtime projects confirmatory wall time above 4 hours (plan target), secondary cells are cut to 5 draws first, primary cells keep 30, and the change is written here before the freeze.

## 8. Endpoints

Primary:

1. H-info: J2 and J1-access counts per draw in agentgateway `info,request=debug` K, both id fields.
2. H-alias: concordance x of n draws in agentgateway global `debug` K.
3. H-loss: loss and extra per draw per primary loss cell, split never-written and written-but-lost.

Secondary: J1, J3, J4a, J4b counts in every agentgateway cell; H-disamb counts; H-leak and H-sinks presence tables; missing completions; loss and extra in every secondary cell; time to reissue (derived, section 4); load average per run as a covariate (RV10).

## 9. Statistics

- Exact counts for every endpoint, per cell, with n.
- Wilson score 95% intervals for proportions: concordance (mismatch rate upper bound), D check availability and exposure, share of in-flight calls lost. Calls within a draw share a draw, so call-level shares are descriptive; the draw is the unit.
- No Fisher test, no Holm, no p-values: the outcomes are deterministic given the draw (R2-4).
- No J2 prevalence rate and no pooling across gateways or log configs.
- Analysis runs only through `make report` over recorded runs.

## 10. Exclusions

Decided before any outcome is scored and never on a J or loss value. Every excluded draw stays in the failure ledger with its reason and is counted in the report (intention-to-test).

- The in-flight calls do not all reach the stub before the orchestrator's wait times out (K and T arms).
- The gateway fails to start after the signal, or phase B ends before M calls for a reason other than the planned signal.
- A container is killed by the memory limit (OOM) or the run exceeds its time limit.
- A capture file (`gw-pre.log`, `gw-all.log`, `stub.jsonl`, driver record) is missing or empty.
- The post-restart request count differs from M + 2 (section 4): the draw is kept for loss, excluded from concordance, and listed.

An excluded draw is replaced by the next seed index in that cell until the cell reaches its n or the stop rule fires.

## 10a. Pre-pilot decisions (2026-12-10, R5, before any pilot draw)

**P1. SIGTERM prediction for agentgateway (source read after the R4 smoke; the smoke informed it).** The R4 smoke T draws showed the behavior first, and this prediction was written after reading the source to explain it, so it is not independent of those two draws. Source at v1.8.1 (b22a72a0):

- SIGTERM ends `Shutdown::wait` (crates/core/src/signal.rs:66) and `wait_termination` starts a graceful drain (crates/agentgateway/src/app.rs:316-324).
- The drain deadline defaults to 5 s when neither `CONNECTION_TERMINATION_DEADLINE`, `connectionTerminationDeadline` nor `TERMINATION_GRACE_PERIOD_SECONDS` is set (crates/agentgateway/src/config.rs:347-367); the harness sets none. Minimum drain defaults to 0 (config.rs:344-346).
- At the deadline the drain logs "drain duration expired with pending connections, forcefully shutting down" and fires force shutdown (crates/core/src/drain.rs:61-78). Each connection task then drops its request future and logs "connection forcefully terminated" (crates/agentgateway/src/proxy/gateway.rs:355-359).
- The access line is written when the request's `DropOnLog` drops (crates/agentgateway/src/telemetry/log.rs:1563), so a force-terminated call can still get a line, with an error status.
- In parallel, `wait_termination` returns once the binds are drained and telemetry is flushed (app.rs:325-341, gateway.rs:263-269), and the process exits after `wait_termination` (crates/agentgateway-app/src/commands/run.rs:211); the log guard flushes only lines already queued (run.rs:45, crates/core/src/telemetry.rs:245-248).
- The harness holds each in-flight call 8 s (`hold_s`, harness/cells.json) and signals 0.5 s after the stub records it, so every held call outlasts the 5 s deadline.

Prediction for every agentgateway T cell: the gateway exits about 5 s after SIGTERM with exit code 0; each held call is force-terminated; its access line is written (level `error`) only if the connection task's drop runs before process exit, and source fixes no order between the two. Loss per draw is between 0 and k, never-written; extra 0. No draw-only J2 prediction for T (section 4); J2 under T at global debug is reported per draw, descriptively. Smoke evidence that shaped this (not data): `agw.info.term` (k = 1) wrote the held call's access line at level `error` 4 ms after "binds drained"; `agw.debug.term` (k = 4) wrote none of the four; both `run.json` records show exit code 0 and 5.2 to 5.3 s from signal to exit. `docs/harness.md` had said exit code 1 after 7.5 s for the debug draw; that was wrong against its own `run.json` and is corrected there.

**P2. ContextForge default `LOG_LEVEL`.** At the default level ContextForge writes no per-call line (config_sections.py:92, ERROR). Missing lines in `cf.default.kill` are a configuration fact: "no per-call line exists". The scorer reports them as `config_no_line_pre` and `config_no_line_post` with `no_per_call_line: true`, and sets written-but-lost and never-written to 0 for that config (analysis/score.py `NO_PER_CALL_LINE`, test `test_cf_default_loss_is_configuration_fact`). The R4 scorer had filed them as written-but-lost.

**P3. Egress test positive control.** `make egress-test` now also starts the stub on `r24-net` and passes only if the test container reaches the stub (TCP to `r24-stub:8000`) while IP and DNS egress both fail (harness/run.py `egress_ok`, test `test_egress_needs_blocked_outside_and_reachable_stub`). Output 2026-12-10 before the pilot: `{"stub": "CONNECTED", "ip": "blocked: OSError [Errno 101] Network is unreachable", "dns": "blocked: gaierror [Errno -3] Temporary failure in name resolution"}`, PASS.

**P4. Run record.** Every run record stores `protocol_sha256`, the sha256 of this file at run time (harness/run.py `protocol_sha256`). A `confirm` run refuses to start unless this file says `Status: FROZEN` and the working tree is clean (`confirm_blocker`).

## 11. Pilot go/no-go

Pilot: 3 draws per runnable cell with `pilot` seeds, never reused. Go for a cell when every criterion holds on all 3 draws:

1. The harness completes the draw: `run.json` written with seed, draw, arm, image digests and timestamps; exit status recorded.
2. Oracle and log captured: `stub.jsonl` executed count equals the expected count for the arm; `gw-pre.log` and `gw-all.log` present; restart line count matches the arm (2 for K, T, G; 1 for C); the file sink exists where the cell has one.
3. Load gate held: 1-minute load average at or below 10 at run start, logged with any wait (charter, RV10).
4. Runtime per draw recorded; the projection of total confirmatory wall time is written into section 7.
5. Positive control: removing one known pre per-call line raises the scored loss by exactly 1 (score.py `positive_control_ok`). Not applicable where the config writes no per-call line (ContextForge default, P2).
6. For agentgateway cells: the M + 2 check holds.
7. Criterion 2's restart line count is not applicable to ContextForge default `LOG_LEVEL`, which writes no start line at ERROR (P2); decided at the pilot, before the freeze.

Egress or isolation test failure blocks the whole batch. A harness bug found in the pilot is fixed with a test and the cell's pilot is rerun on new pilot seeds. A cell that fails is excluded before the freeze, listed here with the failing criterion, and gets no confirmatory run.

## 12. Stop rule

- Charter stop conditions apply to every run (charter "Stop conditions"); kill switch in charter "Kill switch".
- Three consecutive failed draws in one cell: stop that cell and repair the harness before more runs.
- Confirmatory runs end when every cell has its n or is logged as failed. No draws are added after results are seen.
- Novelty stop rules apply to claims (novelty-decision.md "Stop rule"): negative result, confirmation, replication, stop.

## 13. Harness alignment required before the pilot

From branch `r4-harness` at d485774 and R2: concordance from `draw_reach` (AR-05); `connection.id` parsed and scored (AR-09); J4 split into J4a and J4b (AR-12); D1 to D4 scorers; never-written vs written-but-lost split; header capture at the stub and the driver, `/metrics` scrape, and a trace sink where one runs offline (AR-07); per-sink restart line and timestamp check (AR-08); seeded draw generator with duplicate rejection (section 5). Each lands with a test.

## 14. Deviation procedure

Before the freeze, edits go into this file with a dated line in the change log below. After `protocol-v1`, any change to cells, definitions, predictions, n or statistics is logged in `analysis/discrepancy-log.md` before the affected run (date, section, old text, new text, reason, whether any result had been seen) and recorded with `$E propose experiment` with `"action": "explore"`; a changed frozen field needs a new `protocol_id` with `supersedes`. Results under a deviation are reported next to the frozen-protocol result, never in its place. Predictions are never edited after the freeze.

## 15. Registered expected negatives

Stated now so that a null reads as a result, not a failure:

- J2 = 0 at `info,request=debug` in every draw (H-info).
- J3, J4a and J4b give 0 wrong bindings in every draw (source facts).
- D4 exposes 0 wrong bindings.
- No-restart control: J1 = 0, J2 = 0, loss 0, extra 0. Planned restart: J1 > 0, J2 = 0.
- Docker MCP Gateway and ContextForge: J2 = 0 by construction; loss 0 for their start lines at SIGKILL.
- `request.id` absent from upstream request headers.
- If the global `debug` arm gives J2 = 0 in every draw where the rule predicts it, the aliasing half is reported as a null result for the field (novelty-decision.md "Stop rule").

## 16. Not claimed

- No prevalence: no rate of aliasing in deployments, and no J2 rate across draws, since the draw distribution is chosen by the experimenter (AR-04).
- No silent binding: a whole-stream id search at global debug also returns the pre-crash events (AR-01).
- No harm to doc-following investigators: agentgateway's docs never point at `request.id` (related-work.md "Investigator guidance").
- No production frequency of crashes, restarts or debug logging; global debug logs full request headers and bodies (AR-15).
- No claim about host or power loss; the fault is a process signal.
- Limitation: a multi-replica stream shows the same duplicate ids with no restart, because the counter is a process static (AR-16).

## Change log

| Date | Change |
|---|---|
| 2026-12-10 | R5 pre-pilot: P1 to P4 (section 10a). |
| 2026-12-10 | R5 pilot: stub readiness wait added after a pilot draw failed with the gateway starting before the stub listened (docs/pilot.md); a draw the load gate never starts is retried with the same index and is not a failed draw; failed draws are not scored (no capture to score) and stay in the failure ledger; n fixed at 30 primary, 5 secondary (section 7); go/no-go criterion 7 added for ContextForge default. Status FROZEN. |
| 2026-12-10 | DRAFT written at R3 from plan Revision 1 and Revision 2. Decisions: τ = 1 s for J4b and D2 (fixed before any run; a change at the pilot is allowed only for harness timing reasons and is logged here); agentgateway default `info` and ContextForge default `LOG_LEVEL` added as secondary K cells so the loss result names its configuration; duplicate draws rejected at generation. |

## Post-freeze erratum (addendum, 2026-12-14)

This section was added after the freeze at `protocol-v1`. It changes no cell, definition, prediction, n or statistic, and the body above is not edited (section 14).

- Section 1, "Statement of record", and section 16, "No harm to doc-following investigators": both say agentgateway's docs never mention or point at `request.id`. That was true of the docs at website 8d21a74, as read in R1 on 2026-12-10. Website commits 3160e47 and 5fb0070 (2026-12-10) now document `request.id` and `connection.id`: "The count restarts at 1 when the proxy restarts", and both ids are unique only within one proxy process [R24-C16] (`docs/evidence/agw-website-5fb0070-attribute-reference.md:62`, `docs/related-work.md` addendum 2026-12-14). The not-claimed item in section 16 still stands: the study makes no claim of harm to investigators who follow the docs.

antislop: PASS | docs/protocol.md, docs/charter.md (load gate and J2 lines) | fixed: protocol.md "The words silent and no duplicate are not used" -> "Earlier wording that called the binding unwarned is dropped"; charter.md "the rule for silent" -> "the J2 definition" | kept: "No silent binding" in section 16: the brief requires that not-claimed item by name | unsourced numbers 0 (counts are design choices, or cite probe files, source file:line, plan or AR rows)
