# R11 publishability gate, round 9

Reviewer: `agent:pubgate-r9` (fresh review-board subagent, not used in rounds 1 to 8). Release: `r24-post-restart-id-aliasing`, render v15 (`.engine/releases/r24-post-restart-id-aliasing/v15/`, `shasum -a 256 -c manifest.sha256`: 8 of 8 OK, manifest sha256 starts 9a9eed8609bc). Repo HEAD 9ca9b5f. Date 2026-12-16.

Verdict: **PUBLISHABLE**. Disclosure: **satisfied**.

The round-8 must-fix is done. v15 carries no correction notice in the blog, the report or the LinkedIn post, and the fix sits in the engine where the notice came from, with a test. Against the approved v13, v15 differs only in the publish date and one added FAQ sentence, and that sentence matches the advisory thread. Nothing else changed, so for unchanged content I rely on rounds 7 and 8.

## What was fixed since round 8

Research-engine commit 38c486a ("Render corrections only after a channel published the release") changes `engine/editorial.py` `_context`: it looks up the first `channel.set` event with status `published` for the report and keeps only corrections opened at or after that time. With no published channel, no correction renders. The correction stays recorded in the database (`corr-r24-post-restart-id-aliasing-1`, opened 2026-12-16T12:52:27Z, from version 13, still open). Because it was opened before any publication, it also stays hidden after the first channel goes live, which is right: there was never a public version for it to correct.

The commit adds `test_revision_before_publication_renders_no_correction` (approve, revise, re-render: correction row exists, no "orrection" in blog, report or LinkedIn copy) and updates the existing reopen test to publish a channel first. `uv run --quiet pytest -q` in research-engine: 227 passed. Engine working tree clean.

## v15 against v13 and v14

`diff -r v14 v15`: removes "What changed since the first version?" from `blog.md` (v14 lines 110 to 113), the "Corrections" section from `report.md` (v14 lines 132 to 135) and the "Correction (2026-12-16)" first line from `linkedin.md`. LinkedIn body length drops from 1815 to 1710 of 1900. Nothing else differs.

`diff -r v13 v15`: only `blog.md` and `report.md` change.

1. Date 2026-12-28 to 2026-12-16 in front matter `blog.md:5`, JSON-LD `blog.md:145-146` and the byline `report.md:3`.
2. FAQ answer `blog.md:114` and its JSON-LD copy `blog.md:198` add: "They closed it the same day as not a vulnerability, and we published on 2026-12-16."

`linkedin.md` and the whole bundle (`claims.csv`, `evidence.csv`, `controls.md`, `data-dictionary.md`, `README.md`) are byte-identical to v13. No claim, number or scope changed. `grep -c` for the em dash character in v15 `blog.md`, `linkedin.md`, `report.md`: 0 each. `grep -i "correction|first version"` in the three files: no hits.

## The FAQ sentence against the advisory thread

`gh api repos/agentgateway/agentgateway/security-advisories/GHSA-rrxm-f7vr-v5xj`: created 2026-12-14T15:40:20Z, `state: closed`, `closed_at` 2026-12-14T16:54:15Z, `published_at` null, severity low. Comments: howardjohn at 2026-12-14T16:54:15Z, "Not a CVE. Its not documented as a unique ID. Its not even logged by default! Are you really planning to publish a writeup for this lol?"; efij at 2026-12-16T12:51:03Z, a heads-up that the write-up goes out today instead of 2026-12-28, citing website 5fb0070 and offering to add a statement from the team.

"Closed it the same day" is exact: the close and the reply share one timestamp, 74 minutes after the report. "As not a vulnerability" paraphrases "Not a CVE" on a closed, unpublished advisory, which is fair. The maintainer's two reasons are in the post already: `blog.md:76` says the docs did not mention the access-log request.id, and `blog.md:72` says the case needs global debug, not the default level. "We published on 2026-12-16" is true once the post goes out today. Round 8's optional suggestion to quote the maintainer was not taken. That is acceptable and not a must-fix.

## Criteria

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | Bundle byte-identical to v13 (`cmp` and `diff -r`); copy differs only in date and one FAQ sentence. Round 7 ran `make report` from `git archive` and the research tests; I rely on it for unchanged content. |
| novelty | pass | Unchanged since round 7. arXiv 2611.23811 credit at `blog.md:72`, `:76`, `:130` and JSON-LD `:230`. |
| method | pass | Unchanged since round 7. `blog.md` still says "30 of 30 draws, an outcome that is deterministic given the code, not a rate." |
| claim_fit | pass | The round-8 failure is gone: no correction section, Corrections entry or "Correction" opener in v15 (`diff -r v14 v15`, `grep` no hits). The added FAQ sentence matches the advisory record (closed 2026-12-14T16:54:15Z, "Not a CVE"). |
| reproducibility | pass | `shasum -a 256 -c manifest.sha256` in v15: 8 of 8 OK. Bundle identical to v13, which round 7 reproduced byte for byte. Engine fix covered by a new test; 227 engine tests pass. |
| ethics_disclosure | pass | Maintainer closed the report 74 minutes after it was sent and asked for no time; reporter gave a heads-up in the private thread on 2026-12-16 and offered space for a statement; id scope public in vendor docs (website 5fb0070); no attacker capability or crash technique published. Same position as round 8. |
| talk_worthiness | pass | Content unchanged since round 7, and the LinkedIn post again opens with its own hook instead of a false correction line. |
| concept_rule | pass | Unchanged since round 7; nearest prior statement still named at `blog.md:72`, `:130` and in the LinkedIn body. |

## Before anything is published

These are owner and ops steps, not review findings.

1. The owner approves v15 (release status is `rendered`, approved_version 13; v15 has no approval).
2. `research-24/blog.md` and `linkedin/launch-post.md` are synced to v15. `research-24/blog.md` still equals v13 (`cmp`).
3. `ops/golive-r24.sh` needs `FORCE=1` before 2026-12-28 (the date guard near line 36), and the site branch must carry the v15 text.
4. If the maintainers send a statement, add it to the post with a dated note.

## Checks run for this round

- `diff -r v13 v15`, `diff -r v14 v15`, `shasum -a 256 -c manifest.sha256` in v15: summarized above; 8 of 8 OK.
- `git -C research-engine show 38c486a`, `git log`, `git status`: commit as described, tree clean.
- `uv run --quiet pytest -q` in research-engine: 227 passed.
- `gh api .../GHSA-rrxm-f7vr-v5xj` and `.../comments`: state, timestamps and both comments quoted above.
- `sqlite3 .engine/engine.db` (select only): release `rendered`, approved_version 13; renders 13 (approved by human:efij), 14 and 15 (unapproved); channels `-1` scheduled, `-2` draft, none published; one open correction from version 13.
- `curl -sL` on the planned post URL: redirects to `https://efijeremiah.com/research/`, so the post is not live.
- `grep` for the em dash character and for "correction" in v15 copy: none.

Not checked: the research `make report` and tests were not rerun (no claim, bundle or research code changed since round 7); the site repo was not read or touched.
