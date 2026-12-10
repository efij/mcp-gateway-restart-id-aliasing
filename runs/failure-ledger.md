# Failure ledger

Every failed run, failed bring-up and excluded draw, in order. Failed runs stay listed (intention to test).

| Date | Stage | Cell or gateway | Run id | What failed | Resolution |
|---|---|---|---|---|---|
| 2026-12-10 | R4 bring-up | Docker MCP Gateway v0.44.3 | none (manual) | Exit at start: `guessing network: Cannot connect to the Docker daemon` | `--static` (no socket mount); runs offline |
| 2026-12-10 | R4 bring-up | ContextForge v1.1.2 | none (manual) | Exit at start: `SecurityConfigurationError: default_user_password: too short` | Synthetic placeholder secrets in `harness/gateways/contextforge.env`; runs offline |
