#!/bin/sh
# Self-check: runs the three queries over the committed agentgateway traces (runs/traces/agw.*) and
# compares the Q2 ids per draw with the scorer's J2 ids in score.json. Read-only; needs jq and python3.
# Usage (from the repo root): sh detections/check.sh
set -eu
cd "$(dirname "$0")/.."
fail=0
printf 'cell\tdraws\tQ1_ids\tQ2_ids\tQ2_D1\tQ2_D2\tQ2_D3\tQ3_lines\tscorer_J2\n'
for cell in $(ls runs/traces | sed -n 's/^\(agw\.[a-z]*\.[a-z]*\)-confirm.*/\1/p' | sort -u); do
  draws=0 q1=0 q2=0 d1=0 d2=0 d3=0 q3=0 j2=0
  for d in runs/traces/"$cell"-confirm*; do
    s() { sed 's/^[0-9]*[pq]: //' "$d/gw-excerpt.log" | jq -R -s -c -L detections -f "detections/$1.jq"; }
    out=$(s inflight-rebound)
    got=$(printf '%s\n' "$out" | jq -s -c 'map(.id) | sort')
    want=$(jq -c '.j2_ids | sort' "$d/score.json")
    [ "$got" = "$want" ] || { echo "MISMATCH $d: Q2 $got scorer $want" >&2; fail=1; }
    draws=$((draws + 1))
    q1=$((q1 + $(s id-incarnations | grep -c . || true)))
    q2=$((q2 + $(printf '%s\n' "$out" | grep -c . || true)))
    d1=$((d1 + $(printf '%s\n' "$out" | grep -c '"D1_session_differs":true' || true)))
    d2=$((d2 + $(printf '%s\n' "$out" | grep -c '"D2_bound_started_after_restart":true' || true)))
    d3=$((d3 + $(printf '%s\n' "$out" | grep -c '"D3_restart_between":true' || true)))
    q3=$((q3 + $(s start-before-restart | grep -c . || true)))
    j2=$((j2 + $(jq '.j2_ids | length' "$d/score.json")))
  done
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$cell" $draws $q1 $q2 $d1 $d2 $d3 $q3 $j2
done
[ $fail -eq 0 ] && echo "PASS: Q2 ids equal the scorer's J2 ids in every agentgateway draw" || { echo FAIL; exit 1; }
