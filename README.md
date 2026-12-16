# Orphaned-call id rebinding in MCP gateway audit logs

Status: published on 2026-12-16 (write-up: https://efijeremiah.com/research/mcp-gateway-orphaned-call-id-rebinding/). A private report went to the agentgateway maintainers on 2026-12-14 (GitHub private vulnerability report GHSA-rrxm-f7vr-v5xj, text in [docs/disclosure.md](docs/disclosure.md)); they closed it the same day as not a vulnerability. Research id `research-24`, repository efij/mcp-gateway-restart-id-aliasing.

agentgateway v1.8.1 numbers its access lines with a per-process counter that starts at 1 again after a restart: at `info,request=debug` an id-only lookup of a call killed in flight returned no wrong binding in 30 of 30 draws, and at global debug it returned exactly one access line from another session, matching a prediction from the draw alone in 30 of 30 draws [R24-C02, R24-C03, R24-C04]. The killed call never wrote its completion-time access line, so its reused id finds one line instead of the two a completed call's reused id finds [R24-C03, R24-C08]. A session-plus-id join, a restart-aware join, or a session, duration or restart-line check prevents that wrong binding, timestamp order alone does not, and the gateway that writes its line at completion had no access line for any in-flight call under SIGKILL, a replication of the orphaned effect of arXiv 2611.23353 [R24-C06, R24-C07, R24-C08, R24-C12].

What this study does and does not claim. Id reuse across a restart is not new: agentgateway's docs (website 3160e47, 5fb0070, 2026-12-10) state that these ids restart at 1 and are unique only within one proxy process [R24-C16], and MCPJam inspector PR #3633 (merged 2026-08-02) already mints MCP log event ids with a per-process nonce so they never repeat across a restart. The 30 of 30 concordance is deterministic: it confirms the counter code path under our harness, not a rate. The in-flight calls are built by the harness, which holds each one 8 s (`hold_s` in `harness/cells.json`), and the wrong binding needs the non-default global debug level. The contribution is the interaction with the orphaned effect, the measured conditions of the wrong binding, and the joins and checks that prevent it.

Claim ids in square brackets are rows in [reports/claim-ledger.csv](reports/claim-ledger.csv), each with its evidence file, line and run ids.

## Key concepts

| Term | Meaning here |
|---|---|
| Orphaned-call id rebinding | A call killed before its completion-time access line leaves its id, visible only in its earlier debug lines, with no access line of its own, so once the restarted counter reissues that id a lookup over access lines returns exactly one line, and it belongs to another session. It extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html). Id reuse across a restart alone, which an earlier draft called post-restart id aliasing, is CWE-694 as agentgateway's docs state it (website 5fb0070) and is not a concept of this study; MCPJam inspector #3633 already prevents it for MCP log event ids ([docs/novelty-decision.md](docs/novelty-decision.md), addenda 2026-12-14). |
| `request.id`, `connection.id` | agentgateway's per-process counters; the access line carries them only when the `request` target logs at DEBUG, and any other event inside the request's scope carries them whenever its own level is enabled [R24-C02]. The docs at website 8d21a74, read 2026-12-10, did not mention the access-log `request.id`, so the claim is about the field, not about documented practice. Website commits of the same day (3160e47, 5fb0070) now document that both ids restart at 1 and are unique only within one proxy process [R24-C16]. |
| In-flight call | A `tools/call` the upstream stub had recorded before the signal and the client had no answer for. |
| Incarnation | One gateway process lifetime, bounded by its startup line (`version: 1.8.1`). |
| J1 to J4b | Ways to join a log line to an executed call: id only (J1, J2), session plus id (J3), incarnation by restart line (J4a) or by start time (J4b). Definitions: [docs/02-taxonomy.md](docs/02-taxonomy.md). |
| D1 to D4 | Checks that can contradict a wrong J2 binding: session header, duration arithmetic, restart line, timestamp order. |
| Loss | An executed call with no per-call line in the gateway's own log; the orphaned effect of arXiv 2611.23353, measured here on three third-party gateways. |

## Which join or check prevents the wrong binding

The D checks: global debug SIGKILL, docker logs, 31 J2 bindings. J2, J3, J4a and J4b: the 18 draws where the id-only lookup gave a wrong binding (40 bindings, global debug SIGKILL and SIGTERM) [R24-C06, R24-C07, R24-C12]:

