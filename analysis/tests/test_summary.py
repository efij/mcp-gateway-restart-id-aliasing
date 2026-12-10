"""Aggregation test for analysis/summary.py."""
import os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from analysis import summary  # noqa: E402

D = {c: {"available": 1, "exposes": 1} for c in ("D1", "D2", "D3", "D4")}


def S(run, j2, concordant=True, m2=True, loss=1):
    return {"run": run, "cell": "agw.debug.kill", "draw": {"k_applied": 1}, "loss_pre": loss, "loss_post": 0, "extra_pre": 0,
            "extra_post": 0, "loss_and_extra": False, "j1_access": 2, "j2_ids": j2, "conn": {"j2_ids": j2},
            "positive_control_ok": True, "disamb": D, "leak": {"upstream_headers": [], "response_headers": [], "metrics": False},
            "sinks": {"docker_logs": {"restart_lines": 2}},
            "rule": {"m2_ok": m2, "predicted_j2": j2, "concordant": concordant}}


class TestSummary(unittest.TestCase):
    def test_counts_valid_and_concordance_needs_m2(self):
        out = summary.summarize([S("a", [11]), S("b", [], m2=False), S("c", [5])], valid={"a": True, "b": True, "c": False})
        c = out["agw.debug.kill"]
        self.assertEqual((c["valid"], c["failed"], c["j2_ids_request"], c["draws_j2_request"]), (2, 1, 1, 1))
        self.assertEqual((c["concordance_n"], c["concordant"], c["m2_ok"]), (1, 1, 1))
        self.assertEqual(c["restart_lines_docker"], [2])


if __name__ == "__main__":
    unittest.main()
