# Harness (R4)

Status: built 2026-12-10 on branch `r4-harness`. Grown from `exploration/probe-2026-12-10/` (stub, driver and configs reused, shell orchestrator replaced by `harness/run.py`). Definitions live in `docs/protocol.md`; this file records how the harness implements them, the bring-up of each gateway, and the smoke check.

## Layout

| Path | Role |
|---|---|
| `harness/stub_mcp.py` | Inert MCP server. One tool, `record_note`, appends an fsynced oracle line per executed call to `stub.jsonl` (synthetic `call_uid`), can hold a call for `delay_s`; every upstream request's method and headers go to `stub-requests.jsonl` |
| `harness/driver.py` | MCP client. One session, N sequential calls, then k concurrent held calls; one line per call in `driver.jsonl` with response headers |
| `harness/run.py` | Orchestrator: `--cell <gateway.log.arm> --draw <index> --phase smoke\|pilot\|confirm`; `--list`; `--egress-test` |
| `harness/cells.json` | Gateways (image digests, URLs, log configs, arms per log config). 18 cells, protocol section 6 |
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

No positive control for the egress test was run (it would need a container that reaches the internet). `scripts/kill-switch.sh` uses anchored filters; a check on 2026-12-10 showed `name=^r24-` matching only r24 containers and networks while r22 containers were running.

## Tests

`make test`: offline unittest suites, `analysis/tests` (scorers, real fixtures from the probe runs plus lines copied from the Docker MCP Gateway and ContextForge bring-up) and `harness/tests` (cells, draws and seeds, load gate, container argument limits). CI: `.github/workflows/test.yml` runs `make test` only, actions pinned by SHA, `permissions: contents: read`.

## Decisions (logged, not asked)

- Docker MCP Gateway runs with `--static` instead of a Docker socket mount: the socket would give a container control of the host's Docker.
- agentgateway `/metrics` enabled for H-leak; the scrape follows the last log capture so it cannot add lines to the scored log.
- ContextForge memory 1g (measured 504 MiB idle), other limits unchanged.
- Per-call identity for loss cannot be checked by call_uid on any gateway: Docker MCP Gateway logs "object with 2 field(s)" and ContextForge logs argument keys only, so loss is counted per phase.

## Smoke run

(filled after `make smoke`)
