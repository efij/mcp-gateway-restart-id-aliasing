"""Offline tests for the batch runner's exclusion, replacement and stop logic (no Docker)."""
import json, os, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import batch, run  # noqa: E402


def fake_run(d, a_calls, b_calls, status="ok", draw=None):
    for name in ("gw-pre.log", "gw-all.log", "driver.jsonl"):
        with open(os.path.join(d, name), "w") as f:
            f.write("x\n")
    with open(os.path.join(d, "stub.jsonl"), "w") as f:
        for i in range(a_calls):
            f.write(json.dumps({"call_uid": f"r24-p-A-{i}"}) + "\n")
        for i in range(b_calls):
            f.write(json.dumps({"call_uid": f"r24-p-B-{i}"}) + "\n")
    return {"status": status, "draw": draw or {"N": 2, "M": 3, "k": 4, "k_applied": 4}}


class TestValidity(unittest.TestCase):
    def test_valid_when_counts_match(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(batch.validity(d, fake_run(d, 6, 3)), (True, "valid"))

    def test_missing_held_call_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            ok, why = batch.validity(d, fake_run(d, 5, 3))
            self.assertFalse(ok)
            self.assertIn("phase A", why)

    def test_short_phase_b_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(batch.validity(d, fake_run(d, 6, 2))[0])

    def test_failed_status_and_empty_capture_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(batch.validity(d, fake_run(d, 6, 3, status="failed: x"))[0])
            open(os.path.join(d, "gw-pre.log"), "w").close()
            self.assertIn("gw-pre.log", batch.validity(d, {"status": "ok", "draw": {"N": 2, "M": 3, "k": 4, "k_applied": 4}})[1])


class TestPlan(unittest.TestCase):
    def test_frozen_targets(self):
        t = batch.targets(run.load_cells(), "confirm")
        self.assertEqual((t["agw.debug.kill"], t["cf.info.term"], len(t)), (30, 5, 18))
        self.assertEqual(sum(t.values()), 190)  # protocol section 7, frozen at the pilot

    def test_stop_after_three_consecutive_failures_and_replacement_cap(self):
        st = {"a": {"next": 4, "valid": 1, "consec_fail": 3}, "b": {"next": 2, "valid": 1, "consec_fail": 1},
              "c": {"next": 12, "valid": 1, "consec_fail": 0}, "d": {"next": 3, "valid": 3, "consec_fail": 0}}
        self.assertEqual(batch.plan_step(st, {"a": 3, "b": 3, "c": 3, "d": 3}, max_extra=9), ["b"])

    def test_load_gate_timeout_is_retried_not_failed(self):
        s = {"next": 2, "valid": 1, "consec_fail": 2}
        batch.apply_result(s, False, "failed: run.py exit 1: load 63.00 stayed above 10 for 90 waits; run not started")
        self.assertEqual(s, {"next": 2, "valid": 1, "consec_fail": 2})
        batch.apply_result(s, False, "phase A executed 3, expected 4")
        self.assertEqual(s, {"next": 3, "valid": 1, "consec_fail": 3})
        batch.apply_result(s, True, "valid")
        self.assertEqual(s, {"next": 4, "valid": 2, "consec_fail": 0})


if __name__ == "__main__":
    unittest.main()
