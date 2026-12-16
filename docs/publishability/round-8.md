# R11 publishability gate, round 8

Reviewer: `agent:pubgate-r8` (fresh review-board subagent, not used in rounds 1 to 7). Release: `r24-post-restart-id-aliasing`, render v14 (`.engine/releases/r24-post-restart-id-aliasing/v14/`, `shasum -a 256 -c manifest.sha256`: 8 of 8 OK). Repo HEAD 9ca9b5f. Date 2026-12-16.

Verdict: **FIXABLE**. Disclosure: **satisfied**.

Publishing today, 12 days before the date in the private report, is acceptable: the maintainers closed the report 74 minutes after it was sent, asked for no time, and the id scope is in their public docs. The date change and the new FAQ sentence are fine. What fails is the correction notice the engine added. v13 was approved but never published (no channel is `published`, the post URL returns 404), yet v14 tells readers there was a "first version" and opens the LinkedIn post with "Correction". That notice is false for a first publication and says nothing a reader can use. It must go before anything ships.

## What changed between v13 and v14

`diff -r v13 v14` touches only `blog.md`, `linkedin.md`, `report.md` and the manifest. The bundle (`claims.csv`, `evidence.csv`, `controls.md`, `data-dictionary.md`, `README.md`) is byte-identical. No claim, number or scope changed.

1. Date 2026-12-28 to 2026-12-16: front matter `blog.md:5`, JSON-LD `datePublished`/`dateModified` `blog.md:149-150`, byline `report.md:3`.
2. FAQ answer `blog.md:118` and JSON-LD `blog.md:202`: adds "They closed it the same day as not a vulnerability, and we published on 2026-12-16."
3. New section `blog.md:110-112` "What changed since the first version?" with "2026-12-16: release record revised after approval. This text replaces version 13 (manifest sha256 ffd549ec...d709)." Same line under "Corrections" in `report.md:132-135`.
4. `linkedin.md:7`: the post body now starts "Correction (2026-12-16): release record revised after approval. Corrected in the write-up linked below." Body length 1815 of 1900.

## The FAQ sentence against the advisory thread

`gh api repos/agentgateway/agentgateway/security-advisories/GHSA-rrxm-f7vr-v5xj`: created 2026-12-14T15:40:20Z, `state: closed`, `closed_at` 2026-12-14T16:54:15Z, `published_at` null, severity low. Comments: howardjohn, 2026-12-14T16:54:15Z, "Not a CVE. Its not documented as a unique ID. Its not even logged by default! Are you really planning to publish a writeup for this lol?"; efij, 2026-12-16T12:51:03Z, a heads-up that the write-up goes out today instead of 2026-12-28, pointing to website 5fb0070 and offering to include a statement from the team.

"Closed it the same day" is exact. "As not a vulnerability" is a fair reading of a rejected advisory whose only reply is "Not a CVE", but it is a paraphrase. The maintainer's two reasons are already stated in the post: `blog.md:64` and `:76` say the docs did not call the id unique and that the default info level does not print it, and `blog.md:72` says the case "needs a log level that prints the killed call's id before it completes: global debug, not the default." So the sentence is accurate and the vendor's view is not hidden. Since a re-render is needed anyway, I suggest quoting the maintainer's own words (item 2 below).

## Is publishing 12 days early ethical?

Yes. The report (`docs/disclosure.md`, Timeline paragraph) named 2026-12-28 and asked the maintainers to reply if they wanted more time, a wording review or a fix mention. They replied by closing the report as not a CVE and asking whether a write-up was really planned. Nobody asked for time, and with the advisory closed there is no fix to wait for. The behavior is documented in the vendor's public docs (website 5fb0070), the report and the post describe no attacker capability, and the post contains no crash technique. The reporter told the maintainers in the same private thread before publishing and offered space for a statement. Ending a window early after the vendor rejects the report is normal coordinated-disclosure practice. Disclosure stays `satisfied`. One note: the statement offer was made on the day of publishing, so if the maintainers send one later it should be added to the post with a dated note.

