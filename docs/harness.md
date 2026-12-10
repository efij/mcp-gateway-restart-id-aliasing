# Harness (R4)

Status: built 2026-12-10 on branch `r4-harness`. Grown from `exploration/probe-2026-12-10/` (stub, driver and configs reused, shell orchestrator replaced by `harness/run.py`). Definitions live in `docs/protocol.md`; this file records how the harness implements them, the bring-up of each gateway, and the smoke check.

## Layout

| Path | Role |
|---|---|
| `harness/stub_mcp.py` | Inert MCP server. One tool, `record_note`, appends an fsynced oracle line per executed call to `stub.jsonl` (synthetic `call_uid`), can hold a call for `delay_s`; every upstream request's method and headers go to `stub-requests.jsonl` |
| `harness/driver.py` | MCP client. One session, N sequential calls, then k concurrent held calls; one line per call in `driver.jsonl` with response headers |
| `harness/run.py` | Orchestrator: `--cell <gateway.log.arm> --draw <index> --phase smoke\|pilot\|confirm`; `--list`; `--egress-test` |
| `harness/cells.json` | Gateways (image digests, URLs, log configs, arms per log config), primary cells and frozen n. 18 cells, protocol sections 6 and 7 |
| `harness/batch.py` | Pilot and confirmatory batches: round robin over cells, exclusions (protocol 10) with replacement by the next draw index, stop after 3 consecutive failures in a cell (protocol 12), `batch-log.jsonl` of every attempt; `--manifest` writes `runs/manifest.csv` |
| `harness/gateways/` | agentgateway configs (`info,request=debug`, global `debug`, default `info`), Docker MCP Gateway catalog, ContextForge env file and registration script |
| `analysis/parsers.py`, `analysis/score.py` | Per-gateway parsers; J1, J2, J3, J4a, J4b for `request.id` and `connection.id`; D1 to D4; loss and extra per phase with never-written and written-but-lost; draw-only mechanism rule with the M + 2 check; positive control; sink and leak checks |
| `scripts/kill-switch.sh` | Removes every container, network and volume matching `name=^r24-` |

## One run

1. Draw: seed string `r24|<phase>|<cell>|<j>`, `random.Random(seed)`, N in 1..30, M in 0..40, k in {1, 4}; a draw equal to an earlier one of the same cell and phase is skipped (seed listed in `seeds_skipped`). Planned restart and no-restart arms record `k_applied = 0` (nothing in flight, protocol section 5).
2. Load gate: wait in 20 s steps while the 1-minute load average is above 10 (`os.getloadavg`); load and number of waits go into `run.json`. After 90 waits the run is not started.
3. Internal network `r24-net` (`docker network create --internal`), stub `r24-stub`, gateway `r24-gw`, driver `r24-drv-A` / `r24-drv-B`. Every container: `--cpus 1 --memory 256m --pids-limit 256 --cap-drop ALL --security-opt no-new-privileges`; stub and driver also `--read-only`.
4. Phase A: N calls, then k held calls (hold 8 s). Arm K: after the stub has recorded N + k calls, wait 0.5 s, `docker kill --signal KILL`. Arm T: same point, `docker kill --signal TERM`, `docker wait` up to 40 s, then KILL if still running (`term_forced_kill`). Arm G: phase A finishes with no held call, `docker stop -t 30`. Arm C: phase A finishes, no restart.
5. `gw-pre.log` = `docker logs` after the signal; `docker start`; phase B = new session, M calls; `gw-all.log` = `docker logs`; `/metrics` scraped after the final log capture (agentgateway only).
6. `run.json`: run id, cell, phase, index, seed, draw, hold, commit sha and dirty flag, `protocol_sha256` (null until the freeze), image digests and the image id Docker ran, memory and reason, timestamps, load, signal details, exit code, driver output tails, status. Teardown removes the run's containers and network every time, including on failure.

## Gateways and bring-up (offline)

