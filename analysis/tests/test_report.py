"""Wilson interval check for analysis/report.py (protocol section 7: 0 of 30 mismatches gives an 11.4% upper bound)."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from analysis import report  # noqa: E402


class TestReport(unittest.TestCase):
    def test_wilson_matches_protocol_bound(self):
        self.assertEqual(report.wilson(0, 30), [0.0, 0.113513])
        self.assertEqual(report.wilson(30, 30), [0.886487, 1.0])
        self.assertEqual(report.wilson(15, 30), [0.331541, 0.668459])
        self.assertIsNone(report.wilson(0, 0))


if __name__ == "__main__":
    unittest.main()
