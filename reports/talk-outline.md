DRAFT, not published (owner gate). Disclosure to agentgateway is pending.

# Talk outline (30 minutes, DFIR or Blue Team village, or workshop)

Claim ids point to [claim-ledger.csv](claim-ledger.csv). Every J2 number in the talk is said with "at global debug", and the `info,request=debug` result comes before it.

| Min | Section | Content | Claims |
|---|---|---|---|
| 0 to 3 | The question | An agent's tool call ran during a gateway crash. The log has a line with that call's id. Is it that call? | R24-C02 |
| 3 to 7 | How the ids work | Per-process counters from 1, printed only with the `request` target at DEBUG; the docs read in R1 (8d21a74) did not mention them, and since 2026-12-10 the docs state the restart at 1 and per-process uniqueness, so this is about the field and the measured conditions | R24-C02, R24-C16 |
| 7 to 11 | Setup | Three gateways pinned by digest, 18 cells, 190 draws; internal network; inert stub with an fsynced record as the oracle; frozen protocol and draw-only prediction | R24-C01 |
| 11 to 15 | Demo | Script below | R24-C15, R24-C05 |
| 15 to 20 | Rebinding results | Start with `info,request=debug`: J2 = 0 in 30 of 30. Then global debug: concordance 30 of 30, 31 J2 ids over 69 in-flight calls, not a rate. Concordance figure | R24-C03, R24-C04, R24-C05, R24-C14 |
| 20 to 23 | What catches it | D1, D2, D3 contradict 31 of 31 at global debug, by construction once their fields are logged; D4 contradicts 0 of 31; J3, J4a, J4b give 0 wrong bindings in the 18 draws with id-only wrong bindings (40 bindings) | R24-C06, R24-C07, R24-C12 |
| 23 to 26 | Loss half (replication of arXiv 2611.23353) | agentgateway writes at completion: 69 of 69 (global debug), 72 of 72 (`info,request=debug`), 14 of 14 (default `info`) with no access line under SIGKILL, 25 of 25 under SIGTERM; Docker MCP Gateway and ContextForge at INFO had a start line for every call the stub recorded; ContextForge default level writes no per-call line | R24-C08, R24-C09, R24-C10, R24-C11 |
| 26 to 28 | What to do | Join table, queries, checklists; ids absent from upstream headers | R24-C12, R24-C13 |
| 28 to 30 | Limits and prior work | Extends CWE-694 and identifier reuse in arXiv 2610.35151; no prevalence; file sink not measured; one host, one version each | R24-C01 |

## Demo script (safe)

Runs on the presenter's laptop with no network and no Docker. It replays recorded data; no gateway is started and nothing is crashed on stage. The only fault in the study is the harness's own `docker kill` of its own `r24-` gateway container, done when the data was recorded.

1. Regenerate every number from the committed inputs and show the result files are unchanged:

   ```sh
   make report
   git diff --exit-code analysis/results && echo "byte-identical to the committed results"
   ```

   [R24-C15]
2. Open [../analysis/results/results.md](../analysis/results/results.md): read the `info,request=debug` line (J2 = 0 in 30 of 30), then the global debug concordance line [R24-C03, R24-C04].
3. Replay one recorded draw (global debug, SIGKILL, N = 4, M = 7, k = 1):

   ```sh
   jq -c '{time, message, "request.id", "mcp.session.id"}' examples/agw-debug-kill-confirm5.jsonl
   ```

   Point at the killed call's debug events with `request.id` 7, the `version: 1.8.1` restart line, then the post-restart access line with `request.id` 7 from another session.
4. Run the query that flags it:

   ```sh
   jq -R -s -c -L detections -f detections/inflight-rebound.jq < examples/agw-debug-kill-confirm5.jsonl
   ```

   One hit, id 7, with D1, D2 and D3 all true [R24-C06].
5. Show [../detections/queries.md](../detections/queries.md) "Tested against the recorded runs": the same query matched the scorer in every agentgateway draw.

Fallback if the laptop has no `make`: open the committed [../analysis/results/SHA256SUMS](../analysis/results/SHA256SUMS) and [../analysis/reproduction.md](../analysis/reproduction.md), and show the trace file [../runs/traces/agw.debug.kill-confirm5-20261210T163246Z/gw-excerpt.log](../runs/traces/agw.debug.kill-confirm5-20261210T163246Z/gw-excerpt.log).
