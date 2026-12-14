# R11 publishability gate, round 1

Reviewer: `agent:pubgate-r1` (fresh review-board subagent). Release: `r24-post-restart-id-aliasing` (render v2, manifest `d9fc8621...`). Verdict: **FIXABLE**. Disclosure: pending (agentgateway notice drafted, not sent).

This file records the round-1 findings as the owner session relayed them on 2026-12-14; the reviewer's own transcript is not in the repo. A criterion marked pass below means the relayed findings name no defect under it, not that the reviewer wrote a pass line for it.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | No finding against the measurements or attribution. |
| novelty | fail | MCPJam inspector PR #3633 (per-process nonce on MCP log event ids, merged 2026-08-02) was missing from prior art. |
| method | fail | Deterministic framing: the 30 of 30 concordance was presented without saying it is deterministic given the code and the harness-held calls. |
| claim_fit | fail | LinkedIn overclaims ("kept no line", ContextForge logging every call without the `LOG_LEVEL=INFO` scope). |
| reproducibility | fail | `reports/claim-ledger.csv` status column disagreed with `release-checklist.md` and the engine. |
| ethics_disclosure | fail | `docs/disclosure.md` cited a source path that does not exist at b22a72a0 (`crates/agentgateway/src/telemetry.rs`); disclosure not sent. |
| talk_worthiness | pass | No finding. |
| concept_rule | pass | No finding. |

Fix plan: `docs/superpowers/plans/2026-12-14-publishability-fix-r1.md`, implemented in commits 22c58b5 to 5499859 (render v3, manifest `49ef0143...`).
