# R11 publishability gate, round 6

Reviewer: `agent:pubgate-r6` (fresh review-board subagent, not used in rounds 1 to 5). Release: `r24-post-restart-id-aliasing`, render v12 (`.engine/releases/r24-post-restart-id-aliasing/v12/`, `shasum -c manifest.sha256`: 8 of 8 OK). Repo HEAD 9dc8a64, with uncommitted changes to `blog.md`, `docs/novelty-decision.md`, `docs/prior-art.csv`, `docs/search-log.md` and an untracked `docs/sha-map.csv`. Date 2026-12-14.

Verdict: **FIXABLE**. Disclosure: **satisfied**.

The research holds. The copy does not yet carry the G02 result through: only one FAQ answer in the blog credits arXiv 2611.23811, while the paper, the engine report, the LinkedIn post and three other blog passages still present the interaction as this study's own addition. That is a copy fix, listed below.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | `make report` from `git archive HEAD` in a scratch dir exits 0 and `diff -r` of `analysis/results` is empty; `uv run --quiet pytest -q` 62 passed; blog numbers 69/72/14, 31 of 69 in 15 of 30, 232 calls match `analysis/results/results.md:17,35,39,40,44`. |
| novelty | pass | Thin and now narrower: G02 found the crash-and-reuse wrong binding for protocol replies (arXiv 2611.23811, confirmed: its "Client reboot" paragraph says a reused requestID lets a delayed reply be mistaken for a reply to the new request). No source measures it in MCP gateway logs, and the loss half on three third-party gateways stands (`docs/search-log.md` pass 6). |
| method | pass | No finding. Frozen protocol, pre-stated predictions, by-construction outcomes labelled as such (`analysis/results/results.md:26-29`). |
| claim_fit | fail | `blog.md:76` "what it adds is the interaction with the orphaned effect" contradicts `blog.md:126` "The crash case is known as well"; `reports/paper.md` and v12 `report.md` never cite 2611.23811; `linkedin/launch-post.md:15` disowns only the id reuse. |
| reproducibility | pass | Fresh `git archive HEAD` plus `make report`: 8 of 8 result files identical (SHA256SUMS identical); tests 62 passed. |
| ethics_disclosure | pass | GHSA-rrxm-f7vr-v5xj exists, `state: triage`, created 2026-12-14T15:40:20Z, severity low (`gh api`); `docs/disclosure.md:5,42` states 2026-12-28 and offers more time; blog `:114` and paper `:170` say so. |
| talk_worthiness | pass | A silent wrong-session binding in a forensic log after a crash, shown on a real gateway with a draw-level prediction, plus fixes an investigator can run. Still a talk with the narrower framing. |
| concept_rule | fail | The concept line "extends the orphaned effect of arXiv 2611.23353 and CWE-694" (`blog.md:72,130,230`, v12 `report.md:40`, `reports/paper.md:21`, `linkedin/launch-post.md:15`) omits the nearest prior statement of the same mechanism, which `docs/novelty-decision.md` G02 addendum itself calls a domain transfer of 2611.23811. |

## Disclosure: satisfied, why

The vendor has been told through its own private channel, the report names a dated window (14 days) and invites a request for more time, the per-process id scope was already in the vendor's public docs (website 5fb0070), and nothing is published before that date; that is coordinated disclosure in place, not pending. Condition the owner must keep: if the maintainers answer before 2026-12-28 asking for time or a wording review, publication moves. I could not find the 2026-12-28 10:00 automation or its HOLD file on this machine (no matching LaunchAgent, crontab or `at` job; `grep` for `HOLD` and `2026-12-28` outside the release copy found nothing in the research or site repos). It may be a cloud scheduled task. Record its location and the HOLD path in `release-checklist.md` so the stop is usable.

## Fix list (all copy and records; no claim or number changes)

