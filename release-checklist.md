# Release checklist and gate evidence

Updated at R10 (2026-12-14, branch r10-rel) R13 (2026-12-14, publishability fix R1, plan `docs/superpowers/plans/2026-12-14-publishability-fix-r1.md`) R14 (2026-12-14, publishability fix R2, plan `docs/superpowers/plans/2026-12-14-publishability-fix-r2.md`) R15 (2026-12-14, publishability fix R3, plan `docs/superpowers/plans/2026-12-14-publishability-fix-r3.md`) and R16 (2026-12-14, R11 round 5 and render v9; gate rounds in `docs/publishability/`). PARTIAL means the agent-checkable part is done and the rest waits on the owner. Nothing has been published, posted, filed or sent.

## Gate log

| Gate | Status | Evidence |
|---|---|---|
| G01 identity and charter | PARTIAL: public number 24 to be confirmed by the owner | `docs/charter.md`; repo `efij/mcp-gateway-restart-id-aliasing` private (`gh repo view --json isPrivate` returned `true` on 2026-12-13); commit-msg hook installed at R0 |
| G02 prior art | PARTIAL: independent human challenge BLOCKED (owner) | `docs/prior-art.csv`, `docs/related-work.md` (addendum 2026-12-14), `docs/search-log.md` (pass 5, 2026-12-14), `docs/novelty-decision.md` (latest search 2026-12-14; addendum on MCPJam inspector PR #3633), `docs/adversarial-review.md`. AI reviews do not count as the human challenge |
| G03 scope and safety | PASS | synthetic data, internal Docker network, egress test PASS before the batch (`docs/confirmatory.md`); redaction in `analysis/traces.py`; `docs/disclosure.md` (draft, not sent) |
| G04 engineering | PARTIAL: CI BLOCKED (owner, GitHub Actions billing) | offline tests: `uv run pytest -q` 62 passed; `make test` 36 + 26 OK; `make report` byte-identical; egress test; kill switch `make kill-switch`. GitHub Actions runs fail before start: "recent account payments have failed or your spending limit needs to be increased" (run 49169814567) |
| G05 results | PASS | `docs/pilot.md`, `docs/protocol.md` (FROZEN, tag `protocol-v1`, sha256 `1e9a5be8...5385`), `docs/confirmatory.md` (190 of 190 valid, 0 failed), `runs/manifest.csv`, `analysis/discrepancy-log.md` (2 entries), `analysis/reproduction.md` (fresh clone, offline sandbox, 8 of 8 files byte-identical, e5b1e7b); engine result recorded on `r24-protocol-v1` |
| G06 manuscript and standards | PARTIAL: owner review pending | `reports/paper.md` (PDF not built: no offline tool), `reports/limitations.md`, `reports/claim-ledger.csv` (16 claims, all `supported` in the engine after A, B and C), `docs/standards-mapping.md` (re-verified 2026-12-14) |
| G07 GitHub package | PARTIAL: license and repo topics are owner items | `README.md`, `docs/01` to `docs/06`, `diagrams/`, `detections/` (`bash detections/check.sh` PASS), `checklists/`, `examples/`, `CITATION.cff`, `scripts/make_images.py`; relative links 0 broken; gitleaks clean |
| G08 blog | PARTIAL: owner approval, canonical URL and disclosure window pending | `blog.md` = engine render v9 of release `r24-post-restart-id-aliasing` (slug `mcp-gateway-orphaned-call-id-rebinding`), byte for byte (manifest sha256 `f1d7213220a48941501136abe6393c825f5ccde9718c0648bb0a32baf5dc5ce2`); `assets/og-image.png` 1200x630 |
| G09 distribution | PARTIAL: owner approval pending | `linkedin/launch-post.md` (render v9 `linkedin.md`, byte for byte; draft status is recorded here, not in the file), `assets/linkedin-image.png` 1200x627, `reports/talk-abstract.md`, `reports/talk-outline.md`; engine channels `ch-r24-post-restart-id-aliasing-1` (blog, efijeremiah.com research section) and `-2` (LinkedIn), both status draft |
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
| Claims | R24-C01 to R24-C16, all `supported`; latest versions C02 v4, C03 v3, C04 v3, C06 v5, C07 v4, C08 v2, C10 v2, C11 v2, C12 v3, C15 v2, C16 v2 |
| Checks | A by `agent:r24-va`, B by `agent:r24-vb`, C by `agent:r24-vc`; R14 rewordings by `agent:r24-r2-va`, `agent:r24-r2-vb`, `agent:r24-r2-vc`; R15 rewordings: C06 v5 by `agent:r24-r3-va`, `agent:r24-r3-vb`, `agent:r24-r3-vc`; C02 v2 failed A and C (limitation named one file), v3 failed C ("only when" overclaim: the formatter adds the ids to any enabled in-scope event, `telemetry.rs:386-395, :620-626` at b22a72a0), v4 passed with `agent:r24-r3-va3`, `agent:r24-r3-vb3`, `agent:r24-r3-vc3`; analysts `agent:r24-paper` (v1), `agent:r24-fix` (v2), `agent:r24-fix2` (R14), `agent:r24-fix3` (R15); R15 round 4 plain-word versions C01@2, C02@5, C03@6, C04@4, C05@2, C06@6, C07@5, C08@3, C09@2, C10@3, C11@3, C12@4, C14@2, C15@3, C16@3 by `agent:r24-r4-va`, `agent:r24-r4-vb`, `agent:r24-r4-vc` (C03 v4 failed C: "by construction from the log level" overclaimed; v5 failed A: missing evidence for the observed absence; v6 passed; stale fails A-129 on C01@2 and B-163 on C02@5 were record-format errors, superseded by passes A-130 and B-165), analyst `agent:r24-fix4` |
| Topics | concept "orphaned-call id rebinding", verdict extension, extends the orphaned effect (arXiv 2611.23353) and CWE-694; the earlier "post-restart id aliasing" is recorded as rename-of-existing (`prior_application_in_domain: true`, agentgateway docs 5fb0070:62-63) |
| Publishability (R11) | round 1 `agent:pubgate-r1` FIXABLE, round 2 `agent:pubgate-r2` FIXABLE, round 3 `agent:pubgate-r3` FIXABLE, round 4 `agent:pubgate-r4` FIXABLE, round 5 `agent:pubgate-r5` blocked-on-owner (`docs/publishability/`). Round 5 is the engine cap: after the owner items the next verdict must be PUBLISHABLE |
| Release | `r24-post-restart-id-aliasing`, rendered v9 (manifest `f1d7213220a48941501136abe6393c825f5ccde9718c0648bb0a32baf5dc5ce2`, slug `mcp-gateway-orphaned-call-id-rebinding`), not approved |
| Site and channels | site `efijeremiah-com` (engine record only); channels -1 blog and -2 LinkedIn, status draft |

## Review notes the owner should read

- R24-C03 check B: the reviewer's first record counted a different quantity (wrong bindings, 0) than the claim (draws with none, 30), got the engine's disagreement message, then re-recorded 30 and said so in its observation. The packet's output format did not say what is counted. Treat C03's B as weaker than the others, or re-run it with a human.
- agentgateway documented the ids on 2026-12-10 (website 5fb0070: "The count restarts at 1 when the proxy restarts, so the number is unique only within one proxy process."), the same day as our R1 docs check at 8d21a74. All copy now says so. The concept keeps the verdict extension because that page states the id scope but does not describe a lookup that binds a killed call to another session; the owner decides whether that verdict stands, or whether copy should stop naming the concept.
- ContextForge v1.1.2 docs disagree on the log level for production (INFO in securing.md and the Helm chart, ERROR in scale.md, code default ERROR); copy calls INFO our test setting.
- The agentgateway file sink was never measured (discrepancy log).
- MCPJam inspector PR #3633 (merged 2026-08-02, engine source `src-0025571a`) already mints MCP log event ids from a per-process nonce so they never repeat across a restart. With the agentgateway docs change, the concept and a fix predate this study. The engine keeps `prior_application_in_domain: false` and the verdict extension (topics seq 2253, reasoning in `docs/novelty-decision.md`, addendum MCPJam); all copy now says the contribution is the measured conditions plus join controls, not the concept. The owner decides whether that verdict stands.
- Concept redefined at R14: the owner confirms "orphaned-call id rebinding" as an extension (`docs/novelty-decision.md`, round-2 addendum). D1, D2, D3, D4, J3, J4a and info-level J2 = 0 are labelled by construction (D2 and D3 from R15); no Wilson interval is reported on a deterministic outcome, and from R15 `analysis/results/results.md` prints counts only.
- The 30 of 30 concordance is deterministic (it confirms the code path on harness-held calls, `hold_s` 8, at the non-default global debug level); paper, README, blog and LinkedIn say so.

## R15 decisions (publishability round 3)

- Name: every public surface now says orphaned-call id rebinding: diagram renamed (`diagrams/src/orphaned-call-rebinding-sequence.json`, archify finalize pass), README link, blog slug `mcp-gateway-orphaned-call-id-rebinding` (changed through `engine propose release`). Dated records keep the old name with a note (`docs/charter.md`, `docs/adversarial-review.md`, `docs/novelty-decision.md`, `docs/related-work.md`, `docs/publishability/round-1.md`, `round-2.md`, `exploration/`). `docs/protocol.md` is the frozen pre-registration and is not edited; the engine's frozen experiment record repeats its question, so the rendered `report.md` (engine folder, not in the repo) still quotes "post-restart id aliasing" in its protocol line.
- report_id kept as `r24-post-restart-id-aliasing`: the engine has no rename (`releases.report_id` is the primary key), channels -1 and -2 are bound to it (`engine/channels.py:60-61`) and R11 rounds 1 to 3 name it; a new report_id would render v1 and orphan both. It is an internal key and shows only in `blog.md` front matter (`report_id:`).
- Repository name `efij/mcp-gateway-restart-id-aliasing` contains the old name. Not renamed: owner choice (rename at the public flip, or keep). `CITATION.cff`, README:3, `reports/paper.md`:3 and `analysis/reproduction.md` name the repo as it is.
- `docs/superpowers/` (plans R1 to R3) is not on the published surface: the render bundle and the public copy do not reference it, and gitleaks finds nothing in it. It is plan content in the repo tree and history. Owner item for a public flip: remove it from the tree (history keeps it) or publish from a fresh history. History was not changed.
- `analysis/results/results.md` prints counts only; `stats.json` keeps the registered Wilson intervals (`analysis/discrepancy-log.md`, 2026-12-14). D1, D2 (whenever the bound line's duration is shorter than the time since the restart) and D3 are labelled by construction in README, blog, paper, results docs, diagram and images.

## Owner-only actions (never done by an agent)

Final owner checklist after R11 round 5 (blocked-on-owner). Planned URL: https://efijeremiah.com/research/mcp-gateway-orphaned-call-id-rebinding/ (staged as a draft on efijeremiah-site branch `research-posts`; its `PUBLISH.md` carries the same list).

1. Send the private report in `docs/disclosure.md` through agentgateway's GitHub private security advisory (GHSA) form.
2. Replace the blog line "has not been sent" with the send date (release FAQ, `engine propose release`), render again, copy `blog.md` byte for byte and sync the site post.
3. Wait for the maintainers' acknowledgement or a stated window. Reviewers judged 14 days defensible because the id scope is publicly documented; the project plan says 90. The owner decides.
4. Run the independent human challenge for G02.
5. Read the paper and the final render, then approve that exact version: `engine approve r24-post-restart-id-aliasing --editor human:efij --sha <final manifest sha>` (v9 is `f1d7213220a48941501136abe6393c825f5ccde9718c0648bb0a32baf5dc5ce2`; step 2 makes a new one). Approval is refused until a fresh R11 verdict is PUBLISHABLE.
6. Fill `{{BLOG_URL}}` with https://efijeremiah.com/research/mcp-gateway-orphaned-call-id-rebinding/ in the LinkedIn post, README and paper.
7. On efijeremiah-site `research-posts`: set `draft: false`, then merge to main and deploy (`PUBLISH.md` steps 4 to 7).
8. Confirm the public number (research-24) and the byline.
9. Fix GitHub Actions billing or accept local test evidence for G04.
10. Choose a license, set repo topics, switch the git author email to the noreply address, make the repo public, tag a public release; post LinkedIn; submit the talk.

antislop: PASS | release-checklist.md, linkedin/launch-post.md header | fixed: none | kept: none | unsourced numbers 0

antislop: PASS | release-checklist.md, blog.md, linkedin/launch-post.md, README.md, reports/paper.md, reports/talk-abstract.md, reports/talk-outline.md, reports/claim-ledger.csv, docs/02-taxonomy.md, docs/03-results.md, docs/04-controls.md, docs/05-decision-matrix.md, docs/06-references.md, docs/related-work.md, detections/queries.md, detections/signals.md, checklists/investigator.md, scripts/make_images.py, diagrams/src/orphaned-call-rebinding-sequence.json (R15) | fixed: "gives every result file byte for byte" -> "reproduces every result file byte for byte"; "D2 and D3 are measured" -> by-construction labels | kept: none | unsourced numbers 0

R15 round 4 (2026-12-14): blog.md = render v7 (v6 rendered first; v7 only adds "the" before the parent term in the definition box). Visible blog copy, front matter and JSON-LD strings have no parentheses outside link targets and code spans, for the efijeremiah.com check:public rule (scripts/check-public.mjs on branch research-posts, read only): it scans rendered text, link text, meta and JSON-LD strings and skips code, pre, hrefs and URLs, so markdown link targets and code spans pass.

antislop: PASS | blog.md, linkedin/launch-post.md, README.md, reports/talk-abstract.md, reports/paper.md, scripts/make_images.py, assets/og-image.png, assets/linkedin-image.png, analysis/report.py | fixed: "Request ids that restart with the process" -> "After an MCP gateway restart, a killed call's id can point to another session"; "agentgateway loses every in-flight call" -> "No per-call line for any agentgateway in-flight call"; "Builds on ... Nearest existing term: ... Extends:" -> plain definition plus "It extends [..](..)"; J1-access, J2, J3, J4a, J4b, N, M, R1, R2 -> plain words | kept: none | unsourced numbers 0

R16 round 5 (2026-12-14): R11 round 5 by `agent:pubgate-r5` recorded blocked-on-owner (`docs/publishability/round-5.md`); every criterion passes except ethics_disclosure (disclosure unsent). Its three copy nits were fixed at the engine release source (`engine propose release`: direct answer, the agentgateway-docs section, the "new idea" FAQ answer and the LinkedIn body) and rendered as v8, manifest `07a655bea628f46bfd6d0c58841c6c5d2e357fc704b92f8ecbc3a3bd52e678b0`. The site sync then failed the efijeremiah.com build: its research schema caps `description` at 160 characters and the release description had 238. The description was shortened to 159 characters at the same source and rendered as v9, manifest `f1d7213220a48941501136abe6393c825f5ccde9718c0648bb0a32baf5dc5ce2`; v9 differs from v8 only in that front matter and JSON-LD description. `blog.md` and `linkedin/launch-post.md` are v9 byte for byte. On efijeremiah-site `research-posts`, `npm run check:public` passed with the post built as non-draft locally; the branch keeps `draft: true`. No claim text changed, so no new A/B/C checks. Engine backup before the writes: `.engine/backups/20261214T102943Z-r24-pubgate-r5/`.

antislop: PASS | blog.md, linkedin/launch-post.md, release-checklist.md, docs/publishability/round-5.md | fixed: "the joins that prevent it" -> "counts how well the session-plus-id join from arXiv 2612.04590 and a restart-aware join prevent it"; "it had" / "Its request ids" -> agentgateway; "across sessions" -> "across sessions or restarts"; description cut to 159 characters | kept: none | unsourced numbers 0
