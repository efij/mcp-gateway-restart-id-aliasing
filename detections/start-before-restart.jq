# Q3: an access line written after a restart whose start time (time minus duration) is earlier than that
# restart line. Only a call that outlived the old process could produce it; 0 in every recorded draw.
include "common";
lines | map(select(access and .inc > 1 and .rt != null))
| map(select(((ts) - (.duration | ms)) < .rt)) | .[]
| {line: .n, id: .["request.id"], time, duration, session: .["mcp.session.id"]}
