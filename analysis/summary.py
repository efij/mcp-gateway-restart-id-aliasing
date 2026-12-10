"""Per-cell counts over scored runs (one JSON object per line from score.py), for valid draws only.
Usage: python3 -I analysis/summary.py <scores.jsonl> [<manifest.csv>]   (JSON to stdout)
With a manifest, runs whose manifest row is not valid are left out and counted as failed."""
import csv, json, sys
from collections import defaultdict


def _add(acc, key, v):
    acc[key] = acc.get(key, 0) + (v or 0)


def summarize(scores, valid=None):
    cells = defaultdict(dict)
    for s in scores:
        c = cells[s["cell"]]
        if valid is not None and not valid.get(s["run"], False):
            _add(c, "failed", 1)
            continue
        _add(c, "valid", 1)
        for k in ("loss_pre", "loss_post", "extra_pre", "extra_post", "never_written_pre", "written_but_lost_pre",
                  "config_no_line_pre", "config_no_line_post", "missing_completions", "j1_access",
                  "j3_session_id_collisions", "j4a_wrong", "j4b_wrong"):
            _add(c, k, s.get(k))
        _add(c, "draws_loss_pre_gt0", s["loss_pre"] > 0)
        _add(c, "draws_loss_and_extra", s["loss_and_extra"])
        _add(c, "draws_j1_access_gt0", s["j1_access"] > 0)
        _add(c, "j2_ids_request", len(s["j2_ids"]))
        _add(c, "draws_j2_request", bool(s["j2_ids"]))
        _add(c, "j2_ids_connection", len(s["conn"]["j2_ids"]))
        _add(c, "positive_control_ok", s["positive_control_ok"] is True)
        _add(c, "positive_control_na", s["positive_control_ok"] is None)
        _add(c, "inflight_k", s["draw"].get("k_applied", 0))
        for d in ("D1", "D2", "D3", "D4"):
            _add(c, f"{d}_available", s["disamb"][d]["available"])
            _add(c, f"{d}_exposes", s["disamb"][d]["exposes"])
        r = s.get("rule")
        if r:
            _add(c, "m2_ok", r["m2_ok"])
            _add(c, "predicted_j2_ids", len(r["predicted_j2"] or []))
            if r["concordant"] is not None and r["m2_ok"]:
                _add(c, "concordance_n", 1)
                _add(c, "concordant", r["concordant"])
        c.setdefault("restart_lines_docker", set()).add(s["sinks"]["docker_logs"]["restart_lines"])
        c.setdefault("leak_upstream", set()).update(s["leak"]["upstream_headers"])
        c.setdefault("leak_response", set()).update(s["leak"]["response_headers"])
        _add(c, "metrics_id_present", s["leak"]["metrics"] is True)
    return {k: {f: sorted(v) if isinstance(v, set) else v for f, v in c.items()} for k, c in sorted(cells.items())}


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        scores = [json.loads(l) for l in f if l.strip()]
    valid = None
    if len(sys.argv) > 2:
        with open(sys.argv[2]) as f:
            valid = {r["run_id"]: r["valid"] == "True" for r in csv.DictReader(f)}
    print(json.dumps(summarize(scores, valid), indent=1))