1. `blog.md:76` (release section "What do agentgateway's docs say about these ids?"): replace "what it adds is the interaction with the orphaned effect, when a lookup binds the wrong session, and counts of how well ..." with wording that matches the FAQ, for example "the crash case is described for protocol replies in arXiv 2611.23811; this study measures it in MCP gateway logs, when a lookup binds the wrong session, and how well ...". Same edit in v12 `report.md` (same release source).
2. `blog.md:72` and v12 `report.md:40`: after "What neither source states is the interaction", or in the "We call this" sentence, name 2611.23811 as the nearest prior statement, for example "We call this orphaned-call id rebinding: the crash-and-reuse wrong binding that arXiv 2611.23811 describes for protocol replies, here in gateway access logs; it extends the orphaned effect of arXiv 2611.23353 and CWE-694."
3. `blog.md:130` and its JSON-LD copy at `blog.md:230` (FAQ "What is orphaned-call id rebinding?"): add the same one-clause credit.
4. `linkedin/launch-post.md:15`: "The id reuse is not mine" credits only the reuse. Add one clause, for example "and the crash case is in arXiv 2611.23811 for protocol replies". Recount the body length in the header (limit 1900).
5. `reports/paper.md`: cite 2611.23811 in section 1 (`:21`, after "We call this ...") and in section 2.1 (`:31`, the "Outside the MCP domain" list), and the nginx 2015 mailing-list report beside it; change `:35` so the closing sentence of 2.1 names pass 6 and the G02 challenge, not only pass 5 and MCPJam. Add the row to `reports/claim-ledger.csv` or `docs/06-references.md` if the references list is kept there.
6. `docs/novelty-decision.md`: the table verdict "extension" (`:135`) and the addendum "domain transfer" (`:143`) should agree in one line, or the addendum should say the engine verdict stays "extension" and why.
7. Commit the working tree. HEAD 9dc8a64 still holds the pre-v12 `blog.md`, and the G02 records (`docs/novelty-decision.md`, `docs/prior-art.csv`, `docs/search-log.md`, `docs/sha-map.csv`) exist only uncommitted. Re-render, copy `blog.md` and `linkedin.md` byte for byte, then commit.
8. `release-checklist.md` is stale: G02 says "human challenge BLOCKED", G03 says `docs/disclosure.md` "(draft, not sent)", G08/G09 and the Release row cite render v9, and owner item 1 still says to send the report. Update to the final render, the sent report, the G02 agent challenge, and the publication job plus HOLD path.

## Checks run for this round

- `cmp research-24/blog.md v12/blog.md`: identical. `cmp linkedin/launch-post.md v12/linkedin.md`: identical. `shasum -a 256 -c v12/manifest.sha256`: 8 of 8 OK. `reports/paper.md` differs from v12 `report.md` by design (engine render vs repo paper).
- `git -C research-24 archive HEAD | tar -x -C /private/tmp/claude-501/r24-pubgate-r6/src; make -C ... report`: exit 0; `diff -r` against `analysis/results`: no difference.
- `uv run --quiet pytest -q`: 62 passed.
- `gh api repos/agentgateway/agentgateway/security-advisories/GHSA-rrxm-f7vr-v5xj`: state triage, created 2026-12-14T15:40:20Z, severity low, no update since.
- arXiv 2611.23811: title "Stephen: Verifying Sequencer-Aided Coordination Systems with Cross-View Prophecy"; the HTML text says the client's requestID counter "is volatile and its value is lost when the client crashes. After rebooting, the client may reuse a requestID for a different request. If a reply to the earlier request is delayed ..., the client mistakes it for a reply to the new" one. The FAQ summary at `blog.md:126` is accurate.
- Em dash count in `blog.md`, `linkedin/launch-post.md`, `reports/paper.md`, `README.md`: 0.

Not checked: the human G02 challenge (still not done; the G02 challenge on record was an agent), the site branch render, the claim ledger row by row (rounds 1 to 5 did that and no claim changed since).

After fixes 1 to 8, with no change to claims, the next round should be able to record PUBLISHABLE.
