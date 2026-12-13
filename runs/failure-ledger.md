# Failure ledger

Every failed run, failed bring-up and excluded draw, in order. Failed runs stay listed (intention to test).

| Date | Stage | Cell or gateway | Run id | What failed | Resolution |
|---|---|---|---|---|---|
| 2026-12-10 | R4 bring-up | Docker MCP Gateway v0.44.3 | none (manual) | Exit at start: `guessing network: Cannot connect to the Docker daemon` | `--static` (no socket mount); runs offline |
| 2026-12-10 | R4 bring-up | ContextForge v1.1.2 | none (manual) | Exit at start: `SecurityConfigurationError: default_user_password: too short` | Synthetic placeholder secrets in `harness/gateways/contextforge.env`; runs offline |
| 2026-12-10 | R5 pilot | dmg.logcalls.term | dmg.logcalls.term-pilot2-20261210T090638Z | `RuntimeError: held calls never reached the stub`: Docker MCP Gateway started before the stub listened (host load near 9 to 10) and logged `connection refused` to `r24-stub:8000`, so no call reached the stub | Harness fix 962d8cd (`wait_stub`, test `test_wait_stub_polls_until_ready_then_gives_up`); draw replaced by index 3; cell pilot rerun on new pilot seeds, indices 4 to 6, all valid |
| 2026-12-10 | R6 confirmatory | all 18 cells | none | No failed or excluded draw: 190 attempts, 190 valid (`runs/confirm-batch-log.jsonl`, `runs/manifest.csv`) | Nothing to resolve. Gap logged instead: no agentgateway file sink (`analysis/discrepancy-log.md`) |
