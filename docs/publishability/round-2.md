# R11 publishability gate, round 2

Reviewer: `agent:pubgate-r2` (fresh review-board subagent, not used in round 1). Release: `r24-post-restart-id-aliasing` (render v3, manifest `49ef0143...`, repo main 5499859). Verdict: **FIXABLE**. Disclosure: pending (agentgateway notice drafted, not sent). Fix plan for round 1: `docs/superpowers/plans/2026-12-14-publishability-fix-r1.md`.

This file records the round-2 findings as the owner session relayed them on 2026-12-14; the reviewer's own transcript is not in the repo. A criterion marked pass below means the relayed findings name no defect under it.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | No finding against the measurements or attribution. |
| novelty | fail | "Post-restart id aliasing" as defined is a CWE-694 instance that agentgateway's own docs state (`docs/evidence/agw-website-5fb0070-attribute-reference.md:62-63`), so the domain already has the parent applied. The extension that remains is the interaction with the orphaned effect of arXiv 2611.23353. |
| method | fail | D1 31 of 31 and J3 0 hold by construction (a wrong binding is defined as one to a different session) but were reported as results; Wilson intervals are printed on deterministic outcomes (`reports/paper.md:85-108`). |
| claim_fit | fail | `blog.md:43` "both happened" has no antecedent; `blog.md:122` multi-replica sentence was never tested; README:54 "Independent reproduction" and LinkedIn "Reproduced offline" describe a rerun of the same code on the same bundle. |
| reproducibility | pass | No finding against `make report` or the bundle; the wording of the rerun is handled under claim_fit. |
| ethics_disclosure | fail | Disclosure drafted, not sent (owner-only). |
| talk_worthiness | pass | No finding. |
| concept_rule | fail | `blog.md:130` and its JSON-LD copy are garbled ("(CWE-694), The parents ... cover.."); the concept must be redefined around the interaction and the copy must say "extends". |

Fix plan: `docs/superpowers/plans/2026-12-14-publishability-fix-r2.md`.
