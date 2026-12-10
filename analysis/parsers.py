"""Per-gateway log parsers. Each returns one normalized event per relevant line:
{"n": line index, "kind": start|access|end|event, "id", "session", "method"}.
start = a process start line (incarnation boundary); access = the per-call record an
investigator would cite; end = completion line when it is separate from access;
event = any other line that carries the gateway's per-request id."""
import json, re


def _json(line):
    try:
        d = json.loads(line)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def _ev(n, kind, id=None, session=None, method=None):
    return {"n": n, "kind": kind, "id": id, "session": session, "method": method}


def agw(lines):
    """agentgateway v1.8.1 JSON logs. Access line: scope "request" (log.rs:1945-1956 at b22a72a0)."""
    out = []
    for n, line in enumerate(lines):
        d = _json(line)
        if d is None:
            continue
        if str(d.get("message", "")).startswith("version:"):
            out.append(_ev(n, "start"))
        elif d.get("scope") == "request":
            out.append(_ev(n, "access", d.get("request.id"), d.get("mcp.session.id"), d.get("mcp.method.name")))
        elif "request.id" in d:
            out.append(_ev(n, "event", d["request.id"]))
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
        if msg.startswith("Starting ContextForge services"):
            out.append(_ev(n, "start"))
        elif "MCP tool call started" in msg:
            out.append(_ev(n, "access", cid, method="tools/call"))
        elif "MCP tool call completed" in msg:
            out.append(_ev(n, "end", cid, method="tools/call"))
        elif cid:
            out.append(_ev(n, "event", cid))
    return out


PARSERS = {"agw": agw, "dmg": dmg, "cf": cf}


def parse(gateway, lines):
    if gateway not in PARSERS:
        raise ValueError(f"unknown gateway {gateway!r}")
    return PARSERS[gateway](lines)
