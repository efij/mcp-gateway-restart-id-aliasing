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

    def test_bundle_is_deterministic_redacted_and_keeps_inputs_only(self):
        import tarfile, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            run = os.path.join(tmp, "cell-confirm0-X")
            os.makedirs(os.path.join(run, "gwlog"))
            for name, text in (("run.json", "{}"), ("gw-all.log", "Bearer abc"), ("gwlog/gw-file.log", "f"), ("junk.txt", "x")):
                with open(os.path.join(run, name), "w") as f:
                    f.write(text)
            a, b = traces.bundle([run], os.path.join(tmp, "a.tgz")), traces.bundle([run], os.path.join(tmp, "b.tgz"))
            with open(a, "rb") as fa, open(b, "rb") as fb:
                self.assertEqual(fa.read(), fb.read())
            with tarfile.open(a) as tar:
                self.assertEqual(tar.getnames(), ["cell-confirm0-X/run.json", "cell-confirm0-X/gw-all.log", "cell-confirm0-X/gwlog/gw-file.log"])
                self.assertEqual(tar.extractfile("cell-confirm0-X/gw-all.log").read(), b"Bearer <token>")


if __name__ == "__main__":
    unittest.main()