| Join or check | What it reads | Wrong bindings, or bindings contradicted | Use it? |
|---|---|---|---|
| J2, id only over access lines | `request.id` | 40 wrong bindings, all at global debug: 31 under SIGKILL plus 9 under SIGTERM | No |
| J3, session plus id | `mcp.session.id`, `request.id` | 0 wrong bindings in the 18 draws with id-only wrong bindings (zero by construction: a join keyed on session cannot return another session's line) | Yes |
| J4a, incarnation by restart line | startup line, `request.id` | 0 wrong bindings (zero by construction once the startup line is kept) | Yes |
| J4b, incarnation by start time | `time` minus `duration` | 0 wrong bindings | Yes |
| D1, session check | session header in the call's debug events | contradicts 31 of 31 at global debug (by construction: a wrong binding is one to another session, so the measured part is that the header was there) | Yes |
| D2, duration arithmetic | access line start against the restart line | contradicts 31 of 31 at global debug (by construction whenever the bound line's `duration` is shorter than the time since the restart, as it was here; the measured part is that the times and `duration` were logged) | Yes |
| D3, restart line between the events | startup line | contradicts 31 of 31 at global debug (by construction: the bound line is a post-restart line, so the startup line lies between once it is in the sink; the measured part is that it was) | Yes |
| D4, timestamp order alone | `time` | contradicts 0 of 31 at global debug (by construction: the bound line is a post-restart line, always later) | No, a late line fits a long call |

Controls per role: [docs/04-controls.md](docs/04-controls.md). What a given record supports: [docs/05-decision-matrix.md](docs/05-decision-matrix.md).

## Results

Three gateways pinned by digest (agentgateway v1.8.1, Docker MCP Gateway v0.44.3, ContextForge v1.1.2), 18 cells, 190 of 190 confirmatory draws valid [R24-C01].

- `info,request=debug`, SIGKILL: J2 = 0 in 30 of 30 draws for `request.id` and for `connection.id`: no line at that level carried the killed call's id in any draw, and given that the zero follows from the join's definition; J1-access equalled min(N, M) + 2 in 30 of 30 draws [R24-C03].
- Global debug, SIGKILL: observed J2 ids equalled the draw-only prediction in 30 of 30 draws (mismatch 0 of 30) [R24-C04]. Deterministic given the code: this confirms the code path on harness-held calls, not a rate. At global debug, 31 J2 ids over 69 in-flight calls in 15 of 30 draws, a count set by the draw distribution and not a rate [R24-C05].
- At global debug the bound line was the i-th post-restart request for 31 of 31 bindings, 1.9 to 4.0 s after the restart line (median 2.5 s) at the harness request rate [R24-C14].
- Loss, agentgateway: no access line for 69 of 69 (global debug), 72 of 72 (`info,request=debug`) and 14 of 14 (default `info`) in-flight calls under SIGKILL, and for 25 of 25 held calls under SIGTERM [R24-C08, R24-C09].
- Loss, Docker MCP Gateway and ContextForge at `LOG_LEVEL=INFO`: a start line for every call the stub recorded under SIGKILL; only completion lines were missing (54 of 54, 84 of 84) [R24-C10]. ContextForge at its default level writes no per-call line at all (232 calls), a configuration fact [R24-C11].
- agentgateway sent no id header upstream or in responses in 95 of 95 draws [R24-C13].
- Null and limits: no prevalence is claimed; the agentgateway file sink was not measured; at global debug a whole-stream id search also returns the killed call's own debug events ([reports/limitations.md](reports/limitations.md)).

![Concordance at global debug](analysis/results/fig-concordance.svg)

Figures: [fig-concordance.svg](analysis/results/fig-concordance.svg), [fig-loss.svg](analysis/results/fig-loss.svg). Tables: [analysis/results/results.md](analysis/results/results.md). Write-up: [docs/03-results.md](docs/03-results.md), [reports/paper.md](reports/paper.md). Rerun of the same scoring code on the same committed input bundle from a fresh clone: [analysis/reproduction.md](analysis/reproduction.md), all 8 result files byte-identical; the gateways were not rerun [R24-C15].

## Reproduce the results offline

Needs `python3` (3.11 or later, standard library only), `make`, `tar` and `shasum`. No network, no Docker.

```sh
make test      # unit tests for the scorers, report and harness
uv run pytest -q   # the same 62 tests under pytest (uv dev group in pyproject.toml)
make report    # scores the 190 confirmatory draws in runs/confirm-inputs.tar.gz and writes analysis/results/
git diff --exit-code analysis/results && echo "byte-identical to the committed results"
```

`make report` rewrites every file in `analysis/results/` and prints their sha256 (`analysis/results/SHA256SUMS`). An empty `git diff` means the regenerated files match the committed ones byte for byte.

## Documentation, in reading order

1. [docs/01-threat-model.md](docs/01-threat-model.md): assets, trust boundaries, the fault, the investigator
2. [docs/02-taxonomy.md](docs/02-taxonomy.md): cells, joins J1 to J4b, checks D1 to D4, loss terms, catalogue IDs
3. [docs/03-results.md](docs/03-results.md): results against the registered directions
4. [docs/04-controls.md](docs/04-controls.md): what gateways, operators and investigators can do
5. [docs/05-decision-matrix.md](docs/05-decision-matrix.md): what a given log record lets you conclude
6. [docs/06-references.md](docs/06-references.md): prior work and catalogue entries, each checked on its source
7. [docs/disclosure.md](docs/disclosure.md): agentgateway private report, sent 2026-12-14

Working records: [charter](docs/charter.md), [protocol](docs/protocol.md) (frozen at `protocol-v1`), [related work](docs/related-work.md), [novelty decision](docs/novelty-decision.md), [adversarial review](docs/adversarial-review.md), [harness](docs/harness.md), [pilot](docs/pilot.md), [confirmatory runs](docs/confirmatory.md), [standards mapping](docs/standards-mapping.md), [search log](docs/search-log.md).

## Artifacts

| Path | What it is |
|---|---|
| [harness/](harness/) | Cell runner, inert stub MCP server and driver; containers on an internal network with no egress |
| [analysis/](analysis/) | Frozen scorers, report, tests; outputs in [analysis/results/](analysis/results/) |
| [runs/manifest.csv](runs/manifest.csv) | Every confirmatory draw with seed, commit, image digests and status |
| [runs/traces/](runs/traces/) | Redacted per-draw excerpts: `run.json`, `score.json`, `gw-excerpt.log` |
| [runs/confirm-inputs.tar.gz](runs/confirm-inputs.tar.gz) | Redacted scorer inputs for all 190 draws, used by `make report` |
| [detections/](detections/) | [signals.md](detections/signals.md), [queries.md](detections/queries.md) and jq queries that flag ids seen in two incarnations and in-flight ids bound across a restart |
| [checklists/](checklists/) | [Investigator](checklists/investigator.md) and [gateway operator](checklists/gateway-operator.md) checklists |
| [examples/](examples/) | Inert redacted log excerpts and a join record schema ([examples/README.md](examples/README.md)) |
| [diagrams/rendered/](diagrams/rendered/) | [Threat model](diagrams/rendered/threat-model.svg) and [orphaned-call rebinding sequence](diagrams/rendered/orphaned-call-rebinding-sequence.svg), with interactive HTML; sources in [diagrams/src/](diagrams/src/) |
| [reports/](reports/) | [Paper](reports/paper.md), [claim ledger](reports/claim-ledger.csv), [limitations](reports/limitations.md), [talk abstract](reports/talk-abstract.md), [talk outline](reports/talk-outline.md) |
| [assets/](assets/) | Social images from measured data: [og-image.png](assets/og-image.png), [linkedin-image.png](assets/linkedin-image.png) |
| [exploration/probe-2026-12-10/](exploration/probe-2026-12-10/) | Exploratory probe that shaped the design; never counted as data |

## Author

Efi Jeremiah, [github.com/efij](https://github.com/efij). Citation metadata: [CITATION.cff](CITATION.cff).

## License

MIT, Copyright (c) 2026 Efi Jeremiah: see [LICENSE](LICENSE). It covers the code, harness, analysis, detections, docs, reports and data in this repository.

- The data is synthetic: the stub MCP server, the tool calls and the session traffic were generated by the harness. The gateway logs and traces under `runs/` and `exploration/` are output of agentgateway, Docker MCP Gateway and ContextForge processing that synthetic traffic; the gateways themselves are not included.
- `harness/gateways/contextforge.env` holds placeholder secrets made for the offline test container; they open nothing.
- Third-party material inside `diagrams/rendered/*.html` and `*.svg`: the embedded Archify viewer (Apache License 2.0, Copyright (c) 2026 tt-a1i and Copyright (c) 2025 Cocoon AI) and the JetBrains Mono font (SIL Open Font License 1.1, Copyright 2020 The JetBrains Mono Project Authors). Each file carries those licenses in full; they stay under their own terms, not MIT.
- Short quotations from the tested gateways' source and docs stay under those projects' licenses.

## Safety

No exploit code. Every payload is a synthetic canary string or integer, the upstream MCP server is an inert stub that records each call to its own file, and every container runs on an internal Docker network with no egress. The only fault is a signal the harness sends to its own gateway container (`docker kill`); no technique to crash a gateway is studied or included. Kill switch: `make kill-switch` ([scripts/kill-switch.sh](scripts/kill-switch.sh)).
