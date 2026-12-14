# Q2: an id with events in one incarnation and no access line there (a call in flight at the restart),
# whose only access line sits in a later incarnation (J2 at global debug). Prints the checks D1 to D3.
include "common";
lines as $L
| ($L | map(select(access and .["request.id"] != null))) as $A
| $L | map(select((access | not) and .["request.id"] != null and (restart | not)))
| group_by([.inc, .["request.id"]]) | map(. as $ev | $ev[0] as $f
    | select(($A | map(select(.inc == $f.inc and .["request.id"] == $f["request.id"])) | length) == 0)
    | ($A | map(select(.["request.id"] == $f["request.id"]))) as $hits
    | select(($hits | length) == 1 and $hits[0].inc > $f.inc)
    | $hits[0] as $b | (($b | ts) - ($b.duration | ms)) as $start
    | ($ev | map(hdr_session) | map(select(. != null)) | first) as $hs
    | {id: $f["request.id"], inflight_inc: $f.inc, last_event_line: ($ev | last | .n), bound_line: $b.n,
       bound_session: $b["mcp.session.id"], inflight_header_session: $hs,
       D1_session_differs: (if $hs == null then null else $hs != $b["mcp.session.id"] end),
       D2_bound_started_after_restart: ($start > $b.rt),
       D3_restart_between: ($b.inc > $f.inc)})
| .[]