## Criteria

| Criterion | Result | Evidence |
|---|---|---|
| legitimacy | pass | No claim or number changed (`diff -r v13 v14`: bundle files identical, only date, FAQ and correction lines differ). Round 7 ran `make report` from `git archive` and 62 tests; I rely on it for unchanged content. |
| novelty | pass | Unchanged since round 7. arXiv 2611.23811 credit still at `blog.md:72`, `:76`, `:130` and JSON-LD `:226`. |
| method | pass | Unchanged since round 7 (`blog.md:72` still labels the 30 of 30 result deterministic, not a rate). |
| claim_fit | fail | `blog.md:110-112`, `report.md:132-135` and `linkedin.md:7` announce a correction of "the first version", but v13 was never public: `channels` has `ch-r24-post-restart-id-aliasing-1` `scheduled` and `-2` `draft`, none `published`; `curl` of the post URL returns 404; release status `rendered`, approved_version 13. The reason text "release record revised after approval" is internal engine wording that tells a reader nothing. Source: `engine/editorial.py:137` opens a correction on any revision of an approved release, `:271` and `:334` render it, `:282-286` puts it first in the LinkedIn post. |
| reproducibility | pass | `shasum -a 256 -c manifest.sha256` in v14: 8 of 8 OK. Bundle identical to v13, which round 7 reproduced byte for byte from a fresh `git archive`. |
| ethics_disclosure | pass | Advisory closed by the maintainer 74 minutes after the report, no request for time, reporter heads-up 2026-12-16T12:51:03Z in the private thread; id scope public at website 5fb0070; no attacker capability or crash technique published (`docs/disclosure.md`). |
| talk_worthiness | pass | Content unchanged since round 7. The false "Correction" opener would cost the LinkedIn post its hook and suggest an error that never happened; that is covered under claim_fit. |
| concept_rule | pass | Unchanged since round 7; nearest prior statement still named at `blog.md:72`, `:130`, LinkedIn body paragraph 5. |

## Fix list (before anything is published)

1. Remove the correction notice from v14's successor. Options, smallest first: close or delete `corr-r24-post-restart-id-aliasing-1` in the engine, because no version was published, then re-render v15; or change `correct.open_correction` (called from `editorial.py:137`) to open a public correction only when the approved version has a `published` channel. The re-rendered blog, report and LinkedIn copy must carry no "What changed since the first version?" section, no "Corrections" entry and no "Correction" first line.
2. Optional, same re-render: make the FAQ sentence at `blog.md:118` and JSON-LD `:202` quote the maintainer, for example "They closed it the same day; the maintainer replied that it is not a CVE, since the id is not documented as unique and is not logged by default."
3. Then a fresh R11 reviewer checks v15, the owner approves it, and `research-24/blog.md` and `linkedin/launch-post.md` are synced to v15 (both still equal v13 today, `cmp`). `ops/golive-r24.sh` needs `FORCE=1` to run before 2026-12-28 (`:36`), and the site branch `research-24-golive` must be built from the v15 text.

## Checks run for this round

- `diff -r v13 v14` and `shasum -a 256 -c manifest.sha256` in v14: output summarized above; 8 of 8 OK.
- `gh api .../GHSA-rrxm-f7vr-v5xj` and `.../comments`: state, timestamps and both comments quoted above.
- `sqlite3 "file:.engine/engine.db?mode=ro"`: release `rendered`, approved_version 13; one open correction, opened 2026-12-16T12:52:27Z, from version 13; channels `scheduled` and `draft`.
- `curl -s -o /dev/null -w "%{http_code}"` on the post URL: 404.
- `grep -c` for the em dash character in v14 `blog.md`, `linkedin.md`, `report.md`: 0 each.
- `cmp research-24/blog.md` against v13: identical; against v14: differs at line 5.

Not checked: tests and `make report` were not rerun this round (no claim, bundle or code changed since round 7); the site repo was not read or touched.
