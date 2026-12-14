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

    def test_pct_prints_counts_without_interval(self):
        # results.md reports deterministic outcomes as counts; the registered intervals stay in stats.json
        self.assertEqual(report.pct(report.prop(30, 30)), "30 of 30")
        self.assertEqual(report.pct(report.prop(0, 0)), "0 of 0")

    def _committed(self, name):
        import json
        with open(os.path.join(os.path.dirname(report.__file__), "results", name)) as f:
            return json.load(f)

    def test_results_md_names_the_concept_and_labels_d_rows_by_construction(self):
        md = report.results_md(self._committed("stats.json"), self._committed("sensitivity.json"))
        self.assertIn("## Orphaned-call id rebinding (protocol H-alias): agentgateway global debug, SIGKILL", md)
        self.assertNotIn("## H-alias", md)
        self.assertIn("| Check | Available | Exposes | Basis |", md)
        rows = [line for line in md.splitlines() if line.startswith("| D")]
        self.assertEqual(len(rows), 4)
        self.assertTrue(all("by construction" in r for r in rows), rows)
        self.assertIn("whenever the bound line's duration is shorter than the time since the restart line", rows[1])

    def test_fig_loss_title_says_lines_are_missing_not_calls(self):
        svg = report.fig_loss(self._committed("stats.json"))
        self.assertIn("No per-call line for any agentgateway in-flight call", svg)
        self.assertNotIn("loses", svg)


if __name__ == "__main__":
    unittest.main()
