# Examples

Inert files for reading and for trying the [detection queries](../detections/queries.md). Nothing here runs against a gateway or any other system. Every value is from a recorded harness run on an internal Docker network with synthetic calls; the excerpts were redacted when the traces were written (`analysis/traces.py`).

| File | What it is | Source |
|---|---|---|
| [agw-debug-kill-confirm5.jsonl](agw-debug-kill-confirm5.jsonl) | agentgateway v1.8.1 at global debug, SIGKILL with one call in flight (draw N = 4, M = 7, k = 1). 32 lines: startup line, pre-crash access lines, the in-flight call's debug events (id 7), the restart line, post-restart access lines; the post-restart request with id 7 belongs to another session. Line prefixes removed so jq reads it directly | [../runs/traces/agw.debug.kill-confirm5-20261210T163246Z/](../runs/traces/agw.debug.kill-confirm5-20261210T163246Z/gw-excerpt.log) |
| [dmg-logcalls-kill-confirm0.excerpt.log](dmg-logcalls-kill-confirm0.excerpt.log) | Docker MCP Gateway v0.44.3 `--log-calls`, SIGKILL with one call in flight: the last "Calling tool" line before the restart has no "took" line (missing completion, not loss). No id and no timestamp on any line. Prefix `NNNp:` is the line number, `p` pre-crash, `q` post-restart | [../runs/traces/dmg.logcalls.kill-confirm0-20261210T103924Z/](../runs/traces/dmg.logcalls.kill-confirm0-20261210T103924Z/gw-excerpt.log) |
| [join-record.schema.json](join-record.schema.json) | JSON Schema for one row of an investigator's join table: the executed effect, the bound line, the join key, checks D1 to D4 and a verdict | [../docs/02-taxonomy.md](../docs/02-taxonomy.md) |

Run a query on the agentgateway example from the repository root:

```sh
jq -R -s -c -L detections -f detections/inflight-rebound.jq < examples/agw-debug-kill-confirm5.jsonl
```