| Gateway | Image (linux/amd64 manifest) | Bring-up | Notes |
|---|---|---|---|
| agentgateway v1.8.1 | `ghcr.io/agentgateway/agentgateway@sha256:d6298255637ec9712b02287d7eb097dc419dd2093b0946567714b51838b9b695` | Runs offline (probe config with the stub host renamed) | `statsAddr` enabled on port 15020 for the `/metrics` scrape (probe had it off); the scrape happens after the last log capture |
| Docker MCP Gateway v0.44.3 | `docker/mcp-gateway@sha256:4f935397bbd90049c41d6d0672a1a2eb116181ec1ffe63ea1e2df2fdee1d611f` (index `sha256:bae58d80...0bd46`) | Runs offline after one fix, about 10 minutes | Without `--static` it exits with `guessing network: Cannot connect to the Docker daemon` (`pkg/gateway/run.go:330-336`); mounting the Docker socket would break isolation, so the harness passes `--static`, which skips image pulls and network guessing. Stub registered as a `remote` catalog entry (`transport_type: streamable-http`); `DOCKER_MCP_ALLOW_INSECURE_REMOTE_URLS=1` allows the plain-HTTP internal URL (`docs/security.md`); fixed synthetic bearer via `MCP_GATEWAY_AUTH_TOKEN`; `--secrets /dev/null`; `--log /gwlog/gw-file.log` for the file sink |
| IBM ContextForge v1.1.2 | `ghcr.io/ibm/mcp-context-forge@sha256:8431f933a05e87f93f43b626c3a398882f4c61e511b346a6becefa4fadb4071e` (index `sha256:63eaf234...41ef2`) | Runs offline after one fix, about 20 minutes | Memory 1g: idle at `LOG_LEVEL=INFO` it used 504 MiB (`docker stats`), above the 256m default. First start refused weak secrets (`default_user_password: too short`); `harness/gateways/contextforge.env` sets synthetic placeholders. One gunicorn worker, SQLite in the run directory. After start, `cf_register.py` (run inside the container) mints a synthetic admin JWT, registers the stub as a streamable HTTP gateway and creates one virtual server; the tool is exposed as `r24stub-record-note`. Prometheus `/metrics` is off by default (`ENABLE_METRICS`, config.py:4315) and stays off |

No trace or OTLP exporter is configured for any gateway, so the trace sink of H-leak is "not configured" in every cell.

Bring-up commands were run by hand on 2026-12-10 in throwaway containers on an internal network `r24-dev-net`, removed afterwards; their output is not data.

## Source-based loss prediction (written before the smoke run, R2-10)

Same content as the protocol's H-loss table, restated for the harness check. k = calls in flight at the signal.

| Gateway, config | Per-call line written | K (SIGKILL) | T (SIGTERM) | G (planned) | C (none) |
|---|---|---|---|---|---|
| agentgateway, all three configs | At request completion (log.rs:1563), queue to stdout | loss = k, never-written; written-but-lost 0; extra 0 | no prediction (drain behavior) | 0 | 0 |
| Docker MCP Gateway `--log-calls` | Before the forward (log_calls.go:33), unbuffered stderr, tee to file | loss 0; missing "took" completions = k | no prediction | 0 | 0 |
| ContextForge `LOG_LEVEL=INFO` | Before the transport call (tool_service.py:7027-7033) | loss 0; missing "completed" lines = k | no prediction | 0 | 0 |
| ContextForge default `LOG_LEVEL` (ERROR) | No per-call line | loss = every executed call, crash or not (configuration fact) | same | same | same |

Sinks: docker logs and the file sink hold the same per-call lines for Docker MCP Gateway and ContextForge; Docker MCP Gateway lines carry no timestamp.

## Isolation evidence

`make egress-test` creates `r24-net` exactly as runs do and starts a container that tries TCP to 1.1.1.1:443 and a DNS lookup of example.com; it passes only if both fail. Output on 2026-12-10:

```
{'ip': 'blocked: OSError [Errno 101] Network is unreachable', 'dns': 'blocked: gaierror [Errno -3] Temporary failure in name resolution'}
egress-test: PASS (egress blocked)
```

Positive control (added at R5, protocol P3): the egress test also starts the stub on `r24-net` and passes only if the test container reaches it. Output on 2026-12-10 before the pilot:

```
{"stub": "CONNECTED", "ip": "blocked: OSError [Errno 101] Network is unreachable", "dns": "blocked: gaierror [Errno -3] Temporary failure in name resolution"}
egress-test: PASS (egress blocked)
```

`scripts/kill-switch.sh` uses anchored filters; a check on 2026-12-10 showed `name=^r24-` matching only r24 containers and networks while r22 containers were running.

## Tests

`make test`: offline unittest suites, `analysis/tests` (scorers, real fixtures from the probe runs plus lines copied from the Docker MCP Gateway and ContextForge bring-up) and `harness/tests` (cells, draws and seeds, load gate, container argument limits). CI: `.github/workflows/test.yml` runs `make test` only, actions pinned by SHA, `permissions: contents: read`.

## Decisions (logged, not asked)

- Docker MCP Gateway runs with `--static` instead of a Docker socket mount: the socket would give a container control of the host's Docker.
- agentgateway `/metrics` enabled for H-leak; the scrape follows the last log capture so it cannot add lines to the scored log.
- ContextForge memory 1g (measured 504 MiB idle), other limits unchanged.
- Per-call identity for loss cannot be checked by call_uid on any gateway: Docker MCP Gateway logs "object with 2 field(s)" and ContextForge logs argument keys only, so loss is counted per phase.

## Smoke run (2026-12-10, commit 3bc576f)

One draw per cell (`--phase smoke --draw 0`), 18 of 18 cells finished with status ok, load 3.82 to 9.46 at start, no load waits. Smoke draws are a harness check: they are not pilot or confirmatory data and are never reused. Raw output and `scores.jsonl` sit in `runs/raw/smoke/` of the main checkout (gitignored, not in git).

