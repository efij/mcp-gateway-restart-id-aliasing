"""Scorer tests. Real fixtures: exploration/probe-2026-12-10/runs (agentgateway v1.8.1).
Docker MCP Gateway and ContextForge lines are copied from the R4 bring-up output."""
import json, os, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from analysis import parsers, score  # noqa: E402

PROBE = os.path.join(ROOT, "exploration", "probe-2026-12-10", "runs")
PROBE_META = {"gateway": "agw", "arm": "kill", "draw": {"N": 8, "M": 12, "k": 1}}

DMG_LINES = """- Reading configuration...
  - Reading catalog from [/root/.docker/mcp/catalogs/r24.yaml]
> Start streaming server on port 8811
  - Calling tool record_note with arguments: object with 2 field(s)
  > Calling tool record_note took: 48.373362ms
  - Scanning tool call response for secrets...
  - Calling tool record_note with arguments: object with 2 field(s)
""".splitlines()

CF = lambda msg, cid=None, **kw: json.dumps(dict({"asctime": "2026-12-10T01:47:37", "name": "mcpgateway",
    "levelname": "INFO", "message": msg, "@timestamp": "2026-12-10T01:47:37.416633Z"},
    **({"correlation_id": cid} if cid else {}), **kw))
CF_LINES = [CF("Starting ContextForge services"),
            CF("[tool_service] MCP tool call started: record_note", "aa"),
            CF("[tool_service] MCP tool call completed: record_note", "aa"),
            CF("Invoking tool: r24stub-record-note", request_id="bb"),
            CF("[tool_service] MCP tool call started: record_note", "bb")]


def write_run(d, pre, post, stub_uids, meta, file_log=None):
    def w(name, lines):
        with open(os.path.join(d, name), "w") as f:
            f.write("".join(l + "\n" for l in lines))
    w("gw-pre.log", pre)
    w("gw-all.log", pre + post)
    w("stub.jsonl", [json.dumps({"call_uid": u}) for u in stub_uids])
    w("driver.jsonl", [])
    if file_log is not None:
        os.makedirs(os.path.join(d, "gwlog"), exist_ok=True)
        w(os.path.join("gwlog", "gw-file.log"), file_log)
    with open(os.path.join(d, "run.json"), "w") as f:
        json.dump(meta, f)


class TestParsers(unittest.TestCase):
    def test_agw_kinds(self):
        with open(os.path.join(PROBE, "debug-rep1", "gw-all.log")) as f:
            ev = parsers.parse("agw", f.read().splitlines())
        self.assertEqual(sum(e["kind"] == "start" for e in ev), 2)
        acc = [e for e in ev if e["kind"] == "access"]
        self.assertEqual(len(acc), 24)  # 10 pre + 14 post (RESULT.md)
        self.assertTrue(all(e["id"] is not None for e in acc))

    def test_dmg_kinds(self):
        ev = parsers.parse("dmg", DMG_LINES)
        self.assertEqual([e["kind"] for e in ev], ["start", "access", "end", "access"])
        self.assertIsNone(ev[1]["id"])
        self.assertEqual(ev[1]["method"], "tools/call")

    def test_cf_kinds(self):
        ev = parsers.parse("cf", CF_LINES)
        self.assertEqual([(e["kind"], e["id"]) for e in ev],
                         [("start", None), ("access", "aa"), ("end", "aa"), ("event", "bb"), ("access", "bb")])

    def test_unknown_gateway_rejected(self):
        with self.assertRaises(ValueError):
            parsers.parse("nope", [])


