# R11 publishability gate, round 7

Reviewer: `agent:pubgate-r7` (fresh review-board subagent, not used in rounds 1 to 6). Release: `r24-post-restart-id-aliasing`, render v13 (`.engine/releases/r24-post-restart-id-aliasing/v13/`, `shasum -a 256 -c manifest.sha256`: 8 of 8 OK). Repo HEAD e6e7ae5, working tree clean. Date 2026-12-14.

Verdict: **PUBLISHABLE**. Disclosure: **satisfied**.

All eight round-6 fixes that touch the copy and the claims are in place, and the arXiv 2611.23811 credit is accurate. Two records are still wrong and must be fixed before 2026-12-28: `release-checklist.md` still cites render v9 in several rows, and the site go-live branch it describes does not exist yet. Neither changes a claim. The go-live job stops on its own if the branch is missing. They are listed under "Before the publish date" below.

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | `make report` from `git archive HEAD` exits 0 and `diff -r` of `analysis/results` is empty; `uv run --quiet pytest -q` 62 passed; no claim or number changed since round 6. |
| novelty | pass | Narrow and now credited: arXiv 2611.23811 states the crash-and-reuse wrong binding for protocol replies (HTML text re-read today: the counter "is volatile and its value is lost when the client crashes. After rebooting, the client may reuse a requestID for a different request"; fix is a per-boot UUID). What is new is the measurement in MCP gateway access logs on three gateways plus the join controls (`reports/paper.md:35`). |
| method | pass | No finding. Frozen protocol `protocol-v1` (tag now at 3573c43, mapped from 9a3ad50 in `docs/sha-map.csv:26`), by-construction outcomes labelled deterministic (`blog.md:72`, LinkedIn body para 3). |
| claim_fit | pass | `blog.md:76` now reads "arXiv 2611.23811 describes the crash case for protocol replies; this study measures it in MCP gateway logs"; it agrees with the FAQ at `blog.md:126`. Paper credits it at `reports/paper.md:21,31,35` with refs 24 and 25 (`:203-204`). v13 `report.md:40,44` match the blog. |
| reproducibility | pass | Fresh `git archive HEAD` plus `make report`: all result files identical to the repo's `analysis/results`; tests 62 passed; `docs/sha-map.csv` resolves 52 of 53 new SHAs, the one empty row is the dropped plan-only commit and says so (`:6`). |
| ethics_disclosure | pass | GHSA-rrxm-f7vr-v5xj `state: triage`, created 2026-12-14T15:40:20Z, severity low, no update since (`gh api`); `docs/disclosure.md:5,42` names 2026-12-28 and offers more time; `blog.md:114` says so; launchd job `com.efij.research24.golive` is loaded and honours `~/projects/researches/ops/HOLD-r24` (`golive-r24.sh`, first check after start). |
| talk_worthiness | pass | A crash that leaves a killed call's id pointing at another session's access line, shown on a real gateway with a draw-level prediction and joins an investigator can run. Credited as a domain transfer, it remains a solid DFIR talk. |
| concept_rule | pass | Every release copy names the nearest prior statement: `blog.md:72` ("arXiv 2611.23811 describes it for protocol replies"), `blog.md:130` and JSON-LD `:230` ("the crash-and-reuse wrong binding that arXiv 2611.23811 describes"), `linkedin/launch-post.md:15`, `reports/paper.md:21`, v13 `report.md:40`. `docs/novelty-decision.md:143` explains why the engine verdict stays `extension`. |

## Disclosure: satisfied, why

The vendor was told through its own private channel on 2026-12-14, the report names a 14-day window and invites a request for more time, and the id scope is already in the vendor's public docs (website 5fb0070). Publication is held back by a dated job with a working stop (HOLD file checked before anything changes). The owner condition from round 6 stands: read the advisory thread before 2026-12-28 and `touch ~/projects/researches/ops/HOLD-r24` if the maintainers ask for time.

## Round 6 fix list, checked

