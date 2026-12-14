# Q1: a request.id that sits on access lines in more than one incarnation (J1-access). Expected after
# any restart with traffic; it says an id-only lookup returns lines of two processes.
include "common";
lines | map(select(access and .["request.id"] != null)) | group_by(.["request.id"])
| map(select((map(.inc) | unique | length) > 1))
| .[] | {id: .[0]["request.id"], incarnations: (map(.inc) | unique), lines: map(.n),
         sessions: (map(.["mcp.session.id"]) | unique)}
