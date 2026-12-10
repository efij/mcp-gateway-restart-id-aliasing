"""MCP client driver. Usage: driver.py <phase> <n_calls> <inflight_delay_s> <rep>
Opens a session through the gateway, makes n_calls record_note calls, then (if
inflight_delay_s > 0) one slow call that the orchestrator kills the gateway under.
Writes one JSON line per call to /out/driver.jsonl."""
import json, sys, time, urllib.request, urllib.error

GW = "http://r24probe-gw:3000/mcp"
OUT = "/out/driver.jsonl"


def post(body, sid=None, timeout=20):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
         "MCP-Protocol-Version": "2025-06-18"}
    if sid:
        h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(GW, data=json.dumps(body).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        sid = r.headers.get("Mcp-Session-Id") or sid
        raw = r.read().decode()
        if "text/event-stream" in (r.headers.get("Content-Type") or ""):
            datas = [l[5:].strip() for l in raw.splitlines() if l.startswith("data:")]
            msgs = [json.loads(d) for d in datas if d]
            raw = json.dumps(next((m for m in msgs if m.get("id") == body.get("id")), msgs[-1] if msgs else {}))
        return sid, (json.loads(raw) if raw.strip() else None)


def log(obj):
    with open(OUT, "a") as f:
        f.write(json.dumps(obj) + "\n")


def main():
    phase, n, delay, rep = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    for _ in range(30):  # gateway readiness
        try:
            sid, _r = post({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
                "protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "r24-driver", "version": "0"}}})
            break
        except (urllib.error.URLError, OSError):
            time.sleep(1)
    else:
        sys.exit("gateway not ready")
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    calls = [(i, 0.0) for i in range(1, n + 1)] + ([(n + 1, delay)] if delay > 0 else [])
    for i, d in calls:
        uid = f"r24-{rep}-{phase}-{i:03d}"
        rec = {"phase": phase, "seq": i, "call_uid": uid, "session": sid, "t_send": time.time()}
        try:
            _s, resp = post({"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {
                "name": "record_note", "arguments": {"call_uid": uid, "delay_s": d}}}, sid,
                timeout=d + 20)
            rec["ok"] = bool(resp and "result" in resp)
        except Exception as e:  # the killed in-flight call lands here
            rec["ok"], rec["err"] = False, type(e).__name__
        rec["t_done"] = time.time()
        log(rec)


main()
