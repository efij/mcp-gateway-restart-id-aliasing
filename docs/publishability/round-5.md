# R11 publishability gate, round 5

Reviewer: `agent:pubgate-r5` (fresh review-board subagent, not used in rounds 1 to 4). Release: `r24-post-restart-id-aliasing` (render v7, manifest `09c71d0b...`, repo main edae8d3). Verdict: **blocked-on-owner**. Disclosure: pending (agentgateway notice drafted, not sent). Fix plan implemented before this round: `docs/superpowers/plans/2026-12-14-publishability-fix-r4.md`.

This file records the round-5 findings as the owner session relayed them on 2026-12-14; the reviewer's own transcript is not in the repo. Round 5 is the engine cap (`publishability.MAX_ROUNDS = 5`), so the next verdict after the owner items is PUBLISHABLE or nothing.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | An independent parser reproduced 69/69, 31 in 15 of 30 draws, 72/72 with 0, and 25 with 9 in 3. Citations confirmed at agentgateway b22a72a0. |
| novelty | pass | Thin: id reuse across a restart and its fix predate the study; the contribution is the interaction with the orphaned effect and the counts. |
| method | pass | No finding. |
| claim_fit | pass | Three copy nits, listed below. None changes a ledger claim. |
| reproducibility | pass | 9 of 9 files `cmp`-identical. |
| ethics_disclosure | fail (owner) | The disclosure in `docs/disclosure.md` has not been sent (owner-only). |
| talk_worthiness | pass | No finding. |
| concept_rule | pass | No finding. |

## claim_fit nits

1. `blog.md:126`, its JSON-LD copy at `:222`, and `blog.md:76` say the study adds "the joins that prevent it" (or "which joins and checks catch it"). `reports/paper.md:43` credits the session-plus-id join to arXiv 2612.04590. The copy should say the study counts how well that join and a restart-aware join prevent the wrong binding.
2. `blog.md:43`: "Under SIGKILL it had ..." and "Its request ids ..." should name agentgateway.
3. `linkedin/launch-post.md:13`: "cannot bind across sessions by construction" should read "cannot bind across sessions or restarts by construction", as the blog FAQ does.

All three are release copy (engine release spec: `direct_answer`, a section body, a FAQ answer and the LinkedIn body), fixed at the release source and re-rendered as v8; v9 then shortened the release description to 159 characters for the efijeremiah.com schema (`release-checklist.md`, R16).

## Owner items left

Send the disclosure; settle the wait window; run the G02 human challenge; `engine approve` at the final render sha. See `release-checklist.md`.
