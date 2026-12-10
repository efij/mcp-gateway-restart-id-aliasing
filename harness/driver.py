"""MCP client driver (grown from exploration/probe-2026-12-10/driver.py).
Usage: driver.py <url> <phase> <n> <k> <hold_s> <tag>
Opens one session through the gateway, makes n sequential record_note calls, then k
concurrent calls that the stub holds for hold_s seconds (the in-flight calls). Writes one
JSON line per call (with the response headers) to /out/driver.jsonl. Env R24_AUTH, when set, is sent as Authorization;
env R24_TOOL overrides the tool name (ContextForge prefixes it with the gateway name)."""
import json, os, sys, threading, time, urllib.request, urllib.error

OUT = os.environ.get("DRIVER_OUT", "/out/driver.jsonl")
LOCK = threading.Lock()


def post(url, body, sid=None, timeout=20):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
         "MCP-Protocol-Version": "2025-06-18"}
    if os.environ.get("R24_AUTH"):
        h["Authorization"] = os.environ["R24_AUTH"]
    if sid:
        h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        sid = r.headers.get("Mcp-Session-Id") or sid
        raw = r.read().decode()
        if "text/event-stream" in (r.headers.get("Content-Type") or ""):
            datas = [l[5:].strip() for l in raw.splitlines() if l.startswith("data:")]
            msgs = [json.loads(d) for d in datas if d]
            raw = json.dumps(next((m for m in msgs if m.get("id") == body.get("id")), msgs[-1] if msgs else {}))
        return sid, (json.loads(raw) if raw.strip() else None), dict(r.headers.items())


def log(obj):
    with LOCK, open(OUT, "a") as f:
        f.write(json.dumps(obj) + "\n")


def call(url, sid, phase, tag, i, hold):
    uid = f"r24-{tag}-{phase}-{i:03d}"
    rec = {"phase": phase, "seq": i, "call_uid": uid, "session": sid, "held": hold > 0, "t_send": time.time()}
    try:
        _s, resp, rec["resp_headers"] = post(url, {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {
            "name": os.environ.get("R24_TOOL", "record_note"), "arguments": {"call_uid": uid, "delay_s": hold}}}, sid, timeout=hold + 20)
        rec["ok"] = bool(resp and "result" in resp)
    except Exception as e:  # a call killed in flight lands here
        rec["ok"], rec["err"] = False, type(e).__name__
    rec["t_done"] = time.time()
    log(rec)


def main():
    url, phase, n, k, hold, tag = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    for _ in range(90):  # gateway readiness
        try:
            sid, _r, _h = post(url, {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
                "protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "r24-driver", "version": "0"}}})
            break
        except (urllib.error.URLError, OSError):
            time.sleep(1)
    else:
        sys.exit("gateway not ready")
    post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    for i in range(1, n + 1):
        call(url, sid, phase, tag, i, 0.0)
    ts = [threading.Thread(target=call, args=(url, sid, phase, tag, n + j, hold)) for j in range(1, k + 1)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


main()
