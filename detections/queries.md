# Queries: agentgateway request ids across a restart

Plain jq (tested with jq 1.7.1). Read-only: each query reads one log stream on stdin and prints one JSON object per hit. Shared definitions are in [common.jq](common.jq). What each signal means and what to do: [signals.md](signals.md).

Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study.

## Input

One agentgateway v1.8.1 stream covering both processes, one JSON object per line, startup lines kept. From docker, leave out `--timestamps` so each line is plain JSON:

```sh
docker logs <gateway-container> > gw.log 2>&1   # a copy of the evidence; the queries never write to it
```

Non-JSON lines are skipped. `request.id` is on the access line only when the `request` target logs at DEBUG; other events in the request's scope carry it whenever their own level is enabled [R24-C02].

## Commands

Run from the repository root (`-L detections` finds `common.jq`):

```sh
# Q1: request.id on access lines in more than one incarnation (J1-access)
jq -R -s -c -L detections -f detections/id-incarnations.jq < gw.log

# Q2: in-flight id whose only access line is in a later incarnation (J2), with D1 to D3
jq -R -s -c -L detections -f detections/inflight-rebound.jq < gw.log

# Q3: post-restart access line whose start (time minus duration) precedes its restart line
jq -R -s -c -L detections -f detections/start-before-restart.jq < gw.log
```

How the queries number lines: `n` is the 0-based line number in the input; `inc` counts startup lines seen so far, so the first process is incarnation 1.

| Output field | Query | Meaning |
|---|---|---|
| `id`, `incarnations`, `lines`, `sessions` | Q1 | The id, the incarnations and line numbers of its access lines, and their sessions |
| `inflight_inc`, `last_event_line` | Q2 | Incarnation and last line of the killed call's events |
| `bound_line`, `bound_session` | Q2 | The one access line an id-only lookup returns, and its session |
| `inflight_header_session` | Q2 | `mcp-session-id` from the killed call's debug events (null when the events carry no header) |
| `D1_session_differs` | Q2 | true when the two sessions differ (check D1) |
| `D2_bound_started_after_restart` | Q2 | true when the bound line started after its restart line (check D2, restart half) |
| `D3_restart_between` | Q2 | true when a startup line lies between the events and the bound line (check D3) |
| `line`, `time`, `duration` | Q3 | The access line that started before its restart line |

D2 in the frozen protocol also compares the start with the call's first event plus τ = 1 s; Q2 reports only the restart half, which needs no tolerance.

## Example

On the inert excerpt [../examples/agw-debug-kill-confirm5.jsonl](../examples/agw-debug-kill-confirm5.jsonl) (draw N = 4, M = 7, k = 1, global debug, SIGKILL):

```text
$ jq -R -s -c -L detections -f detections/inflight-rebound.jq < examples/agw-debug-kill-confirm5.jsonl \
    | jq -c 'del(.bound_session, .inflight_header_session)'
{"id":7,"inflight_inc":1,"last_event_line":13,"bound_line":29,"D1_session_differs":true,"D2_bound_started_after_restart":true,"D3_restart_between":true}
```

The two session fields are dropped here only to fit the line. The killed call has id 7 = N + 3; the restarted process reached id 7 on its 7th request, a `tools/call` of another session that started about 2 s after the restart line (16:32:53.782 to 16:32:55.833). Q1 on the same file lists ids 1 to 6 in both incarnations; Q3 prints nothing.

## Tested against the recorded runs

[check.sh](check.sh) runs all three queries over every committed agentgateway trace (`runs/traces/agw.*`, 95 draws) and fails unless the Q2 ids equal the scorer's `j2_ids` in each draw's `score.json`. Output on 2026-12-14:

```text
$ sh detections/check.sh
cell	draws	Q1_ids	Q2_ids	Q2_D1	Q2_D2	Q2_D3	Q3_lines	scorer_J2
agw.debug.kill	30	404	31	31	31	31	0	31
agw.debug.none	5	0	0	0	0	0	0	0
agw.debug.planned	5	63	0	0	0	0	0	0
agw.debug.term	5	63	9	9	9	9	0	9
agw.default.kill	5	0	0	0	0	0	0	0
agw.info.kill	30	437	0	0	0	0	0	0
agw.info.none	5	0	0	0	0	0	0	0
agw.info.planned	5	68	0	0	0	0	0	0
agw.info.term	5	61	0	0	0	0	0	0
PASS: Q2 ids equal the scorer's J2 ids in every agentgateway draw
```

Q1 equals the J1-access column and Q2 the J2 column of [results.md](../analysis/results/results.md) "Secondary joins" in every cell; D1 to D3 match "H-disamb" (31 of 31) [R24-C03, R24-C05, R24-C06]. The traces are excerpts that keep start, access and in-flight-id lines, which is everything the queries read. The global debug SIGTERM row is descriptive, as in [../docs/03-results.md](../docs/03-results.md).

## Sigma-style rule (for log platforms)

The same Q2 logic for a platform that can correlate events. Field names follow agentgateway's JSON keys; the correlation needs a per-stream incarnation counter that your platform must derive from the startup line.

```yaml
title: agentgateway request.id bound across a restart (id-only lookup)
status: experimental
description: >
  An agentgateway request.id has debug events and no access line in one process incarnation,
  and its only access line is in a later incarnation. An id-only lookup would bind the killed
  call to another session's request. Evidence: research-24 R24-C05, R24-C06.
logsource:
  product: agentgateway
  service: access
detection:
  inflight_event:
    level: debug
    request.id|exists: true
  access_line:
    scope: request
  restart_line:
    message|startswith: 'version: '
  condition: inflight_event and not access_line in same incarnation, then exactly one access_line with the same request.id after restart_line
fields:
  - request.id
  - mcp.session.id
  - time
  - duration
falsepositives:
  - Several replicas written into one stream (the counter is per process)
level: medium
```

The `condition` line is prose, not valid Sigma: Sigma has no incarnation join. Use the jq queries for the tested logic.
