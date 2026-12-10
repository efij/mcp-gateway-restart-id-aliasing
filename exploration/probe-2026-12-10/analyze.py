"""Join analysis for one probe run dir. Usage: python3 -I analyze.py <run_dir> [...]
Pre-crash lines = the first lines of gw-all.log that were already in gw-pre.log (captured
after the kill, before restart). Post-crash = the rest. A cross-incarnation id match is wrong
by construction: the two processes served disjoint driver phases (A before, B after).
Prints one JSON object per run."""
import json, sys


def lines(p):
    out = []
    for l in open(p, errors="replace"):
        try:
            d = json.loads(l)
        except ValueError:
            continue
        if isinstance(d, dict):
            out.append(d)
    return out


def analyze(r):
    allv, pre_n = lines(f"{r}/gw-all.log"), len(lines(f"{r}/gw-pre.log"))
    pre, post = allv[:pre_n], allv[pre_n:]
    acc = lambda xs: [d for d in xs if d.get("scope") == "request" and "request.id" in d]
    ids = lambda xs: {d["request.id"] for d in xs if "request.id" in d}
    pre_acc, post_acc = acc(pre), acc(post)
    pre_acc_ids, pre_any_ids = ids(pre_acc), ids(pre)
    # J1: id-only join of each post-crash access line against pre-crash records
    j1 = [d for d in post_acc if d["request.id"] in pre_any_ids]
    # J2: unique-but-wrong. Pre-crash events carry id k but no pre-crash access line has k, so
    # joining those events to "their" access line by request.id returns exactly one line: a
    # post-crash one. No duplicate warns the investigator.
    j2 = [d for d in post_acc if d["request.id"] in pre_any_ids - pre_acc_ids]
    key = lambda d: (d.get("mcp.session.id"), d["request.id"])
    stub = [json.loads(l) for l in open(f"{r}/stub.jsonl")]
    drv = [json.loads(l) for l in open(f"{r}/driver.jsonl")]
    failed = [x["call_uid"] for x in drv if not x["ok"]]
    executed = {s["call_uid"] for s in stub}
    return {
        "run": r.rstrip("/").split("/")[-1],
        "pre_lines": len(pre), "post_lines": len(post),
        "pre_access": len(pre_acc), "post_access": len(post_acc),
        "pre_ids_max": max(pre_any_ids, default=None), "post_access_ids_min": min(ids(post_acc), default=None),
        "colliding_ids": len(pre_any_ids & ids(post_acc)),
        "j1_post_access_joined_to_precrash": len(j1),
        "j1_tools_call": sum(d.get("mcp.method.name") == "tools/call" for d in j1),
        "j2_unique_wrong": [{"request.id": d["request.id"], "method": d.get("mcp.method.name"),
                             "time": d.get("time")} for d in j2],
        "compound_session_request_collisions": len({key(d) for d in pre_acc} & {key(d) for d in post_acc}),
        "lines_with_trace_id": sum("trace.id" in d for d in allv),
        "connection_id_collisions": len({d.get("connection.id") for d in pre if "connection.id" in d}
                                        & {d.get("connection.id") for d in post_acc}),
        "driver_failed": failed,
        "failed_but_executed_upstream": [u for u in failed if u in executed],
        "stub_calls": len(stub), "driver_ok": sum(x["ok"] for x in drv),
    }


if __name__ == "__main__":
    for r in sys.argv[1:]:
        print(json.dumps(analyze(r)))
