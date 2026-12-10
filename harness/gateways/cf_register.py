"""Runs inside the ContextForge container (docker exec -i ... python - <token>): registers the
r24 stub as a streamable HTTP gateway and creates one virtual server holding its tool.
Prints {"server_id": ...} as the last line."""
import json, sys, time, urllib.error, urllib.request

TOK = sys.argv[1]


def req(method, path, body=None):
    r = urllib.request.Request("http://127.0.0.1:4444" + path, method=method,
                               data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as x:
        return json.loads(x.read() or b"null")


req("POST", "/gateways", {"name": "r24stub", "url": "http://r24-stub:8000/mcp", "transport": "STREAMABLEHTTP"})
for _ in range(30):
    tools = [t for t in req("GET", "/tools") if t["name"] == "r24stub-record-note"]
    if tools:
        break
    time.sleep(1)
else:
    sys.exit("stub tool never listed")
srv = req("POST", "/servers", {"server": {"name": "r24srv", "associated_tools": [tools[0]["id"]]}})
print(json.dumps({"server_id": srv["id"]}))
