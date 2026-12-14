# 03. Results

Every number below comes from `make report` (outputs in `analysis/results/`, hashes in `analysis/results/SHA256SUMS`). The report scores the 190 confirmatory draws from `runs/confirm-inputs.tar.gz` with the frozen scorers (`analysis/score.py`, `analysis/summary.py`, unchanged since the freeze) and adds intervals and figures in `analysis/report.py`. Run record: `docs/confirmatory.md`. Deviations: `analysis/discrepancy-log.md`. Reproduction: `analysis/reproduction.md`.

## Decisions against the registered directions (protocol section 2)

| Item | Registered direction | Result | Decision |
|---|---|---|---|
| H-info (`info,request=debug`, SIGKILL, 30 draws) | J2 = 0 in every draw; J1-access = min(N, M) + 2 per draw | J2 = 0 in 30 of 30 draws for `request.id` and for `connection.id` (observed: no line at this level carried the killed call's id in any draw, `scores.jsonl` `rule.log_inflight_ids` empty in 30 of 30; given that, J2 = 0 follows from the join's definition); J1-access = min(N, M) + 2 in 30 of 30; 437 J1-access lines in total | As registered |
| H-alias (global `debug`, SIGKILL, 30 draws) | Observed J2 ids equal the draw-only prediction in every draw | 30 of 30 draws concordant; mismatch 0 of 30 (deterministic given the code: it confirms the code path, not a rate; no interval reported). At global debug: 31 J2 ids observed, 31 predicted, over 69 in-flight calls, in 15 of 30 draws (set by the draw distribution; not a rate). `connection.id` J2 equals `request.id` J2 in 30 of 30 | As registered |
| H-disamb (31 wrong bindings at global debug, docker logs) | D1, D2, D3 available and contradicting in every binding; D4 contradicts none | D1, D2, D3: available 31 of 31, contradict 31 of 31, each by construction once its fields are logged (D1: a wrong binding is one to another session; D3: the bound line is post-restart, so the startup line lies between; D2: while the bound line's duration is shorter than the time since the restart, its start falls after the restart line). D4: available 31 of 31, contradicts 0 of 31 (by construction: the bound line is post-restart) | As registered |
| H-loss, agentgateway SIGKILL (3 configs, 65 draws) | loss = k, all never-written; extra 0 | 69 of 69 (debug), 72 of 72 (`info,request=debug`), 14 of 14 (default `info`) in-flight calls have no access line; all never-written; written-but-lost 0; extra 0 | As registered |
| H-loss, agentgateway SIGTERM (10 draws) | loss between 0 and k per draw, two-sided (P1) | 25 of 25 held calls with no access line (14 of 14 at `info,request=debug`, 11 of 11 at debug); extra 0 | Inside the registered range, at its upper end. In the pilot 8 of 12 had none under T; source fixes no order (P1), so the count is reported, not explained |
| H-loss, Docker MCP Gateway (45 draws) | loss 0; missing "took" lines = k under SIGKILL; extra 0 | loss 0 and extra 0 in every draw; missing completions 54 of 54 in-flight calls (K) and 10 of 17 (T) | As registered |
| H-loss, ContextForge `LOG_LEVEL=INFO` (45 draws) | loss 0; missing "completed" lines = k under SIGKILL; extra 0 | loss 0 and extra 0 in every draw; missing completions 84 of 84 (K) and 0 of 14 (T: every held call completed) | As registered |
| H-loss, ContextForge default `LOG_LEVEL` (5 draws) | No per-call line for any call: a configuration fact | 232 calls the stub recorded, 0 per-call lines (`config_no_line`), crash or not | As registered; reported apart from crash loss |
| Planned restart and no-restart controls (40 draws) | loss 0, extra 0; planned: J1 > 0, J2 = 0; no restart: J1 = 0, J2 = 0 | loss 0 and extra 0 in all 40; agentgateway planned restart J1-access 63 (debug) and 68 (`info,request=debug`), J2 0; no restart J1 0, J2 0 | As registered |
| J3, J4a, J4b (registered for every agentgateway cell) | 0 wrong bindings | 0 in every cell; informative only in the 18 draws with id-only wrong bindings (40 bindings: 31 at global debug K in 15 draws, 9 at global debug T in 3 draws); J3 and J4a are zero by construction (a join keyed on session cannot return another session's line; AR-12 for J4a) | As registered (source facts, not tests) |
| H-leak | `request.id` absent from upstream headers; other sinks: no prediction | agentgateway: no id header upstream or in responses in 95 of 95 draws; `/metrics` scraped in 95, an id in 0. ContextForge sends `x-correlation-id` upstream and back to the client (uuid, not a counter). Docker MCP Gateway: none. Trace sink: not configured for any gateway | As registered for upstream headers |
| H-sinks | agentgateway restart line and timestamps in docker logs and a file sink; Docker MCP Gateway lines carry no timestamp | agentgateway docker logs: restart lines as the arm predicts and timestamps in 95 of 95; **file sink not measured** (no agentgateway draw had one; discrepancy log). Docker MCP Gateway: restart lines in both sinks, timestamps in 0 of 45. ContextForge INFO: restart lines and timestamps in both sinks, 45 of 45; default level: no start line | Docker logs half as registered; file half not measured |
| SIGTERM at global debug (5 draws, descriptive) | none (P1) | 9 J2 ids in 3 of 5 draws, equal to `draw_reach` in 5 of 5 draws | Descriptive only |

The expected negative in the stop rule ("global debug gives J2 = 0 wherever the rule predicts it") did not occur, so the rebinding half is not a null result. The claim stays narrowed as in protocol section 1: agentgateway's docs at website 8d21a74, read in R1 on 2026-12-10, did not point investigators at `request.id`, so the result is a property of the field under a log configuration that prints it, not a failure of documented practice. The same day, website commits 3160e47 and 5fb0070 documented that both ids restart at 1 and are unique only within one proxy process [R24-C16]; that agrees with the result, which adds the measured conditions of the wrong binding and the per-check counts. The loss half is a replication of the orphaned-effect result of arXiv 2611.23353 on three gateways.

## Time to reissue (derived, protocol section 4)

For 31 of 31 bindings the bound access line is the i-th post-restart request by start time, where i is the in-flight id, as the counter rule says. In these draws the bound line started 1.9 to 4.0 s after the restart line (median 2.5 s), at the harness's request rate. Any statement about a longer-running gateway is derived from the rule (reissue after i post-restart requests), not measured.

## Sensitivity (not pre-registered; reported next to the frozen result)

| Variation | Result |
|---|---|
| τ = 0.5 s and 2 s instead of 1 s (J4b and D2) | J4b wrong bindings 0 at both; D2 available and contradicting 31 of 31 at both (its restart half does not use τ) |
| Only draws that started with no load-gate wait | global debug concordance 27 of 27; lost of in flight: 67 of 67 (`info,request=debug` K) and 63 of 63 (debug K), 0 of 49 (Docker MCP Gateway K), 0 of 74 (ContextForge K) |
| k = 1 vs k = 4 (plan H5, descriptive) | global debug J2 ids: 9 in 17 draws at k = 1, 22 in 13 draws at k = 4; agentgateway K loss equals k at both values; missing completions equal k in every Docker MCP Gateway and ContextForge K draw |

## Figures

- `analysis/results/fig-concordance.svg`: every in-flight call at global debug, id against post-restart requests. Bound calls sit on or above the line y = x; no bound call sits below it and no unbound call on or above it.
- `analysis/results/fig-loss.svg`: in-flight calls with no per-call line, per gateway, log config and signal.

Both are drawn by `analysis/report.py` from `analysis/results/scores.jsonl` in the dataviz reference palette (blue and orange slots, checked with its validator for colour-vision separation in light and dark mode; orange sits at 2.88:1 on white, so every mark also carries a text label or a filled-vs-ring shape) with per-mark tooltips. Tables with the same numbers: `analysis/results/results.md`.

Next in reading order: [04-controls.md](04-controls.md) and [05-decision-matrix.md](05-decision-matrix.md); back to the [README](../README.md).
