# Shared definitions for the agentgateway queries. Input: one docker logs (or file sink) stream,
# read raw with `jq -R -s`, one JSON object per line. Non-JSON lines are skipped.
def ts: .time | capture("^(?<s>[^.]+)(\\.(?<f>[0-9]+))?Z$") | (.s + "Z" | fromdate) + ("0." + (.f // "0") | tonumber);
def ms: if . == null then 0 elif endswith("ms") then rtrimstr("ms") | tonumber / 1000
        elif endswith("s") then rtrimstr("s") | tonumber else 0 end;
def restart: (.message // "") | startswith("version: ");
def access: .scope == "request";
# Each line gets n (line number), inc (restart lines seen so far) and rt (time of the latest restart line).
def lines: split("\n") | to_entries | map((.value | fromjson? // empty) as $o | $o + {n: .key})
  | reduce .[] as $l ({inc: 0, rt: null, out: []};
      if ($l | restart) then .inc += 1 | .rt = ($l | ts) | .out += [$l + {inc: .inc, rt: .rt}]
      else .out += [$l + {inc: .inc, rt: .rt}] end) | .out;
def hdr_session: (.message // "") | capture("mcp-session-id\": \"(?<s>[^\"]+)\"")? | .s;
