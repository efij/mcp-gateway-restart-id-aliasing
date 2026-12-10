"""Scorer tests. Real fixtures: exploration/probe-2026-12-10/runs (agentgateway v1.8.1).
Docker MCP Gateway and ContextForge lines are copied from the R4 bring-up output."""
import json, os, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from analysis import parsers, score  # noqa: E402

PROBE = os.path.join(ROOT, "exploration", "probe-2026-12-10", "runs")
PROBE_META = {"gateway": "agw", "log": "debug", "arm": "kill", "draw": {"N": 8, "M": 12, "k": 1}}
INFO_META = dict(PROBE_META, log="info")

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


def write_run(d, pre, post, stub_uids, meta, file_log=None, driver=()):
    def w(name, lines):
        with open(os.path.join(d, name), "w") as f:
            f.write("".join(l + "\n" for l in lines))
    w("gw-pre.log", pre)
    w("gw-all.log", pre + post)
    w("stub.jsonl", [json.dumps({"call_uid": u}) for u in stub_uids])
    w("driver.jsonl", [json.dumps(x) for x in driver])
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
        self.assertEqual((r["j4a_wrong"], r["j4b_wrong"]), (0, 0))

    def test_connection_id_scored_alongside(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual(r["conn"]["j2_ids"], [11])
        self.assertEqual(r["conn"]["j4a_wrong"], 0)

    def test_disambiguation_checks_on_probe(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        d = r["disamb"]
        self.assertEqual(d["n"], 1)
        self.assertEqual([(d[c]["available"], d[c]["exposes"]) for c in ("D1", "D2", "D3", "D4")],
                         [(1, 1), (1, 1), (1, 1), (1, 0)])

    def test_m_plus_2_check(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual((r["rule"]["post_requests_observed"], r["rule"]["m2_ok"]), (14, True))

    def test_info_kill_gives_no_j2_but_j1(self):
        r = score.score(os.path.join(PROBE, "info-rep1"), INFO_META)
        self.assertEqual(r["j2_ids"], [])
        self.assertEqual(r["rule"]["predicted_j2"], [])
        self.assertTrue(r["rule"]["concordant"])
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
        self.assertEqual((r["never_written_pre"], r["written_but_lost_pre"]), (1, 0))
        self.assertFalse(r["loss_and_extra"])

    def test_mechanism_rule_concordant_on_probe(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual(r["rule"]["log_inflight_ids"], [11])
        self.assertEqual(r["rule"]["draw_inflight_ids"], [11])
        self.assertEqual(r["rule"]["post_requests"], 14)
        self.assertEqual(r["rule"]["predicted_j2"], [11])
        self.assertTrue(r["rule"]["concordant"])

    def test_rule_prediction_comes_from_draw_not_log(self):
        meta = dict(PROBE_META, draw={"N": 8, "M": 5, "k": 1})  # draw says id 11 is never reissued
        r = score.score(os.path.join(PROBE, "debug-rep1"), meta)
        self.assertEqual(r["rule"]["predicted_j2"], [])
        self.assertFalse(r["rule"]["concordant"])
        self.assertFalse(r["rule"]["m2_ok"])

    def test_positive_control_catches_dropped_line(self):
        r = score.score(os.path.join(PROBE, "info-rep1"), INFO_META)
        self.assertTrue(r["positive_control_ok"])

    def test_sinks_record_restart_line_and_timestamps(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), PROBE_META)
        self.assertEqual(r["sinks"]["docker_logs"], {"restart_lines": 2, "timestamped": True, "calls": 20})
        self.assertIsNone(r["sinks"]["file"])


class TestSyntheticJoins(unittest.TestCase):
    A = lambda self, i, s, m="tools/call", t="2026-12-10T00:00:10Z", dur="5ms": json.dumps({"time": t, "scope": "request",
        "request.id": i, "connection.id": i, "mcp.session.id": s, "mcp.method.name": m, "duration": dur})
    D = lambda self, i, t="2026-12-10T00:00:01Z": json.dumps({"time": t, "scope": "x", "request.id": i, "connection.id": i})
    DRV = [{"phase": "A", "session": "a", "ok": True}]
    START = json.dumps({"scope": "agentgateway_app::commands::run", "message": "version: 1.8.1"})

    def run_score(self, pre, post, uids, meta, driver=None):
        with tempfile.TemporaryDirectory() as d:
            write_run(d, pre, post, uids, meta, driver=self.DRV if driver is None else driver)
            return score.score(d)

    def test_j2_and_j4(self):
        pre = [self.START, self.A(1, "a"), self.A(2, "a"), self.D(3)]
        post = [self.START, self.A(1, "b"), self.A(2, "b"), self.A(3, "b"), self.A(4, "b")]
        uids = ["r24-x-A-001", "r24-x-A-002", "r24-x-A-003"] + [f"r24-x-B-00{i}" for i in range(1, 5)]
        r = self.run_score(pre, post, uids, {"gateway": "agw", "arm": "kill", "draw": {"N": 2, "M": 2, "k": 1}})
        self.assertEqual(r["j2_ids"], [3])
        self.assertEqual(r["j1_post_access_matching_pre_id"], 3)
        self.assertEqual(r["j4a_wrong"], 0)
        self.assertEqual(r["restart_lines"], 2)
        self.assertEqual(r["loss_pre"], 1)

    def test_j4_without_restart_line_falls_back_to_id_join(self):
        pre = [self.A(1, "a"), self.D(2)]
        post = [self.A(1, "b"), self.A(2, "b")]
        r = self.run_score(pre, post, ["r24-x-A-001"], {"gateway": "agw", "arm": "kill", "draw": {"N": 1, "M": 0, "k": 1}})
        self.assertEqual(r["j4a_wrong"], 1)

    def test_same_session_line_is_not_unique_but_wrong(self):
        pre, post = [self.A(1, "a"), self.D(2)], [self.A(2, "a")]
        r = self.run_score(pre, post, [], {"gateway": "agw", "arm": "kill", "draw": {"N": 1, "M": 0, "k": 1}})
        self.assertEqual(r["j2_ids"], [])

    def test_j4b_counts_line_starting_within_tau(self):
        pre = [self.A(1, "a"), self.D(2, t="2026-12-10T00:00:01Z")]
        near = [self.A(2, "b", t="2026-12-10T00:00:01.900Z", dur="500ms")]  # starts 0.4 s after the event
        far = [self.A(2, "b", t="2026-12-10T00:00:09Z", dur="1.5s")]
        meta = {"gateway": "agw", "arm": "kill", "draw": {"N": 1, "M": 0, "k": 1}}
        self.assertEqual(self.run_score(pre, near, [], meta)["j4b_wrong"], 1)
        self.assertEqual(self.run_score(pre, far, [], meta)["j4b_wrong"], 0)

    def test_loss_and_extra_flagged_together(self):
        pre = [self.A(1, "a"), self.A(2, "a")]
        post = []
        r = self.run_score(pre, post, ["r24-x-A-001", "r24-x-B-001"], {"gateway": "agw", "arm": "kill", "draw": {"N": 1, "M": 1, "k": 1}})
        self.assertEqual((r["extra_pre"], r["loss_post"], r["loss_and_extra"]), (1, 1, True))

    def test_dmg_has_no_ids_to_join(self):
        r = self.run_score(DMG_LINES[:5], DMG_LINES[:5], ["r24-x-A-001", "r24-x-B-001"],
                           {"gateway": "dmg", "arm": "kill", "draw": {"N": 1, "M": 1, "k": 1}})
        self.assertEqual((r["j1_post_access_matching_pre_id"], r["j2_ids"]), (0, []))
        self.assertEqual((r["loss_pre"], r["loss_post"]), (0, 0))
        self.assertEqual(r["missing_completions"], 0)

    def test_dmg_missing_line_is_written_but_lost(self):
        r = self.run_score(DMG_LINES[:1], [], ["r24-x-A-001"], {"gateway": "dmg", "arm": "kill", "draw": {"N": 1, "M": 0, "k": 1}})
        self.assertEqual((r["loss_pre"], r["never_written_pre"], r["written_but_lost_pre"]), (1, 0, 1))

    def test_cf_uuid_ids_do_not_collide(self):
        post = [CF_LINES[0], CF("[tool_service] MCP tool call started: record_note", "cc")]
        r = self.run_score(CF_LINES, post, ["r24-x-A-001", "r24-x-A-002", "r24-x-B-001"],
                           {"gateway": "cf", "arm": "kill", "draw": {"N": 1, "M": 1, "k": 1}})
        self.assertEqual(r["j1_post_access_matching_pre_id"], 0)
        self.assertEqual(r["logged_pre"], 2)

    def test_cf_default_loss_is_configuration_fact(self):
        # default LOG_LEVEL writes no per-call line: not written-but-lost, not never-written (pre-pilot decision b)
        r = self.run_score([], [], ["r24-x-A-001", "r24-x-B-001"],
                           {"gateway": "cf", "log": "default", "arm": "kill", "draw": {"N": 1, "M": 1, "k": 1}})
        self.assertTrue(r["no_per_call_line"])
        self.assertEqual((r["loss_pre"], r["written_but_lost_pre"], r["never_written_pre"]), (1, 0, 0))
        self.assertEqual((r["config_no_line_pre"], r["config_no_line_post"]), (1, 1))

    def test_cf_info_loss_stays_written_but_lost(self):
        r = self.run_score(CF_LINES[:1], [], ["r24-x-A-001"],
                           {"gateway": "cf", "log": "info", "arm": "kill", "draw": {"N": 1, "M": 0, "k": 1}})
        self.assertFalse(r["no_per_call_line"])
        self.assertEqual((r["written_but_lost_pre"], r["config_no_line_pre"]), (1, 0))

    def test_term_arm_has_no_draw_only_prediction(self):
        r = score.score(os.path.join(PROBE, "debug-rep1"), dict(PROBE_META, arm="term"))
        self.assertIsNone(r["rule"]["predicted_j2"])
        self.assertIsNone(r["rule"]["concordant"])
        self.assertEqual(r["rule"]["draw_reach"], [11])

    def test_file_log_capture_compared(self):
        with tempfile.TemporaryDirectory() as d:
            write_run(d, DMG_LINES[:5], [], ["r24-x-A-001"], {"gateway": "dmg", "arm": "none",
                      "draw": {"N": 1, "M": 0, "k": 1}}, file_log=DMG_LINES[:3])
            r = score.score(d)
        self.assertEqual(r["sinks"]["file"], {"restart_lines": 1, "timestamped": False, "calls": 0})
        self.assertEqual(r["sinks"]["docker_logs"]["calls"], 1)

    def test_leak_headers_named(self):
        self.assertEqual(score.leak_headers({"X-Request-Id": "5", "accept": "x", "traceparent": "00-ab"}),
                         ["traceparent", "x-request-id"])


if __name__ == "__main__":
    unittest.main()
