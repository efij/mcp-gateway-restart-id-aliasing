# Release checklist and gate evidence

Updated at R10 (2026-12-14, branch r10-rel) R13 (2026-12-14, publishability fix R1, plan `docs/superpowers/plans/2026-12-14-publishability-fix-r1.md`) and R14 (2026-12-14, publishability fix R2, plan `docs/superpowers/plans/2026-12-14-publishability-fix-r2.md`; gate rounds in `docs/publishability/`). PARTIAL means the agent-checkable part is done and the rest waits on the owner. Nothing has been published, posted, filed or sent.

## Gate log

| Gate | Status | Evidence |
|---|---|---|
| G01 identity and charter | PARTIAL: public number 24 to be confirmed by the owner | `docs/charter.md`; repo `efij/mcp-gateway-restart-id-aliasing` private (`gh repo view --json isPrivate` returned `true` on 2026-12-13); commit-msg hook installed at R0 |
| G02 prior art | PARTIAL: independent human challenge BLOCKED (owner) | `docs/prior-art.csv`, `docs/related-work.md` (addendum 2026-12-14), `docs/search-log.md` (pass 5, 2026-12-14), `docs/novelty-decision.md` (latest search 2026-12-14; addendum on MCPJam inspector PR #3633), `docs/adversarial-review.md`. AI reviews do not count as the human challenge |
| G03 scope and safety | PASS | synthetic data, internal Docker network, egress test PASS before the batch (`docs/confirmatory.md`); redaction in `analysis/traces.py`; `docs/disclosure.md` (draft, not sent) |
| G04 engineering | PARTIAL: CI BLOCKED (owner, GitHub Actions billing) | offline tests: `python -m pytest -q analysis/tests harness/tests` 59 passed; `make test` 33 + 26 OK; `make report` byte-identical; egress test; kill switch `make kill-switch`. GitHub Actions runs fail before start: "recent account payments have failed or your spending limit needs to be increased" (run 49169814567) |
| G05 results | PASS | `docs/pilot.md`, `docs/protocol.md` (FROZEN, tag `protocol-v1`, sha256 `1e9a5be8...5385`), `docs/confirmatory.md` (190 of 190 valid, 0 failed), `runs/manifest.csv`, `analysis/discrepancy-log.md` (2 entries), `analysis/reproduction.md` (fresh clone, offline sandbox, 8 of 8 files byte-identical, e5b1e7b); engine result recorded on `r24-protocol-v1` |
| G06 manuscript and standards | PARTIAL: owner review pending | `reports/paper.md` (PDF not built: no offline tool), `reports/limitations.md`, `reports/claim-ledger.csv` (16 claims, all `supported` in the engine after A, B and C), `docs/standards-mapping.md` (re-verified 2026-12-14) |
| G07 GitHub package | PARTIAL: license and repo topics are owner items | `README.md`, `docs/01` to `docs/06`, `diagrams/`, `detections/` (`bash detections/check.sh` PASS), `checklists/`, `examples/`, `CITATION.cff`, `scripts/make_images.py`; relative links 0 broken; gitleaks clean |
| G08 blog | PARTIAL: owner approval, canonical URL and disclosure window pending | `blog.md` = engine render v4 of release `r24-post-restart-id-aliasing`, byte for byte (manifest sha256 `99724a13559dc3c05714c9e2916a6c617780de05eb7f532fbe4673e14baecaa4`); `assets/og-image.png` 1200x630 |
| G09 distribution | PARTIAL: owner approval pending | `linkedin/launch-post.md` (render v4 `linkedin.md`, byte for byte; draft status is recorded here, not in the file), `assets/linkedin-image.png` 1200x627, `reports/talk-abstract.md`, `reports/talk-outline.md`; engine channels `ch-r24-post-restart-id-aliasing-1` (blog, efijeremiah.com research section) and `-2` (LinkedIn), both status draft |
| G10 release | BLOCKED (owner only) | list below |

## Agent checks at R10 (2026-12-14)

- Secret scan: `gitleaks git .` (full history, 31 commits at the time of the scan) and `gitleaks dir .`: "no leaks found". `.gitleaksignore` allowlists the five synthetic placeholder secrets in `harness/gateways/contextforge.env` (values start `r24-synthetic` / `r24-Synthetic`), which exist only for the offline ContextForge container.
- Attribution audit: every author and committer in `git log --all` is `Efi Jeremiah <the owner's personal address (removed from history)>`; no commit message contains Co-Authored-By, "Generated with/by", Claude, Anthropic or noreply@anthropic.
- Plan files: earlier plans live in `~/.claude/plans/research-24/`. From R13 the repo is confirmed private (`gh repo view --json isPrivate` = true), so the R13 plan is committed at `docs/superpowers/plans/2026-12-14-publishability-fix-r1.md`; remove `docs/superpowers/` before any public flip (owner).
- `graphify-out/`, `runs/raw/`, `build/`, `.venv/` are in `.gitignore`.
- Git author email is the owner's personal address; switch to the GitHub noreply address before any public flip (owner).
- Links: relative links in README.md, docs/*.md, reports/paper.md and blog.md: 0 broken.

## Engine records

| Record | Id |
|---|---|
| Frozen protocol | `r24-protocol-v1` (freeze sha256 `494816cc...0d1a`), result recorded 2026-12-13 |
| Claims | R24-C01 to R24-C16, all `supported`; latest versions C03 v3, C04 v3, C06 v4, C07 v4, C08 v2, C10 v2, C11 v2, C12 v3, C15 v2, C16 v2 |
| Checks | A by `agent:r24-va`, B by `agent:r24-vb`, C by `agent:r24-vc`; R14 rewordings by `agent:r24-r2-va`, `agent:r24-r2-vb`, `agent:r24-r2-vc`; analysts `agent:r24-paper` (v1), `agent:r24-fix` (v2), `agent:r24-fix2` (R14) |
| Topics | concept "orphaned-call id rebinding", verdict extension, extends the orphaned effect (arXiv 2611.23353) and CWE-694; the earlier "post-restart id aliasing" is recorded as rename-of-existing (`prior_application_in_domain: true`, agentgateway docs 5fb0070:62-63) |
| Publishability (R11) | round 1 `agent:pubgate-r1` FIXABLE, round 2 `agent:pubgate-r2` FIXABLE (`docs/publishability/`); round 3 needs a fresh reviewer |
| Release | `r24-post-restart-id-aliasing`, rendered v4 (manifest `99724a13559dc3c05714c9e2916a6c617780de05eb7f532fbe4673e14baecaa4`), not approved |
| Site and channels | site `efijeremiah-com` (engine record only); channels -1 blog and -2 LinkedIn, status draft |

## Review notes the owner should read

- R24-C03 check B: the reviewer's first record counted a different quantity (wrong bindings, 0) than the claim (draws with none, 30), got the engine's disagreement message, then re-recorded 30 and said so in its observation. The packet's output format did not say what is counted. Treat C03's B as weaker than the others, or re-run it with a human.
- agentgateway documented the ids on 2026-12-10 (website 5fb0070: "The count restarts at 1 when the proxy restarts, so the number is unique only within one proxy process."), the same day as our R1 docs check at 8d21a74. All copy now says so. The concept keeps the verdict extension because that page states the id scope but does not describe a lookup that binds a killed call to another session; the owner decides whether that verdict stands, or whether copy should stop naming the concept.
- ContextForge v1.1.2 docs disagree on the log level for production (INFO in securing.md and the Helm chart, ERROR in scale.md, code default ERROR); copy calls INFO our test setting.
- The agentgateway file sink was never measured (discrepancy log).
- MCPJam inspector PR #3633 (merged 2026-08-02, engine source `src-0025571a`) already mints MCP log event ids from a per-process nonce so they never repeat across a restart. With the agentgateway docs change, the concept and a fix predate this study. The engine keeps `prior_application_in_domain: false` and the verdict extension (topics seq 2253, reasoning in `docs/novelty-decision.md`, addendum MCPJam); all copy now says the contribution is the measured conditions plus join controls, not the concept. The owner decides whether that verdict stands.
- Concept redefined at R14: the owner confirms "orphaned-call id rebinding" as an extension (`docs/novelty-decision.md`, round-2 addendum). D1, D4, J3, J4a and info-level J2 = 0 are labelled by construction; Wilson intervals are no longer reported on deterministic outcomes (`analysis/results/results.md` still prints them, unchanged).
- The 30 of 30 concordance is deterministic (it confirms the code path on harness-held calls, `hold_s` 8, at the non-default global debug level); paper, README, blog and LinkedIn say so.

## Owner-only actions (never done by an agent)

1. Confirm the public number (research-24) and the byline.
2. Run the independent human challenge for G02.
3. Fix GitHub Actions billing or accept local test evidence for G04.
4. Read the paper and the rendered release; approve with `engine approve r24-post-restart-id-aliasing --editor human:efij --sha 99724a13559dc3c05714c9e2916a6c617780de05eb7f532fbe4673e14baecaa4` (render again first if any claim changes).
5. Send the private report in `docs/disclosure.md` through agentgateway's private vulnerability form, then wait for acknowledgement or 90 days before any post.
6. Choose a license, set repo topics, switch the git author email to the noreply address, make the repo public, tag a public release.
7. Post the blog to the efijeremiah.com research section and the LinkedIn post, replacing `{{BLOG_URL}}`; submit the talk.

antislop: PASS | release-checklist.md, linkedin/launch-post.md header | fixed: none | kept: none | unsourced numbers 0
