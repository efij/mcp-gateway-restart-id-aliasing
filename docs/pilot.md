# Pilot (R5) and freeze

Date: 2026-12-10. Criteria: `docs/protocol.md` section 11, written at R3 and amended before the first pilot draw by the pre-pilot decisions P1 to P4 (section 10a, commit f6dea18). Pilot draws use seeds `r24|pilot|<cell>|<index>`; confirmatory draws use `r24|confirm|...`, so no pilot unit is reused. Pilot numbers below are harness checks and never enter a result.

Raw data: `runs/raw/pilot/` in the main checkout (gitignored): one directory per draw, `batch-log.jsonl` (every attempt), `manifest.csv`, `scores.jsonl`, `summary.json`.

## Runs

`make pilot` (egress test, then `harness/batch.py --phase pilot --n 3`) ran 55 attempts from 07:45 to 09:23 UTC: 54 valid, 1 failed. After the fix below, `dmg.logcalls.term` was rerun on new pilot seeds (indices 4 to 6, commit 962d8cd): 3 of 3 valid. Total 58 attempts, 57 valid. Commits: f6dea18 for 48 draws, 962d8cd for the last 10 (`run.json` `commit`); the dirty flag is set on 47 of 58 draws because the trace and summary scripts were still uncommitted then. Confirmatory runs refuse a dirty tree (P4).

Egress test before the batch: stub `CONNECTED`, IP `Network is unreachable`, DNS `Temporary failure in name resolution`: PASS.

## Harness fault found and fixed

| Draw | What failed | Fix | Test |
|---|---|---|---|
| `dmg.logcalls.term-pilot2-20261210T090638Z` | Docker MCP Gateway started before the stub listened (load 9.1 at start) and logged `connection refused` to `r24-stub:8000`; no call reached the stub, the orchestrator timed out (`held calls never reached the stub`) | `wait_stub()` polls the stub's port inside its container before the gateway starts (962d8cd) | `test_wait_stub_polls_until_ready_then_gives_up` |

A second change in the same commit: a draw the load gate never starts (90 waits) is retried with the same index and does not count toward the 3-failure stop, since no draw ran (`apply_result`, test `test_load_gate_timeout_is_retried_not_failed`). It did not trigger in the pilot. The failed draw is in `runs/failure-ledger.md`.

## Go/no-go per criterion

| Criterion (section 11) | Result |
|---|---|
| 1. `run.json` written with seed, draw, arm, digests, timestamps, status | 58 of 58 attempts |
| 2. Stub counts equal N + k and M; captures present; restart lines match the arm; file sink where configured | 57 of 57 valid draws. Restart lines in docker logs: 2 in every K, T and G draw, 1 in every C draw, except `cf.default.kill` 0 of 3 draws (no start line at ERROR, criterion 7). File sink present in every Docker MCP Gateway and ContextForge draw. |
| 3. Load at or below 10 at start | max 9.92; 178 gate waits of 20 s in total; one draw (`agw.default.kill` index 1) waited 87 times |
| 4. Runtime per draw recorded | yes, table below |
| 5. Positive control | caught the dropped line in 54 of 54 valid draws that have a per-call line; not applicable in the 3 `cf.default.kill` draws |
| 6. M + 2 check (agentgateway) | 27 of 27 draws |

Decision: **go for all 18 cells.** No cell excluded.

Observed in passing (pilot only, not a result): `agw.debug.kill` rule concordance 3 of 3 draws (8 J2 ids); `agw.info.kill` J2 0 in 3 draws; J3, J4a, J4b wrong bindings 0 in every draw; agentgateway T arm lost 2 of 3 held calls at `info,request=debug` and 6 of 9 at global debug, consistent with the P1 race; ContextForge sent `x-correlation-id` upstream and in responses in every draw; no id found in agentgateway `/metrics`.

## Runtime and n

Mean per draw (seconds, runtime from `run.json`; wall adds 20 s per load-gate wait):

