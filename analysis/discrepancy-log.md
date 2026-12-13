# Discrepancy log

Changes and gaps against the frozen protocol (`docs/protocol.md`, tag `protocol-v1`, sha256 `1e9a5be8...5385`), per protocol section 14. Results under a deviation are reported next to the frozen result, never in its place.

| Date found | Section | Frozen text | What happened | Reason | Results seen before? |
|---|---|---|---|---|---|
| 2026-12-13 | 2, H-sinks | "Both survive in docker logs and in a file sink for agentgateway" | No agentgateway draw had a file sink: `harness/cells.json` sets `file_log: null` for agentgateway (also at the freeze commit 9a3ad50). H-sinks for agentgateway is reported for `docker logs` only; the file-sink half is "not measured". No run added (section 12). | Harness configuration gap not caught by pilot criterion 2, which checks the file sink only "where the cell has one". | Yes: found during R6 verification after all 190 draws ran. Nothing was changed in response. |
| 2026-12-13 | 9 | "Analysis runs only through `make report`" | `make report` was a placeholder at the freeze. It was written at R7 (`analysis/report.py`) on top of the frozen `score.py` and `summary.py`, which are unchanged (sha256 in the engine freeze record). It adds Wilson intervals, the per-draw J1-access prediction check, sink tables and figures; it changes no definition. | The protocol named the command, not its code. | Yes (R6 verification had scored the runs). The frozen scorers decide every count. |
