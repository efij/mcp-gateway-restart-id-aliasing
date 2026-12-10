# Cycle 4 probe: agentgateway request.id after SIGKILL and restart

Date: 2026-12-10. Owner: Efi Jeremiah. Private: lead folder only, nothing filed upstream.

## Pinned versions

| Item | Pin |
|---|---|
| agentgateway | release v1.8.1, commit b22a72a024a29699b559ea8df2deb32c7bcb4ccf (image label `org.opencontainers.image.revision` matches), image `ghcr.io/agentgateway/agentgateway@sha256:d6298255637ec9712b02287d7eb097dc419dd2093b0946567714b51838b9b695` (amd64) |
| Stub and driver runtime | `python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` (python:3.12-slim), stdlib only |
| Host | Docker Desktop 7.0.14 (linuxkit), Intel i5-1038NG7, 1-minute load gated at 16 |
| MCP client protocol | 2025-06-18 (driver header) |

## Setup

Internal Docker network `r24probe-net` (`--internal`, no egress), containers `r24probe-stub`, `r24probe-gw`, `r24probe-drv`, each `--cpus 1 --memory 256m --pids-limit 128 --cap-drop ALL`. The stub exposes one inert tool, `record_note`, that only appends an fsynced line (the upstream oracle) and can sleep to hold a call in flight. Per run: phase A opens a session and makes N=8 calls, then one call held 8 s at the stub; when the stub has recorded it the orchestrator sends SIGKILL to the gateway, saves `docker logs` (everything that survived), restarts the same container; phase B opens a new session and makes M=12 calls. M > N so the post-crash counter passes the in-flight call's id. Two log configs: `gw-config.yaml` (`info,request=debug`, the minimum that puts `request.id` in the access log, log.rs:1945-1956) and `gw-config-debug.yaml` (global `debug`, so every event inside a request also carries `request.id`, telemetry.rs:621-625). Controls: same flow with no kill (`CONTROL=1`), 2 runs.

Files: `run_probe.sh`, `stub_mcp.py`, `driver.py`, `analyze.py`, `test_analyze.py` (self-check, prints `ok`), configs, `runs/*/` raw output, `results.jsonl` (analyze output), `MANIFEST.sha256`. Redaction: none needed; the logs hold only synthetic call ids, gateway-issued session ids and Docker bridge addresses (172.22.0.x). Grep for owner name, home path and e-mail found nothing.

## Result

| Config | Runs | Pre-crash access lines | Post-crash access lines | Post-crash request.id values that repeat a pre-crash id | Of those, tools/call | Unique-but-wrong joins (J2) | Collisions on (mcp.session.id, request.id) | Lines with trace.id |
|---|---|---|---|---|---|---|---|---|
| info,request=debug | 5 | 10 each | 14 each | 10 each (ids 1 to 10) | 8 each | 0 | 0 | 0 |
| debug | 5 | 10 each | 14 each | 11 each (ids 1 to 11) | 9 each | 1 each (id 11, tools/call) | 0 | 0 |
| debug, no kill (control) | 2 | 10 each | 14 each | 0 (post ids start at 11) | 0 | 0 | 0 | 0 |

`connection.id` repeated the same way (10 and 11 per run). In all 10 crash runs the in-flight call reached the stub and executed, the driver saw `RemoteDisconnected`, and no access line was written for it (the published orphaned effect, 2611.23353).

Hypothesis outcome: holds, with a scope limit.

- J1, id-only join. Every post-crash access line with `request.id` 1 to 10 has a pre-crash line with the same id: 10 of 14 post-crash lines per run, 50 of 70 over the five info runs. A join on that field alone returns two lines for those ids. That is the "ambiguous" outcome of 2611.23353 unless the investigator picks one.
- J2, unique-but-wrong. At global debug, the in-flight call left 7 pre-crash debug events tagged `request.id=11` (route selection, "initializing target: stub") and no access line. After restart the eleventh request, a phase-B tools/call, got `request.id=11` and a 200 access line. Joining the executed call's events to "its" access line by request.id returns exactly one line, the wrong one, reporting success under a different session. 5 of 5 debug runs. No duplicate warns the investigator, which is what separates it from "ambiguous". At `info,request=debug` the in-flight call leaves no line at all, so J2 cannot occur (0 of 5).
- Not affected: a join on `(mcp.session.id, request.id)` had 0 collisions in all runs, because session ids embed a random UUID. A time window or the restart line (`version: 1.8.1`) also separates the incarnations. `trace.id` is absent without tracing configured.

## Mechanism (pinned commit b22a72a0)

- crates/core/src/telemetry.rs:45-46: `static NEXT_CONNECTION_ID` and `static NEXT_REQUEST_ID: AtomicU64 = AtomicU64::new(1)`; :73-77 `request_scope` takes `NEXT_REQUEST_ID.fetch_add(1, ...)`. Process memory only, so each start reissues 1, 2, 3.
- crates/core/src/telemetry.rs:621-625 (JSON) and :390-394 (text): every event inside the request scope is tagged with the same `request.id`.
- crates/agentgateway/src/telemetry/log.rs:1945-1956: the access log emits `connection.id` and `request.id` only when target `request` is at DEBUG. log.rs:2051-2054 emits `mcp.session.id`. log.rs:1894-1898: `trace.id` comes from the outgoing or incoming span and is absent when neither exists.

## Other two gateways (source reading only, prior-art-cycle4.md has file:line)

Docker MCP Gateway v0.44.3 writes no per-call id, so there is nothing to alias. IBM ContextForge v1.1.2 uses `uuid4().hex` for its correlation id, so it does not repeat after restart, though it keeps a client-supplied id without validation. Neither was probed: the source answers the restart question and a run would add cost without a different outcome.

## Security relevance and disclosure

This is a forensic-integrity weakness (CWE-694 pattern), not an access-control flaw: no attacker capability is gained, and the effect needs a crash plus an id-only join. Kept private in this folder. No issue was filed. If the research proceeds, `docs/disclosure.md` should offer agentgateway maintainers a short private note before any public claim, with the systemd `_SYSTEMD_INVOCATION_ID` pattern (a per-start id on every line) as the suggested fix.

## Concept verdict

`post-restart id aliasing` is rename-of-existing: identifier reuse across restarts (arXiv 2610.35151; CWE-694), with the same restart-at-1 misattribution reported in herddb PR #848 and react-native issue #60712 (prior-art-cycle4.md). Proposed to the engine as such. Engine rank after the proposals: priority 75.0, ineligible ("no new_concept with a definition and nearest-term difference"). No research selected, no charter written.

## Decisions (logged here, not asked)

- Probed only agentgateway; the other two by source, because neither has a restart-reset counter.
- Ran a global-debug variant in addition to the access-log-only config, because only debug leaves pre-crash events for the in-flight call, which J2 needs.
- No engine `claim` proposed: the concept is rename-of-existing, so a claim would not change eligibility, and the probe bytes are not yet engine evidence.
- `evidence` rating raised from 4 to 5, citing the log.rs source and this probe; other ratings kept.

antislop: PASS | grep for em dash (0) and banned words (none) over RESULT.md and prior-art-cycle4.md, 2026-12-10
