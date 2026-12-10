"""Offline tests for the orchestrator's pure parts (no Docker needed)."""
import os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import run  # noqa: E402


class TestCells(unittest.TestCase):
    def test_parse_known_cell(self):
        spec = run.load_cells()
        gw, log, arm = run.parse_cell(spec, "agw.debug.kill")
        self.assertEqual((gw["name"], log["args"][0], arm), ("agentgateway v1.8.1", "-f", "kill"))

    def test_unknown_cell_rejected(self):
        spec = run.load_cells()
        for bad in ("agw.debug", "agw.trace.kill", "agw.debug.reboot", "x.y.z"):
            with self.assertRaises(ValueError):
                run.parse_cell(spec, bad)

    def test_all_cells_listed(self):
        cells = run.all_cells(run.load_cells())
        self.assertEqual(len(cells), (2 + 1 + 2) * 4)
        self.assertIn("cf.info.term", cells)

    def test_images_pinned_by_digest(self):
        spec = run.load_cells()
        for g in spec["gateways"].values():
            self.assertRegex(g["image"], r"@sha256:[0-9a-f]{64}$")
        self.assertRegex(spec["python_image"], r"@sha256:[0-9a-f]{64}$")


class TestDraw(unittest.TestCase):
    def test_deterministic_and_in_range(self):
        for seed in range(200):
            d = run.draw(seed)
            self.assertEqual(d, run.draw(seed))
            self.assertTrue(1 <= d["N"] <= 30 and 0 <= d["M"] <= 40 and d["k"] in (1, 4), d)

    def test_draws_vary(self):
        self.assertGreater(len({tuple(run.draw(s).values()) for s in range(50)}), 30)


class TestLoadGate(unittest.TestCase):
    def test_waits_while_load_above_threshold(self):
        loads, slept = iter([12.0, 11.0, 9.5]), []
        rec = run.load_gate(getload=lambda: (next(loads), 0, 0), sleep=slept.append, limit=10)
        self.assertEqual((rec["waits"], rec["load1"]), (2, 9.5))
        self.assertEqual(len(slept), 2)

    def test_gives_up_after_max_waits(self):
        with self.assertRaises(SystemExit):
            run.load_gate(getload=lambda: (20.0, 0, 0), sleep=lambda s: None, limit=10, max_waits=3)


class TestIsolation(unittest.TestCase):
    def test_container_args_are_limited_and_prefixed(self):
        a = run.docker_run_args("r24-x", "img", memory="256m")
        self.assertEqual(a[:4], ["docker", "run", "-d", "--name"])
        self.assertTrue(a[4].startswith("r24-"))
        for flag in ("--cpus", "--memory", "--pids-limit", "--cap-drop"):
            self.assertIn(flag, a)
        self.assertEqual(a[a.index("--network") + 1], run.NET)

    def test_name_without_prefix_rejected(self):
        with self.assertRaises(ValueError):
            run.docker_run_args("wazuh", "img")

    def test_memory_capped_at_1g(self):
        with self.assertRaises(ValueError):
            run.docker_run_args("r24-x", "img", memory="2g")

    def test_network_create_is_internal(self):
        self.assertIn("--internal", run.network_create_args())


if __name__ == "__main__":
    unittest.main()
