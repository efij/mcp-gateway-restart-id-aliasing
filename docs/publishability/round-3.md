# R11 publishability gate, round 3

Reviewer: `agent:pubgate-r3` (fresh review-board subagent, not used in rounds 1 or 2). Release: `r24-post-restart-id-aliasing` (render v4, manifest `99724a13...`, repo main c7cc3f7). Verdict: **FIXABLE**. Disclosure: pending (agentgateway notice drafted, not sent). Fix plan for round 2: `docs/superpowers/plans/2026-12-14-publishability-fix-r2.md`.

This file records the round-3 findings as the owner session relayed them on 2026-12-14; the reviewer's own transcript is not in the repo.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | An independent parser reproduced 69/31/15/30 and 9/3/40/18; the source citations were confirmed at agentgateway b22a72a0. |
| novelty | pass | A narrow, honestly credited extension (orphaned effect of arXiv 2611.23353 and CWE-694). |
| method | fail | D3, and D2 where it applies, hold by construction but are labelled measured; `analysis/results/results.md` still prints Wilson intervals. |
| claim_fit | fail | The old name is still used publicly (diagrams and the release slug); the OG and LinkedIn images carry no by-construction labels; `blog.md:93` and `linkedin/launch-post.md:15` need fixes. |
| reproducibility | pass | `git archive` followed by `make report` gives identical output. |
| ethics_disclosure | fail | The disclosure has not been sent (owner-only). |
| talk_worthiness | pass | Fits a DFIR or Blue Team village. |
| concept_rule | pass | No finding. |

Fix plan: `docs/superpowers/plans/2026-12-14-publishability-fix-r3.md`.
