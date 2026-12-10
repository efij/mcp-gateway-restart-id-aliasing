"""Batch runner for the pilot and the confirmatory matrix (docs/protocol.md sections 7, 10, 11, 12).
Usage: python3 -I harness/batch.py --phase pilot|confirm --raw <dir> [--n N] [--cells c1,c2]
       python3 -I harness/batch.py --manifest <dir> [<dir> ...]   (CSV of every run.json to stdout)
Cells run round robin, one draw each per round. A draw that fails or is excluded (section 10) is
replaced by the next draw index of its cell; three consecutive failures stop the cell (section 12).
Every attempt is appended to <raw>/batch-log.jsonl, so failed draws stay listed (intention to test)."""
import argparse, csv, glob, json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness import run  # noqa: E402

MAX_EXTRA = 10  # replacement draws allowed per cell beyond n before the cell is logged as failed


def _count(path, tag):
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        return sum(tag in json.loads(l).get("call_uid", "") for l in f if l.strip())


def validity(run_dir, rec):
    """(valid, reason). Exclusions decided before scoring, never on a J or loss value (protocol 10)."""
    if not rec.get("status", "").startswith("ok"):
        return False, rec.get("status", "no run.json")
    for name in ("gw-pre.log", "gw-all.log", "stub.jsonl", "driver.jsonl"):
        p = os.path.join(run_dir, name)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            return False, f"capture missing or empty: {name}"
    d = rec["draw"]
    a, b = _count(os.path.join(run_dir, "stub.jsonl"), "-A-"), _count(os.path.join(run_dir, "stub.jsonl"), "-B-")
    if a != d["N"] + d["k_applied"]:
        return False, f"phase A executed {a}, expected {d['N'] + d['k_applied']}"
    if b != d["M"]:
        return False, f"phase B executed {b}, expected {d['M']}"
    return True, "valid"


def targets(spec, phase, n=None):
    cells = run.all_cells(spec)
    if n is not None:
        return {c: n for c in cells}
    frozen = spec["n"]
    return {c: frozen["primary"] if c in spec["primary"] else frozen["secondary"] for c in cells}


def plan_step(state, target, max_extra=MAX_EXTRA):
    """Cells that still run in this round: below target, fewer than 3 consecutive failures,
    attempts within target + max_extra."""
    return [c for c, s in state.items() if s["valid"] < target[c] and s["consec_fail"] < 3
            and s["next"] < target[c] + max_extra]


def apply_result(s, ok, why):
    """Update one cell's state. A draw the load gate never started is not a draw: it is retried
    with the same index and does not count toward the 3-failure stop (protocol 12)."""
    if "run not started" in why:
        return
    s["valid"] += ok
    s["consec_fail"] = 0 if ok else s["consec_fail"] + 1
    s["next"] += 1


def run_one(cell, index, phase, raw):
    env = dict(os.environ, R24_RAW=raw)
    p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "harness", "run.py"), "--cell", cell,
                        "--draw", str(index), "--phase", phase], capture_output=True, text=True, env=env)
    try:
        out = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None, {"status": f"failed: run.py exit {p.returncode}: {p.stderr.strip()[-400:]}"}
    with open(os.path.join(out["dir"], "run.json")) as f:
        return out["dir"], json.load(f)


def batch(phase, raw, target):
    os.makedirs(raw, exist_ok=True)
    state = {c: {"next": 0, "valid": 0, "consec_fail": 0} for c in target}
    log = os.path.join(raw, "batch-log.jsonl")
    while cells := plan_step(state, target):
        for c in cells:
            s = state[c]
            d, rec = run_one(c, s["next"], phase, raw)
            ok, why = validity(d, rec) if d else (False, rec["status"])
            row = {"cell": c, "index": s["next"], "run_id": rec.get("run_id"), "valid": ok, "reason": why,
                   "runtime_s": round(rec["t"]["end"] - rec["t"]["start"], 1) if "t" in rec else None,
                   "load1": rec.get("load", {}).get("load1"), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            apply_result(s, ok, why)
            with open(log, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(json.dumps(row), flush=True)
            if s["consec_fail"] >= 3:
                print(json.dumps({"cell": c, "stopped": "3 consecutive failures (protocol 12)"}), flush=True)
    summary = {c: dict(s, target=target[c], complete=s["valid"] >= target[c]) for c, s in state.items()}
    with open(os.path.join(raw, "batch-summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    return summary


FIELDS = ["run_id", "cell", "phase", "index", "seed", "N", "M", "k", "k_applied", "status", "valid", "reason",
          "load1", "load_waits", "t_start", "t_end", "runtime_s", "commit", "dirty", "protocol_sha256",
          "gateway_image", "gateway_image_id", "python_image"]


def manifest_rows(dirs):
    for d in sorted(dirs):
        with open(os.path.join(d, "run.json")) as f:
            r = json.load(f)
        ok, why = validity(d, r)
        iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
        yield {"run_id": r["run_id"], "cell": r["cell"], "phase": r["phase"], "index": r["index"], "seed": r["seed"],
               **{k: r["draw"][k] for k in ("N", "M", "k", "k_applied")}, "status": r["status"], "valid": ok,
               "reason": why, "load1": r["load"]["load1"], "load_waits": r["load"]["waits"],
               "t_start": iso(r["t"]["start"]), "t_end": iso(r["t"]["end"]),
               "runtime_s": round(r["t"]["end"] - r["t"]["start"], 1), "commit": r["commit"]["sha"],
               "dirty": r["commit"]["dirty"], "protocol_sha256": r["protocol_sha256"],
               "gateway_image": r["images"]["gateway"], "gateway_image_id": r["images"].get("gateway_image_id"),
               "python_image": r["images"]["python"]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["pilot", "confirm"])
    ap.add_argument("--raw")
    ap.add_argument("--n", type=int, help="draws per cell (pilot); default: frozen n from cells.json")
    ap.add_argument("--cells", help="comma-separated subset")
    ap.add_argument("--manifest", nargs="+")
    a = ap.parse_args()
    if a.manifest:
        w = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(manifest_rows([os.path.dirname(p) for d in a.manifest for p in glob.glob(os.path.join(d, "*", "run.json"))]))
    else:
        if not (a.phase and a.raw):
            ap.error("--phase and --raw are required")
        t = targets(run.load_cells(), a.phase, a.n)
        if a.cells:
            t = {c: v for c, v in t.items() if c in a.cells.split(",")}
        print(json.dumps(batch(a.phase, os.path.abspath(a.raw), t)))
