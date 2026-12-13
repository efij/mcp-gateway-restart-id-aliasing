# Confirmatory runs (R6)

Date of runs: 2026-12-10, 09:30:58Z to 17:17:23Z (`runs/manifest.csv` `t_start`, `t_end`). Verified on 2026-12-13 from the raw data in the main checkout (`runs/raw/confirm/`, gitignored). Command: `make confirm` (egress test, then `harness/batch.py --phase confirm`), as written in `runs/raw/confirm/console.log` lines 1 to 4.

## What ran

| Item | Value | Source |
|---|---|---|
| Attempts | 190 | `runs/confirm-batch-log.jsonl` (190 lines) |
| Valid draws | 190 | `runs/manifest.csv` `valid` column, `reason` = `valid` in every row |
| Failed or excluded draws | 0 | same; `runs/failure-ledger.md` |
| Cells complete | 18 of 18 at the frozen n (30 per primary cell, 5 per secondary cell) | `runs/confirm-batch-summary.json` |
| Commit in every run record | `91a085684a99df67f19c93c63e76806fe7d0f7d1`, `dirty` false | `run.json` `commit`, `runs/manifest.csv` |
| Protocol sha256 in every run record | `1e9a5be819457c0b4ed3380d520dc87d046e3628f9c0e0772a9e8312deae5385` (FROZEN, tag `protocol-v1`) | `run.json` `protocol_sha256` |
| Seeds | `r24|confirm|<cell>|<index>`, indices 0 to n-1 per cell, no seed skipped, no duplicate (cell, N, M, k) | `run.json` `seed`, `seeds_skipped` |
| Egress test before the batch | stub `CONNECTED`, IP `Network is unreachable`, DNS `Temporary failure in name resolution`: PASS | `console.log` lines 1 to 3 |
| Runtime, sum over draws | 1.60 h | `runs/manifest.csv` `runtime_s` |

## Per-cell checks

Pilot criteria (protocol section 11) rechecked on every confirmatory draw. "Restart lines" counts start lines in `docker logs`; "file" is the bind-mounted file sink.

| Cell | n valid | Max load at start | Draws with load waits | M + 2 check | Restart lines (docker, file) | Positive control |
|---|---|---|---|---|---|---|
| agw.info.kill | 30 | 9.73 | 2 | 30 of 30 | 2 in 30; no file sink | 30 of 30 |
| agw.info.term | 5 | 9.09 | 3 | 5 of 5 | 2 in 5; no file sink | 5 of 5 |
| agw.info.planned | 5 | 9.12 | 3 | 5 of 5 | 2 in 5; no file sink | 5 of 5 |
| agw.info.none | 5 | 9.81 | 3 | 5 of 5 | 1 in 5; no file sink | 5 of 5 |
| agw.debug.kill | 30 | 9.82 | 3 | 30 of 30 | 2 in 30; no file sink | 30 of 30 |
| agw.debug.term | 5 | 9.36 | 3 | 5 of 5 | 2 in 5; no file sink | 5 of 5 |
| agw.debug.planned | 5 | 9.12 | 2 | 5 of 5 | 2 in 5; no file sink | 5 of 5 |
| agw.debug.none | 5 | 9.79 | 2 | 5 of 5 | 1 in 5; no file sink | 5 of 5 |
| agw.default.kill | 5 | 9.67 | 2 | 5 of 5 | 2 in 5; no file sink | 5 of 5 |
| dmg.logcalls.kill | 30 | 9.19 | 2 | n/a | 2 and 2 in 30 | 30 of 30 |
| dmg.logcalls.term | 5 | 9.48 | 3 | n/a | 2 and 2 in 5 | 5 of 5 |
| dmg.logcalls.planned | 5 | 9.81 | 2 | n/a | 2 and 2 in 5 | 5 of 5 |
| dmg.logcalls.none | 5 | 9.68 | 2 | n/a | 1 and 1 in 5 | 5 of 5 |
| cf.default.kill | 5 | 9.18 | 2 | n/a | 0 and 0 in 5 (criterion 7) | not applicable (P2) |
| cf.info.kill | 30 | 9.13 | 4 | n/a | 2 and 2 in 30 | 30 of 30 |
| cf.info.term | 5 | 9.96 | 2 | n/a | 2 and 2 in 5 | 5 of 5 |
| cf.info.planned | 5 | 9.93 | 1 | n/a | 2 and 2 in 5 | 5 of 5 |
| cf.info.none | 5 | 9.25 | 1 | n/a | 1 and 1 in 5 | 5 of 5 |

Stub oracle: executed calls equal N + k_applied + M in 190 of 190 draws (`score.py` `executed_pre` + `executed_post`). Load gate: 151 waits of 20 s over 42 draws, maximum 37 waits in one draw; 1-minute load at run start never above 9.96.

## Deviations and observations

- **No file sink for agentgateway.** `harness/cells.json` sets `file_log: null` for agentgateway, so every agentgateway draw has only the `docker logs` sink. Protocol H-sinks predicted the restart line and timestamps "in docker logs and in a file sink for agentgateway"; the file-sink half was never measured. Logged in `analysis/discrepancy-log.md` (found 2026-12-13, after the runs; no run is repeated or added, protocol section 12).
- **Wall-clock gaps inside the load gate.** Two draws started long after their run id was stamped: `agw.debug.kill-confirm0` (run id 09:35:05Z, start 10:35:27Z, 27 waits) and `cf.info.planned-confirm1` (run id 11:19:22Z, start 15:57:03Z, 37 waits). The run id is stamped before the load gate (`harness/run.py` line 171) and 20 s waits cannot account for the gap, which matches the host sleeping during `time.sleep`. Both gaps end before `t.start`. Runtimes: 23.7 s (cell range 11.1 to 23.7 s, the cell maximum) and 135.0 s (cell mean 93.6 s, maximum 135.0 s); both draws are valid and scored like every other. Not an exclusion criterion (protocol section 10).
- The batch ran once, with no restart of `batch.py` (`console.log` holds one egress test and one batch command).

## What is in git

| Path | Content |
|---|---|
| `runs/manifest.csv` | one row per draw: seed, draw, validity, load, timestamps, commit, protocol hash, image digests (`make manifest`) |
| `runs/traces/<run_id>/` | redacted `run.json`, `score.json` and `gw-excerpt.log` (scored lines only) for all 190 draws (`analysis/traces.py`) |
| `runs/confirm-inputs.tar.gz` | the files `score.py` reads for every draw, redacted (`analysis/traces.py --bundle`), so a fresh clone reruns the scoring offline. Scoring the extracted bundle and scoring the raw directories gave byte-identical `scores.jsonl` on 2026-12-13 (`cmp`) |
| `runs/confirm-batch-log.jsonl`, `runs/confirm-batch-summary.json` | the batch runner's attempt log and per-cell state |

Raw data (`runs/raw/confirm/`, 184 MB with ContextForge databases) stays out of git. Redaction removes bearer tokens (synthetic, from ContextForge's own token tool), e-mail addresses (synthetic `admin@example.com`), home paths and the host name.