class TestProbeFixtures(unittest.TestCase):
    def test_debug_kill_gives_one_unique_wrong_binding(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual(r["j2_ids"], [11])
        self.assertEqual(r["j1_post_access_matching_pre_id"], 11)
        self.assertEqual(r["j3_session_id_collisions"], 0)
        self.assertEqual(r["j4_wrong"], 0)

    def test_info_kill_gives_no_j2_but_j1(self):
        r = score.score(os.path.join(PROBE, "info-rep1"), PROBE_META)
        self.assertEqual(r["j2_ids"], [])
        self.assertEqual(r["j1_post_access_matching_pre_id"], 10)

    def test_control_has_no_reuse(self):
        meta = dict(PROBE_META, arm="none")
        r = score.score(os.path.join(PROBE, "debug-control-rep1"), meta)
        self.assertEqual(r["j1_post_access_matching_pre_id"], 0)
        self.assertEqual(r["j2_ids"], [])

    def test_loss_counts_in_flight_call(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual((r["executed_pre"], r["logged_pre"]), (9, 8))
        self.assertEqual((r["loss_pre"], r["extra_pre"]), (1, 0))
        self.assertEqual((r["loss_post"], r["extra_post"]), (0, 0))

    def test_mechanism_rule_concordant_on_probe(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual(r["rule"]["inflight_ids"], [11])
        self.assertEqual(r["rule"]["post_requests"], 14)
        self.assertEqual(r["rule"]["predicted_j2"], [11])
        self.assertTrue(r["rule"]["concordant"])

    def test_rule_predicts_no_j2_when_post_count_too_small(self):
        rule = score.mechanism_rule(inflight_ids={11, 9}, post_requests=10, observed_j2=[9])
        self.assertEqual((rule["inflight_ids"], rule["predicted_j2"]), ([9, 11], [9]))
        self.assertTrue(rule["concordant"])

    def test_positive_control_catches_dropped_line(self):
        r = score.score(os.path.join(PROBE, "info-rep1"), PROBE_META)
        self.assertTrue(r["positive_control_ok"])


class TestSyntheticJoins(unittest.TestCase):
    A = lambda self, i, s, m="tools/call": json.dumps({"scope": "request", "request.id": i, "mcp.session.id": s, "mcp.method.name": m})
    D = lambda self, i: json.dumps({"scope": "x", "request.id": i})
    START = json.dumps({"scope": "agentgateway_app::commands::run", "message": "version: 1.8.1"})

    def run_score(self, pre, post, uids, meta):
        with tempfile.TemporaryDirectory() as d:
            write_run(d, pre, post, uids, meta)
            return score.score(d)

    def test_j2_and_j4(self):
        pre = [self.START, self.A(1, "a"), self.A(2, "a"), self.D(3)]
        post = [self.START, self.A(1, "b"), self.A(2, "b"), self.A(3, "b"), self.A(4, "b")]
        uids = ["r24-x-A-001", "r24-x-A-002", "r24-x-A-003"] + [f"r24-x-B-00{i}" for i in range(1, 5)]
        r = self.run_score(pre, post, uids, {"gateway": "agw", "arm": "kill", "draw": {"N": 2, "M": 2, "k": 1}})
        self.assertEqual(r["j2_ids"], [3])
        self.assertEqual(r["j1_post_access_matching_pre_id"], 3)
        self.assertEqual(r["j4_wrong"], 0)
        self.assertEqual(r["restart_lines"], 2)
        self.assertEqual(r["loss_pre"], 1)

    def test_j4_without_restart_line_falls_back_to_id_join(self):
        pre = [self.A(1, "a"), self.D(2)]
        post = [self.A(1, "b"), self.A(2, "b")]
        r = self.run_score(pre, post, ["r24-x-A-001"], {"gateway": "agw", "arm": "kill", "draw": {"N": 1, "M": 0, "k": 1}})
        self.assertEqual(r["j4_wrong"], 1)

    def test_dmg_has_no_ids_to_join(self):
        r = self.run_score(DMG_LINES[:5], DMG_LINES[:5], ["r24-x-A-001", "r24-x-B-001"],
                           {"gateway": "dmg", "arm": "kill", "draw": {"N": 1, "M": 1, "k": 1}})
        self.assertEqual((r["j1_post_access_matching_pre_id"], r["j2_ids"]), (0, []))
        self.assertEqual((r["loss_pre"], r["loss_post"]), (0, 0))

    def test_cf_uuid_ids_do_not_collide(self):
        post = [CF_LINES[0], CF("[tool_service] MCP tool call started: record_note", "cc")]
        r = self.run_score(CF_LINES, post, ["r24-x-A-001", "r24-x-A-002", "r24-x-B-001"],
                           {"gateway": "cf", "arm": "kill", "draw": {"N": 1, "M": 1, "k": 1}})
        self.assertEqual(r["j1_post_access_matching_pre_id"], 0)
        self.assertEqual(r["logged_pre"], 2)

    def test_file_log_capture_compared(self):
        with tempfile.TemporaryDirectory() as d:
            write_run(d, DMG_LINES[:5], [], ["r24-x-A-001"], {"gateway": "dmg", "arm": "none",
                      "draw": {"N": 1, "M": 0, "k": 1}}, file_log=DMG_LINES[:3])
            r = score.score(d)
        self.assertEqual(r["capture"], {"docker_logs_calls": 1, "file_calls": 0})


if __name__ == "__main__":
    unittest.main()
