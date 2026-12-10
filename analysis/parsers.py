"""Per-gateway log parsers. Each returns one normalized event per relevant line:
{"n": line index, "kind": start|access|end|event, "id", "conn", "session", "method",
 "t": epoch seconds or None, "dur": seconds or None, "hdr_session": mcp-session-id request header seen
 in the line (agentgateway debug events) or None}.
start = a process start line (incarnation boundary); access = the per-call record an
investigator would cite; end = completion line when it is separate from access;
event = any other line that carries the gateway's per-request id."""
import datetime, json, re

# where the per-call line is written (protocol H-loss table): at completion, or before the forward
WRITE_AT = {"agw": "completion", "dmg": "start", "cf": "start"}
UNITS = {"ns": 1e-9, "us": 1e-6, "µs": 1e-6, "ms": 1e-3, "s": 1.0}
HDR_SESSION = re.compile(r'"mcp-session-id": "([^"]+)"')


def ts(v):
    try:
        return datetime.datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


def dur(v):
    m = re.fullmatch(r"([0-9.]+)(ns|us|µs|ms|s)", str(v or ""))
    return float(m.group(1)) * UNITS[m.group(2)] if m else None


def _json(line):
    try:
        d = json.loads(line)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def _ev(n, kind, id=None, session=None, method=None, t=None, d=None, conn=None, hdr=None):
    return {"n": n, "kind": kind, "id": id, "conn": conn, "session": session, "method": method,
            "t": t, "dur": d, "hdr_session": hdr}


def agw(lines):
    """agentgateway v1.8.1 JSON logs. Access line: scope "request" (log.rs:1945-1956 at b22a72a0)."""
    out = []
    for n, line in enumerate(lines):
        d = _json(line)
        if d is None:
            continue
        t, msg = ts(d.get("time")), str(d.get("message", ""))
        if msg.startswith("version:"):
            out.append(_ev(n, "start", t=t))
        elif d.get("scope") == "request":
            out.append(_ev(n, "access", d.get("request.id"), d.get("mcp.session.id"), d.get("mcp.method.name"),
                           t, dur(d.get("duration")), d.get("connection.id")))
        elif "request.id" in d or "connection.id" in d:
            h = HDR_SESSION.search(msg)
            out.append(_ev(n, "event", d.get("request.id"), t=t, conn=d.get("connection.id"), hdr=h and h.group(1)))
    return out


DMG_CALL = re.compile(r"^\s*- Calling tool (\S+) with arguments:")
DMG_DONE = re.compile(r"^\s*> Calling tool (\S+) took:")


def dmg(lines):
    """Docker MCP Gateway v0.44.3 --log-calls text lines (pkg/interceptors/log_calls.go:33,:43).
    No per-call id and no timestamp exist in these lines."""
    out = []
    for n, line in enumerate(lines):
        if line.startswith("- Reading configuration"):
            out.append(_ev(n, "start"))
        elif DMG_CALL.match(line):
            out.append(_ev(n, "access", method="tools/call"))
        elif DMG_DONE.match(line):
            out.append(_ev(n, "end", method="tools/call"))
    return out


def cf(lines):
    """ContextForge v1.1.2 JSON logs. "MCP tool call started" at INFO carries correlation_id
    (tool_service.py:7027-7033); the id is uuid4().hex (utils/correlation_id.py:93-109)."""
    out = []
    for n, line in enumerate(lines):
        d = _json(line)
        if d is None:
            continue
        msg, cid = str(d.get("message", "")), d.get("correlation_id") or d.get("request_id")
        t = ts(d.get("@timestamp"))
        if msg.startswith("Starting ContextForge services"):
            out.append(_ev(n, "start", t=t))
        elif "MCP tool call started" in msg:
            out.append(_ev(n, "access", cid, method="tools/call", t=t))
        elif "MCP tool call completed" in msg:
            ms = d.get("duration_ms")
            out.append(_ev(n, "end", cid, method="tools/call", t=t, d=ms / 1000 if isinstance(ms, (int, float)) else None))
        elif cid:
            out.append(_ev(n, "event", cid, t=t))
    return out


PARSERS = {"agw": agw, "dmg": dmg, "cf": cf}


def parse(gateway, lines):
    if gateway not in PARSERS:
        raise ValueError(f"unknown gateway {gateway!r}")
    return PARSERS[gateway](lines)