| Cell | Runtime | Wall | | Cell | Runtime | Wall |
|---|---|---|---|---|---|---|
| agw.info.kill | 14.1 | 47.4 | | agw.default.kill | 17.6 | 617.6 |
| agw.info.term | 20.1 | 60.1 | | dmg.logcalls.kill | 14.7 | 48.1 |
| agw.info.planned | 14.4 | 27.8 | | dmg.logcalls.term | 37.9 | 63.6 |
| agw.info.none | 12.9 | 39.5 | | dmg.logcalls.planned | 16.8 | 43.4 |
| agw.debug.kill | 16.5 | 56.5 | | dmg.logcalls.none | 12.5 | 52.5 |
| agw.debug.term | 22.6 | 55.9 | | cf.info.kill | 113.4 | 160.0 |
| agw.debug.planned | 16.2 | 56.2 | | cf.info.term | 127.8 | 167.8 |
| agw.debug.none | 15.6 | 35.6 | | cf.info.planned | 106.6 | 146.6 |
| cf.default.kill | 126.5 | 153.2 | | cf.info.none | 84.2 | 110.9 |

Projected confirmatory time at 30 primary / 10 secondary: 3.08 h of runtime, 7.13 h of wall time with load waits. Host load came from other processes during the pilot (1-minute load reached 63 at 08:16 UTC). By protocol section 7 the secondary cells were cut to 5 draws; primary cells keep 30. Projection at 30/5: 4.86 h wall. Frozen n: **30 per primary cell, 5 per secondary cell, 190 draws** (`harness/cells.json` `n`).

## Freeze

| Item | Value |
|---|---|
| Tag | `protocol-v1` on 9a3ad50 (annotated, pushed to the private origin; no GitHub release) |
| `docs/protocol.md` sha256 | `1e9a5be819457c0b4ed3380d520dc87d046e3628f9c0e0772a9e8312deae5385` (stored in every run record as `protocol_sha256`) |
| Engine freeze | `engine propose experiment`, protocol_id `r24-protocol-v1`, lead `lead-20261208-when-three-open-source-mcp`; returned sha256 `494816ccee44b7422ed4563d40c026ea445cbaeb332240243b97431ddcd40d1a` |

Input manifest (each file stored as an engine evidence blob under its own sha256, through the engine's `store.put`, since a private-repo file has no public URL for a source record):

| File at 9a3ad50 | sha256 |
|---|---|
| docs/protocol.md | 1e9a5be819457c0b4ed3380d520dc87d046e3628f9c0e0772a9e8312deae5385 |
| harness/cells.json | 66c6b76ad69095d2760d1870645a39c9c3ed0fe92a9b03b4fa18eae0f34e34ec |
| harness/run.py | b587ed8296655d61491cc04d064f7d926e4b3f238c4223e32dede9dcf9450217 |
| harness/batch.py | 04d3c99797e5f126bfc9d4b532d5c897762068398f461239c6e37562f92f8bdf |
| analysis/score.py | 8fbfb7077ebefa77c331b0677dfe3bc4054644fa003e4d6334111eb8d1427c56 |
| analysis/parsers.py | 1462926145548726fe0c16cebfda4ac8dfbf84d3de36cd686c053ecbadc7be81 |
| harness/stub_mcp.py, harness/driver.py, harness/gateways/* (6 files) | listed in the engine record |

## Decisions (logged, not asked)

- The 4 h rule was applied to wall time including load waits, not runtime alone, because a batch on this shared host takes wall time.
- Restart-line criterion not applied to ContextForge default (criterion 7), positive control not applicable there; both follow from P2.
- Failed draws are not scored (nothing to score) and stay in the failure ledger.
- Raw data is written to the main checkout's `runs/raw/`, never inside a worktree, so removing the worktree cannot delete it.

antislop: PASS | docs/pilot.md, docs/protocol.md, docs/charter.md, docs/harness.md, runs/failure-ledger.md | fixed: none | kept: "first" (ordinal: "reported first", "first event", "first pilot draw", "showed the behavior first", "First start") | unsourced numbers 0 (counts from runs/raw/pilot manifest.csv, scores.jsonl, summary.json; source lines cited)