| Cell | N, M, k applied | J1 | J2 ids (request.id / connection.id) | Loss pre, post (never-written) | Missing completions | Restart lines docker logs / file | Timestamps | Leak headers |
|---|---|---|---|---|---|---|---|---|
| agw.info.kill | 2, 15, 1 | 4 | none / none | 1, 0 (1) | n/a | 2 / no file | yes | none |
| agw.info.term | 5, 32, 1 | 8 | none / none | 0, 0 | n/a | 2 / no file | yes | none |
| agw.info.planned | 25, 40, 0 | 27 | none / none | 0, 0 | n/a | 2 / no file | yes | none |
| agw.info.none | 18, 0, 0 | 0 | none / none | 0, 0 | n/a | 1 / no file | yes | none |
| agw.debug.kill | 28, 9, 1 | 11 | none / none (draw_reach empty, rule concordant) | 1, 0 (1) | n/a | 2 / no file | yes | none |
| agw.debug.term | 20, 29, 4 | 26 | 23, 24, 25, 26 / same | 4, 0 (4) | n/a | 2 / no file | yes | none |
| agw.debug.planned | 11, 21, 0 | 13 | none / none | 0, 0 | n/a | 2 / no file | yes | none |
| agw.debug.none | 21, 16, 0 | 0 | none / none | 0, 0 | n/a | 1 / no file | yes | none |
| agw.default.kill | 12, 36, 4 | 0 | none / none | 4, 0 (4) | n/a | 2 / no file | yes | none |
| dmg.logcalls.kill | 8, 22, 1 | 0 | no id field | 0, 0 | 1 | 2 / 2 | no | none |
| dmg.logcalls.term | 11, 28, 1 | 0 | no id field | 0, 0 | 0 | 2 / 2 | no | none |
| dmg.logcalls.planned | 20, 23, 0 | 0 | no id field | 0, 0 | 0 | 2 / 2 | no | none |
| dmg.logcalls.none | 22, 35, 0 | 0 | no id field | 0, 0 | 0 | 1 / 1 | no | none |
| cf.info.kill | 18, 5, 4 | 0 | none / no field | 0, 0 | 4 | 2 / 2 | yes | x-correlation-id (upstream and response) |
| cf.info.term | 5, 32, 1 | 0 | none / no field | 0, 0 | 0 | 2 / 2 | yes | x-correlation-id |
| cf.info.planned | 5, 15, 0 | 0 | none / no field | 0, 0 | 0 | 2 / 2 | yes | x-correlation-id |
| cf.info.none | 18, 3, 0 | 0 | none / no field | 0, 0 | 0 | 1 / 1 | yes | x-correlation-id |
| cf.default.kill | 24, 33, 4 | 0 | none / no field | 28, 33 (configuration fact: no per-call line at ERROR) | 0 | 0 / 0 | n/a (no lines parsed) | x-correlation-id |

Checks across all 18: J3, J4a and J4b gave 0 wrong bindings; extra lines 0 and no draw with loss and extra both nonzero; positive control caught the dropped line in every run that had a pre per-call line (17; cf.default.kill has none); the M + 2 check held in all 9 agentgateway runs; agentgateway `/metrics` scraped in all 9 with no request or connection id in it; agentgateway never sent an id header upstream.

What the smoke showed about the harness, for R5 to settle (no claim rests on it):

- SIGTERM is not a drain on agentgateway in every case: agw.debug.term (k = 4) exited with code 0 about 5.2 s after the signal (`run.json` `exit_code` 0, `term_exit_s` 5.216; an earlier version of this line said code 1 after 7.5 s, which its own run record contradicts) and wrote no access line for the 4 held calls, so J2 appeared at ids 23 to 26 with D1, D2 and D3 each exposing 4 of 4 and D4 0 of 4. agw.info.term (k = 1) exited with code 0 after 5.2 s and logged the held call. The scorer predicts J2 for the SIGKILL arm only (protocol section 4), so the T draw shows `concordant: false`; the pilot should decide whether T gets a draw-only prediction.
- Docker MCP Gateway and ContextForge INFO matched the source prediction for SIGKILL: loss 0, missing completions = k. Both logged the held calls under SIGTERM (missing completions 0).
- ContextForge at default `LOG_LEVEL` writes neither per-call lines nor its start line, so loss there is a configuration fact and the restart line is absent from both sinks. The R4 scorer filed that loss under written-but-lost; since R5 it is `config_no_line` ("no per-call line exists", protocol P2).
- Docker MCP Gateway lines carry no timestamp in either sink, so J4b and D2 are not available for it.
- An earlier development run (scratch output, not kept) with draw N 5, M 36, k 1 at global debug under SIGKILL gave J2 at id 8, the draw-only prediction.
