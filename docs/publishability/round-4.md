# R11 publishability gate, round 4

Reviewer: `agent:pubgate-r4` (fresh review-board subagent, not used in rounds 1 to 3). Release: `r24-post-restart-id-aliasing` (render v5, manifest `0ed872b5...`, repo main bf0fc55). Verdict: **FIXABLE**. Disclosure: pending (agentgateway notice drafted, not sent). Fix plan implemented before this round: `docs/superpowers/plans/2026-12-14-publishability-fix-r3.md`.

This file records the round-4 findings as the owner session relayed them on 2026-12-14; the reviewer's own transcript is not in the repo.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | An independent parser reproduced 69/69, 31 J2 ids in 15 of 30 draws, 72/72, 9 in 3 draws and 25/25; the citations were confirmed. |
| novelty | pass | No finding. |
| method | pass | Minor: the `analysis/results/results.md` table is unlabelled. |
| claim_fit | fail | See the items below. |
| reproducibility | pass | 9 of 9 files `cmp`-identical. |
| ethics_disclosure | fail (owner) | The disclosure has not been sent (owner-only). |
| talk_worthiness | pass | No finding. |
| concept_rule | pass | No finding. |

## claim_fit items

1. `reports/talk-abstract.md:15` says only the "session check and timestamp order hold by construction". D2 and D3 also hold by construction, each under its own condition.
2. `blog.md`: J2 and J1-access are used without a definition, and readers are DFIR practitioners, not readers of the paper; N and M in `min(N, M) + 2` are undefined; internal "R1/R2" labels appear at lines 50, 64 and 107; the definition box at line 45 is machine-template prose ("Builds on ... Nearest existing term: ... Extends: ...") with a doubled "(arXiv 2611.23353) (https://...)".
3. `analysis/results/fig-loss.svg`: the title "agentgateway loses every in-flight call" is wrong. The calls ran; only their log lines are missing.
4. `README.md:62` says 59 tests (60 run). `analysis/results/results.md:12` heading "H-alias" uses the old name, and the D rows are not labelled as by construction.
5. The title and the social images lead with the half that was already known (ids restart with the process) instead of the new part: an orphaned call's id rebinds to another session's line.

Fix plan: `docs/superpowers/plans/2026-12-14-publishability-fix-r4.md`.
