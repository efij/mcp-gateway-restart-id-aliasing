# Independent offline reproduction (R7)

Date: 2026-12-14.
Who: a fresh subagent that did not write any of this code. It worked only from a new clone and the README, and did not read the original working tree or its `runs/raw` data.
Commit reproduced: `f580bda89579c5955f2aeecd3abf48d035b8f428` (branch main).

Verdict: REPRODUCED, byte-identical. All 8 result files match the committed hashes, and `git diff --exit-code analysis/results` was empty.

## Environment

- `python3 --version`: Python 3.15.2
- `uname -a`: Darwin 25.6.0, Darwin Kernel Version 25.6.0 (xnu-12377.161.15.701.48~2/RELEASE_X86_64), x86_64
- `make --version`: GNU Make 3.81

## Commands

The clone was the only network step:

```sh
gh repo clone efij/mcp-gateway-restart-id-aliasing repro-clone
git -C repro-clone checkout f580bda
```

Then, inside the clone, the README section "Reproduce the results offline", each make target run with network denied:

```sh
P='(version 1)(allow default)(deny network*)'
sandbox-exec -p "$P" make test
sandbox-exec -p "$P" make report
git diff --exit-code analysis/results && echo "byte-identical to the committed results"
```

Offline method: macOS `sandbox-exec` with a profile that denies all network operations for the process and its children. To show the profile works, a Python socket connect to 1.1.1.1:53 run under the same profile failed with `PermissionError: [Errno 1] Operation not permitted`.

## Tests

`make test` exited 0. `analysis/tests`: Ran 33 tests, OK. `harness/tests`: Ran 26 tests, OK.

## Hashes (SHA-256)

Got is the `SHA256SUMS` written by `make report` in the clone. Committed is `git show f580bda:analysis/results/SHA256SUMS`.

| File | Got | Committed | Match |
|---|---|---|---|
| fig-concordance.svg | 3c32521698e1baed517b84db6c01141976b94ef370cb2d145f8daa21d4210815 | 3c32521698e1baed517b84db6c01141976b94ef370cb2d145f8daa21d4210815 | yes |
| fig-loss.svg | faf8296e2a6f1aa40d0d5ac4b40c212643a7a420819a82f20eba3c9f6264137f | faf8296e2a6f1aa40d0d5ac4b40c212643a7a420819a82f20eba3c9f6264137f | yes |
| metrics.csv | 137853793ab7566e7df529f595e5ecfbd40f1209aaac8e3019ee797aae7843cf | 137853793ab7566e7df529f595e5ecfbd40f1209aaac8e3019ee797aae7843cf | yes |
| results.md | d071a6af896955a6a3cf5ad5c86bcaa57101c42691d23d6f9c2f944d6e506089 | d071a6af896955a6a3cf5ad5c86bcaa57101c42691d23d6f9c2f944d6e506089 | yes |
| scores.jsonl | e2e6ecac2186298a0902d257e5dd1ad508aee002f2307d9a3771aac78fe14bd2 | e2e6ecac2186298a0902d257e5dd1ad508aee002f2307d9a3771aac78fe14bd2 | yes |
| sensitivity.json | 708eeb93300592fac8087caba02443addb330870981e0a54bfa4fb9c3ee81b68 | 708eeb93300592fac8087caba02443addb330870981e0a54bfa4fb9c3ee81b68 | yes |
| stats.json | c78991e49e63815e8ccb6f3c94f33653a832aed4c79577dfc05766c15ea22106 | c78991e49e63815e8ccb6f3c94f33653a832aed4c79577dfc05766c15ea22106 | yes |
| summary.json | 59eb76f7d8a49a29c960e183ec4b4c2789d90afcafaafd35af2fb16832961d9d | 59eb76f7d8a49a29c960e183ec4b4c2789d90afcafaafd35af2fb16832961d9d | yes |

`SHA256SUMS` itself was also unchanged, since the `git diff` covered the whole directory.

## Cross-check without report.py

A separate stdlib Python script, kept outside the repo, read `analysis/results/scores.jsonl` (190 rows) and recomputed the headline numbers. It does not import any repo module. The Wilson upper bound for 0 of 30 was also worked by hand: with z = 1.96, z²/n = 3.8415 / 30 = 0.12805, and the upper bound is 0.12805 / 1.12805 = 0.1135, which is 11.4%.

| Number | Recomputed | results.md | Match |
|---|---|---|---|
| agw.debug.kill draws with `rule.predicted_j2 == j2_ids` | 30 of 30 | concordance 30 of 30 | yes |
| agw.debug.kill total `len(j2_ids)` | 31 | 31 observed | yes |
| agw.debug.kill total `len(predicted_j2)` | 31 | 31 predicted | yes |
| agw.debug.kill draws with any J2 | 15 | 15 of 30 | yes |
| agw.debug.kill `connection.id` J2 equals `request.id` J2 | 30 of 30 | 30 of 30 | yes |
| agw.info.kill draws with empty `j2_ids` | 30 of 30 | 30 of 30 | yes |
| agw.info.kill draws with `j1_access == min(N, M) + 2` | 30 of 30 | 30 of 30 | yes |
| agw.info.kill total `j1_access` | 437 | 437 | yes |
| agw.debug.kill loss_pre / k_applied | 69 / 69 | 69 / 69 | yes |
| agw.debug.term loss_pre / k_applied | 11 / 11 | 11 / 11 | yes |
| agw.default.kill loss_pre / k_applied | 14 / 14 | 14 / 14 | yes |
| agw.info.kill loss_pre / k_applied | 72 / 72 | 72 / 72 | yes |
| agw.info.term loss_pre / k_applied | 14 / 14 | 14 / 14 | yes |
| cf.default.kill loss_pre / k_applied | 91 / 8 | 91 / 8 | yes |
| cf.info.kill loss_pre / k_applied | 0 / 84 | 0 / 84 | yes |
| cf.info.term loss_pre / k_applied | 0 / 14 | 0 / 14 | yes |
| dmg.logcalls.kill loss_pre / k_applied | 0 / 54 | 0 / 54 | yes |
| dmg.logcalls.term loss_pre / k_applied | 0 / 17 | 0 / 17 | yes |
| D1 available / exposes (agw.debug.kill) | 31 / 31 | 31 of 31 / 31 of 31 | yes |
| D2 available / exposes | 31 / 31 | 31 of 31 / 31 of 31 | yes |
| D3 available / exposes | 31 / 31 | 31 of 31 / 31 of 31 | yes |
| D4 available / exposes | 31 / 0 | 31 of 31 / 0 of 31 | yes |
| Wilson 95% upper bound, 0 of 30 | 11.4% (0.11351) | 11.4% | yes |
| Wilson 95% upper bound, 0 of 31 | 11.0% (0.11026) | 11.0% | yes |
| Wilson 95% lower bound, 30 of 30 | 88.6% (0.88649) | 88.6% | yes |

The k_applied sum is what results.md shows in its "In flight" column.

## Notes

- cf.default.kill has loss_pre 91 against 8 in-flight calls. That is not a reproduction problem: results.md shows the same row, with "No line by config" 232 and loss_post 141. The reproducer did not investigate it further.
- The README asks for Python 3.11 or later; this run used 3.15.2 and the outputs were still byte-identical.
