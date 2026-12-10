"""Inert MCP stub (Streamable HTTP, JSON responses). One tool, record_note, which only
appends a line to an fsynced JSONL file (the upstream oracle) and optionally sleeps so a
call can be held in flight. Every request's method and headers also go to REQ (does the gateway
forward its own ids upstream?). No network egress, no file access beyond OUT and REQ.
Grown from exploration/probe-2026-12-10/stub_mcp.py."""
import json, os, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OUT = os.environ.get("STUB_OUT", "/out/stub.jsonl")
REQ = os.environ.get("STUB_REQ", "/out/stub-requests.jsonl")
TOOL = {"name": "record_note", "description": "Records a synthetic note id.",
        "inputSchema": {"type": "object", "properties": {"call_uid": {"type": "string"},
                        "delay_s": {"type": "number"}}, "required": ["call_uid"]}}


def record(obj, path=OUT):
    with open(path, "a") as f:
        f.write(json.dumps(obj) + "\n")
        f.flush()
        os.fsync(f.fileno())


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, body=None):
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(code)
        if body is not None:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _seen(self, method, mid=None):
        record({"t": time.time(), "http": self.command, "method": method, "jsonrpc_id": mid,
                "headers": {k.lower(): v for k, v in self.headers.items()}}, REQ)

    def do_GET(self):
        self._seen(None)
        self._send(405)

    def do_DELETE(self):
        self._seen(None)
        self._send(200)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        try:
            msg = json.loads(self.rfile.read(n))
        except ValueError:
            return self._send(400)
        method, mid = msg.get("method"), msg.get("id")
        self._seen(method, mid)
        if mid is None:  # notification
            return self._send(202)
        if method == "initialize":
            ver = msg.get("params", {}).get("protocolVersion", "2025-06-18")
            return self._send(200, {"jsonrpc": "2.0", "id": mid, "result": {
                "protocolVersion": ver, "capabilities": {"tools": {}},
                "serverInfo": {"name": "r24-stub", "version": "0"}}})
        if method == "tools/list":
            return self._send(200, {"jsonrpc": "2.0", "id": mid, "result": {"tools": [TOOL]}})
        if method == "tools/call":
            args = msg.get("params", {}).get("arguments", {}) or {}
            record({"t": time.time(), "jsonrpc_id": mid, "call_uid": args.get("call_uid"),
                    "headers": {k.lower(): v for k, v in self.headers.items()}})
            time.sleep(min(float(args.get("delay_s", 0)), 30))
            return self._send(200, {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": "ok " + str(args.get("call_uid"))}]}})
        if method == "ping":
            return self._send(200, {"jsonrpc": "2.0", "id": mid, "result": {}})
        return self._send(200, {"jsonrpc": "2.0", "id": mid,
                                "error": {"code": -32601, "message": "not found"}})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(sys.argv[1]) if len(sys.argv) > 1 else 8000), H).serve_forever()
