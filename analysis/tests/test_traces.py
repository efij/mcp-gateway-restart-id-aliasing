"""Redaction and excerpt tests for analysis/traces.py."""
import json, os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from analysis import traces  # noqa: E402


class TestTraces(unittest.TestCase):
    def test_redacts_home_email_tokens(self):
        t = traces.redact("dir /Users/someone/x a@b.example Bearer abc.def eyJhbGc.eyJzdWI.sig")
        self.assertEqual(t, "dir /Users/<user>/x <email> Bearer <token> <jwt>")

    def test_excerpt_keeps_scored_lines_and_marks_phase(self):
        start = json.dumps({"scope": "agentgateway_app::commands::run", "message": "version: 1.8.1"})
        acc = json.dumps({"scope": "request", "request.id": 1, "mcp.method.name": "tools/call"})
        dbg = json.dumps({"scope": "x", "request.id": 3})
        other = json.dumps({"scope": "x", "request.id": 2})
        got = traces.excerpt("agw", [start, acc, dbg, other, start], 4, keep_ids={3})
        self.assertEqual([g.split(":")[0] for g in got], ["0p", "1p", "2p", "4q"])


if __name__ == "__main__":
    unittest.main()