1. `blog.md:76`: done, wording as asked. Same text in v13 `report.md:44`.
2. `blog.md:72` and v13 `report.md:40`: done (credit placed in the sentence before "We call this").
3. `blog.md:130` and `:230`: done.
4. `linkedin/launch-post.md:15`: done. Header says 1710 characters; I counted 1717 for the body including line breaks and the trailing newline, under the 1900 limit either way. `~/projects/researches/ops/r24-linkedin-final.txt` matches the v13 body with the URL filled.
5. `reports/paper.md`: done at `:21`, `:31`, `:35`; refs 24 and 25 at `:203-204`. The nginx URL loads and says "the restart of nginx resets the connection id".
6. `docs/novelty-decision.md:143`: done; the addendum says the verdict stays `extension` and why.
7. Committed: HEAD e6e7ae5, clean tree; `cmp` of `blog.md` and `linkedin/launch-post.md` against v13: identical.
8. `release-checklist.md`: partly done. G02 (`:10`), G08 (`:16`) and the R17 section (`:86-92`) are current. Still stale: G09 (`:17`) says `linkedin/launch-post.md` is "render v9 `linkedin.md`"; the Release row (`:38`) says "rendered v9 ... not approved"; the Publishability row (`:37`) stops at round 5; owner item 5 (`:67`) quotes the v9 manifest sha. These are records, not published copy, so they do not fail a criterion.

## Before the publish date (author items, not criteria)

1. The site go-live branch does not exist. `git -C ~/projects/efijeremiah-site branch -a` shows `main`, `research-posts` and tags, no `research-24-golive`, yet `release-checklist.md:92` and the site `PUBLISH.md` (uncommitted) say it is prepared. The dry run at 16:51 logged "STOP: site branch research-24-golive missing" (`ops/golive-r24.log`). The job fails closed, so nothing stale ships, but as things stand nothing ships on 2026-12-28 either.
2. The v13 site sync exists only as uncommitted changes in `~/projects/efijeremiah-site-research-posts` (body matches v13 `blog.md` apart from the H1 and JSON-LD the site renders itself; 6 mentions of 2611.23811). The committed `research-posts` (3a7fca5) is render v9 and has no 2611.23811 credit. Build `research-24-golive` from the v13 text, not from 3a7fca5, or the published post would drop the credit this gate depends on.
3. Update the stale `release-checklist.md` rows listed in item 8 to v13 (manifest `ffd549ec...d709`, the value the site `PUBLISH.md` already names) and add rounds 6 and 7 to the Publishability row.
4. The engine release is `rendered`, not approved (`sqlite3 -readonly .engine/engine.db`); the go-live job stops until the owner approves v13. That is the expected owner step.

## Checks run for this round

- `cmp research-24/blog.md v13/blog.md` and `cmp linkedin/launch-post.md v13/linkedin.md`: identical. `shasum -a 256 -c v13/manifest.sha256`: 8 of 8 OK.
- `git archive HEAD | tar -x -C /private/tmp/claude-501/r24-pubgate-r7/src; make -C ... report`: exit 0; `diff -r` against `analysis/results`: no difference.
- `uv run --quiet pytest -q`: 62 passed.
- `gh api .../GHSA-rrxm-f7vr-v5xj`: state triage, created and updated 2026-12-14T15:40:20Z, severity low.
- `launchctl list | grep research24`: `com.efij.research24.golive` loaded; plist fires Month 12 Day 28 10:00, `RunAtLoad` false; script checks `HOLD-r24` and the date before any change. `HOLD-r24` is absent today, as intended.
- arXiv 2611.23811 HTML (v1, 18 Nov 2026, Geng et al.): quotes above; blog, LinkedIn and paper summaries are accurate.
- Git authors in history: only `175655+efij@users.noreply.github.com`; `docs/superpowers` absent from the HEAD tree; no Co-Authored-By line in HEAD.
- Em dash count in `blog.md`, `linkedin/launch-post.md`, `reports/paper.md`, `README.md`, `reports/limitations.md`, `docs/novelty-decision.md`, `release-checklist.md`: 0.

Not checked: the claim ledger row by row (no claim changed since rounds 1 to 5 checked it); the human G02 challenge (still not done, the one on record is an agent); a build of the site post.
