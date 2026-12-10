"""Join and loss scorers for one run directory (runs/raw/<run_id>/).
Usage: python3 -I analysis/score.py <run_dir> [...]   (prints one JSON object per run)

Ground truth for pre/post: the first len(gw-pre.log) lines of gw-all.log were written before
the restart (gw-pre.log is captured after the signal, before the start). The stub oracle
(stub.jsonl) lists every executed call; its call_uid carries the driver phase (A or B).
J1 id-only, ambiguous: post access lines whose id also appears on a pre line.
J2 id-only, unique-but-wrong: post access lines whose id appears on pre lines that have no
   pre access line (an in-flight call's events), so an id join returns one wrong line.
J3 (session id, request id): post access lines whose pair matches a pre access line.
J4 incarnation-aware: J2 with the key (incarnation from restart lines, id)."""
import json, os, sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import parsers  # noqa: E402


def _ids(xs):  # numeric ids in numeric order, string ids (uuid) after them
    return sorted(xs, key=lambda v: (isinstance(v, str), v))


def _read(path):
    with open(path, errors="replace") as f:
        return f.read().splitlines()


def mechanism_rule(inflight_ids, post_requests, observed_j2):
    """Pre-registered rule (plan RV1): J2 occurs for in-flight id i iff the post-restart
    request count reaches i and a pre-crash event tagged i exists without an access line."""
    predicted = sorted(i for i in inflight_ids if isinstance(i, int) and i <= post_requests)
    return {"inflight_ids": _ids(inflight_ids), "post_requests": post_requests,
            "predicted_j2": predicted, "observed_j2": observed_j2, "concordant": predicted == observed_j2}


def _calls(events):
    return [e for e in events if e["kind"] == "access" and e["method"] == "tools/call"]


def _core(gateway, lines, pre_n, stub_uids):
    ev = parsers.parse(gateway, lines)
    inc = 0
    for e in ev:  # incarnation index from restart lines, as an investigator would split
        inc += e["kind"] == "start"
        e["inc"] = inc
    pre = [e for e in ev if e["n"] < pre_n]
    post = [e for e in ev if e["n"] >= pre_n]
    pre_acc = [e for e in pre if e["kind"] == "access"]
    post_acc = [e for e in post if e["kind"] == "access" and e["id"] is not None]
    pre_ids = {e["id"] for e in pre if e["id"] is not None}
    pre_acc_ids = {e["id"] for e in pre_acc if e["id"] is not None}
    inflight = pre_ids - pre_acc_ids
    inflight_keys = {(e["inc"], e["id"]) for e in pre if e["id"] in inflight}
    pre_pairs = {(e["session"], e["id"]) for e in pre_acc if e["session"] is not None}
    j2 = [e for e in post_acc if e["id"] in inflight]
    ex_pre = sum("-A-" in u for u in stub_uids)
    ex_post = sum("-B-" in u for u in stub_uids)
    lg_pre, lg_post = len(_calls(pre)), len(_calls(post))
    return {
        "restart_lines": sum(e["kind"] == "start" for e in ev),
        "pre_access": len(pre_acc), "post_access": len([e for e in post if e["kind"] == "access"]),
        "j1_post_access_matching_pre_id": sum(e["id"] in pre_ids for e in post_acc),
        "j1_tools_call": sum(e["id"] in pre_ids and e["method"] == "tools/call" for e in post_acc),
        "j2_ids": _ids({e["id"] for e in j2}),
        "j2_lines": len(j2),
        "j3_session_id_collisions": sum((e["session"], e["id"]) in pre_pairs for e in post_acc),
        "j4_wrong": sum((e["inc"], e["id"]) in inflight_keys for e in post_acc),
        "executed_pre": ex_pre, "executed_post": ex_post, "logged_pre": lg_pre, "logged_post": lg_post,
        "loss_pre": max(0, ex_pre - lg_pre), "extra_pre": max(0, lg_pre - ex_pre),
        "loss_post": max(0, ex_post - lg_post), "extra_post": max(0, lg_post - ex_post),
        "completions_logged": sum(e["kind"] == "end" for e in ev),
        "_inflight": inflight, "_first_pre_call": next((e["n"] for e in _calls(pre)), None),
    }


def score(run_dir, meta=None):
    if meta is None:
        with open(os.path.join(run_dir, "run.json")) as f:
            meta = json.load(f)
    gw, draw = meta["gateway"], meta["draw"]
    lines, pre_n = _read(os.path.join(run_dir, "gw-all.log")), len(_read(os.path.join(run_dir, "gw-pre.log")))
    stub = [json.loads(l)["call_uid"] for l in _read(os.path.join(run_dir, "stub.jsonl")) if l.strip()]
    r = _core(gw, lines, pre_n, stub)
    post_requests = draw["M"] + 2  # initialize + notifications/initialized + M calls
    r["rule"] = mechanism_rule(r.pop("_inflight"), post_requests, r["j2_ids"])
    if gw == "agw":  # agentgateway numbers requests from 1 per process (telemetry.rs:45-46,:73-77)
        k = draw.get("k_applied", draw["k"])
        r["rule"]["draw_inflight_ids"] = list(range(draw["N"] + 3, draw["N"] + 3 + k))
        r["rule"]["draw_reach"] = [i for i in r["rule"]["draw_inflight_ids"] if i <= post_requests]
    # positive control: drop one known pre per-call line; the loss scorer must see one more loss
    drop = r.pop("_first_pre_call")
    if drop is None:
        r["positive_control_ok"] = None
    else:
        c = _core(gw, lines[:drop] + lines[drop + 1:], pre_n - 1, stub)
        r["positive_control_ok"] = (c["loss_pre"] - c["extra_pre"]) == (r["loss_pre"] - r["extra_pre"]) + 1
    flog = os.path.join(run_dir, "gwlog", "gw-file.log")
    r["capture"] = None if not os.path.exists(flog) else {
        "docker_logs_calls": len(_calls(parsers.parse(gw, lines))),
        "file_calls": len(_calls(parsers.parse(gw, _read(flog))))}
    return dict({"run": os.path.basename(os.path.normpath(run_dir)), "cell": meta.get("cell"),
                 "gateway": gw, "arm": meta.get("arm"), "draw": draw}, **r)


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(json.dumps(score(d), default=str))
