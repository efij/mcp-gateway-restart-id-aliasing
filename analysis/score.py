"""Join and loss scorers for one run directory (runs/raw/<run_id>/). Definitions: docs/protocol.md section 3.
Usage: python3 -I analysis/score.py <run_dir> [...]   (prints one JSON object per run)

Ground truth for pre/post: the first len(gw-pre.log) lines of gw-all.log were written before
the restart (gw-pre.log is captured after the signal, before the start). The stub oracle
(stub.jsonl) lists every executed call; its call_uid carries the driver phase (A or B).
J1 id-only, ambiguous: post access lines whose id also appears on a pre line.
J2 id-only, unique-but-wrong: an in-flight id (on pre lines, on no pre access line) for which
   the lookup over all access lines returns exactly one line, from a session other than the
   in-flight call's session (its request header, else the driver record).
J3 (session id, request id): post access lines whose pair matches a pre access line.
J4a (incarnation from restart lines, id); J4b id lookup kept to lines starting within TAU of
   the in-flight call's first event. Every join runs for request.id and for connection.id."""
import json, os, re, sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import parsers  # noqa: E402

TAU = 1.0  # seconds, protocol section 3
# log configs that write no per-call line at all: ContextForge default LOG_LEVEL is ERROR
# (config_sections.py:92), so its loss is a configuration fact, never written-but-lost (protocol 3)
NO_PER_CALL_LINE = {("cf", "default")}
LEAK = re.compile(r"(request|connection|correlation)[-_.]?id|traceparent|tracestate", re.I)


def _ids(xs):  # numeric ids in numeric order, string ids (uuid) after them
    return sorted(xs, key=lambda v: (isinstance(v, str), v))


def _read(path):
    with open(path, errors="replace") as f:
        return f.read().splitlines()


def _jsonl(path):
    return [json.loads(l) for l in _read(path) if l.strip()] if os.path.exists(path) else []


def leak_headers(headers):
    return sorted(k.lower() for k in headers if LEAK.search(k))


def _calls(events):
    return [e for e in events if e["kind"] == "access" and e["method"] == "tools/call"]


def _joins(ev, pre_n, key, driver_session):
    """J1 to J4b and D1 to D4 for one id field (key = "id" or "conn")."""
    pre = [e for e in ev if e["n"] < pre_n]
    post_acc = [e for e in ev if e["n"] >= pre_n and e["kind"] == "access" and e[key] is not None]
    acc = [e for e in ev if e["kind"] == "access" and e[key] is not None]
    pre_acc_ids = {e[key] for e in pre if e["kind"] == "access" and e[key] is not None}
    pre_ids = {e[key] for e in pre if e[key] is not None}
    inflight = pre_ids - pre_acc_ids
    pre_pairs = {(e["session"], e[key]) for e in pre if e["kind"] == "access" and e["session"] is not None}
    starts = [e for e in ev if e["kind"] == "start"]
    j2, dis = [], {c: {"available": 0, "exposes": 0} for c in ("D1", "D2", "D3", "D4")}
    first, timed = {}, True
    for i in _ids(inflight):
        mine = [e for e in pre if e[key] == i]
        f, l = mine[0], mine[-1]
        first[i] = f
        timed &= f["t"] is not None
        hits = [e for e in acc if e[key] == i]
        hdr = next((e["hdr_session"] for e in mine if e["hdr_session"]), None)
        own = hdr or driver_session
        if len(hits) != 1 or hits[0]["n"] < pre_n or (own is not None and own == hits[0]["session"]):
            continue
        b = hits[0]
        j2.append(i)
        restart_t = next((s["t"] for s in reversed(starts) if s["n"] < b["n"]), None)
        b_start = None if b["t"] is None or b["dur"] is None else b["t"] - b["dur"]
        checks = {
            "D1": None if hdr is None else hdr != b["session"],
            "D2": None if b_start is None or f["t"] is None else
                  b_start > f["t"] + TAU or (restart_t is not None and b_start > restart_t),
            "D3": any(l["n"] < s["n"] < b["n"] for s in starts),
            "D4": None if b["t"] is None or f["t"] is None else b["t"] < f["t"],
        }
        for c, v in checks.items():
            dis[c]["available"] += v is not None
            dis[c]["exposes"] += bool(v)
    dis["n"] = len(j2)
    infl_keys = {(e["inc"], e[key]) for e in pre if e[key] in inflight}
    j4b = sum(1 for e in post_acc if e[key] in first and e["t"] is not None and first[e[key]]["t"] is not None
              and first[e[key]]["t"] <= e["t"] - (e["dur"] or 0) <= first[e[key]]["t"] + TAU)
    return {
        "j1_post_access_matching_pre_id": sum(e[key] in pre_ids for e in post_acc),
        "j1_access": sum(e[key] in pre_acc_ids for e in post_acc),
        "j1_tools_call": sum(e[key] in pre_ids and e["method"] == "tools/call" for e in post_acc),
        "j2_ids": j2,
        "j3_session_id_collisions": sum((e["session"], e[key]) in pre_pairs for e in post_acc),
        "j4a_wrong": sum((e["inc"], e[key]) in infl_keys for e in post_acc),
        "j4b_wrong": j4b if timed else None,
        "disamb": dis, "_inflight": inflight,
    }


def _loss(gw, ev, pre_n, stub, driver, t_signal, log=None):
    pre = [e for e in ev if e["n"] < pre_n]
    post = [e for e in ev if e["n"] >= pre_n]
    ex_pre, ex_post = sum("-A-" in u for u in stub), sum("-B-" in u for u in stub)
    lg_pre, lg_post = len(_calls(pre)), len(_calls(post))
    r = {"executed_pre": ex_pre, "executed_post": ex_post, "logged_pre": lg_pre, "logged_post": lg_post,
         "loss_pre": max(0, ex_pre - lg_pre), "extra_pre": max(0, lg_pre - ex_pre),
         "loss_post": max(0, ex_post - lg_post), "extra_post": max(0, lg_post - ex_post)}
    r["no_per_call_line"] = (gw, log) in NO_PER_CALL_LINE
    r["config_no_line_pre"] = r["loss_pre"] if r["no_per_call_line"] else 0
    r["config_no_line_post"] = r["loss_post"] if r["no_per_call_line"] else 0
    if r["no_per_call_line"]:  # no line exists to be written or lost
        r["written_but_lost_pre"] = 0
    elif parsers.WRITE_AT[gw] == "completion":  # only calls that completed before the signal were due a line
        done = sum(1 for x in driver if x.get("phase") == "A" and x.get("ok")
                   and (t_signal is None or x.get("t_done", 0) < t_signal))
        r["written_but_lost_pre"] = min(r["loss_pre"], max(0, done - lg_pre))
    else:  # line written before the forward: every executed call was due a line
        r["written_but_lost_pre"] = r["loss_pre"]
    r["never_written_pre"] = r["loss_pre"] - r["written_but_lost_pre"] - r["config_no_line_pre"]
    r["loss_and_extra"] = (r["loss_pre"] + r["loss_post"]) > 0 and (r["extra_pre"] + r["extra_post"]) > 0
    ends = sum(e["kind"] == "end" for e in ev)
    r["missing_completions"] = None if parsers.WRITE_AT[gw] == "completion" else max(0, len(_calls(ev)) - ends)
    return r


def _sink(gw, lines):
    ev = parsers.parse(gw, lines)
    return {"restart_lines": sum(e["kind"] == "start" for e in ev),
            "timestamped": bool(ev) and all(e["t"] is not None for e in ev), "calls": len(_calls(ev))}


def _core(gw, meta, lines, pre_n, stub, driver):
    ev = parsers.parse(gw, lines)
    inc = 0
    for e in ev:  # incarnation index from restart lines, as an investigator would split
        inc += e["kind"] == "start"
        e["inc"] = inc
    sess = next((x.get("session") for x in driver if x.get("phase") == "A" and x.get("session")), None)
    r = {"restart_lines": sum(e["kind"] == "start" for e in ev),
         "pre_access": sum(e["kind"] == "access" for e in ev if e["n"] < pre_n),
         "post_access": sum(e["kind"] == "access" for e in ev if e["n"] >= pre_n)}
    r.update(_joins(ev, pre_n, "id", sess))
    r["conn"] = _joins(ev, pre_n, "conn", sess)
    r["conn"].pop("_inflight")
    r.update(_loss(gw, ev, pre_n, stub, driver, meta.get("t", {}).get("signal"), meta.get("log")))
    r["_first_pre_call"] = next((e["n"] for e in _calls(ev) if e["n"] < pre_n), None)
    return r


def mechanism_rule(meta, log_inflight, observed_j2, post_requests_observed):
    """Draw-only prediction (protocol section 4, R2-5): in-flight ids N+3..N+2+k; J2 predicted for
    those <= M+2 at a config that tags pre-crash events with the id (global debug), SIGKILL arm.
    SIGTERM arm: no draw-only prediction (predicted and concordant None): whether a force-terminated
    call's access line is written races process exit (docs/protocol.md pre-pilot decision a)."""
    d = meta["draw"]
    k = d.get("k_applied", d["k"])
    post_requests = d["M"] + 2  # initialize + notifications/initialized + M calls
    draw_ids = list(range(d["N"] + 3, d["N"] + 3 + k))
    reach = [i for i in draw_ids if i <= post_requests]
    predicted = None if meta.get("arm") == "term" else (
        reach if meta.get("log") == "debug" and meta.get("arm") == "kill" else [])
    return {"draw_inflight_ids": draw_ids, "post_requests": post_requests, "draw_reach": reach,
            "predicted_j2": predicted, "observed_j2": observed_j2, "concordant": None if predicted is None else predicted == observed_j2,
            "log_inflight_ids": _ids(log_inflight),
            "post_requests_observed": post_requests_observed, "m2_ok": post_requests_observed == post_requests}


def score(run_dir, meta=None):
    if meta is None:
        with open(os.path.join(run_dir, "run.json")) as f:
            meta = json.load(f)
    gw = meta["gateway"]
    lines, pre_n = _read(os.path.join(run_dir, "gw-all.log")), len(_read(os.path.join(run_dir, "gw-pre.log")))
    stub = [x["call_uid"] for x in _jsonl(os.path.join(run_dir, "stub.jsonl"))]
    driver = _jsonl(os.path.join(run_dir, "driver.jsonl"))
    r = _core(gw, meta, lines, pre_n, stub, driver)
    inflight = r.pop("_inflight")
    if gw == "agw":  # agentgateway numbers requests from 1 per process (telemetry.rs:45-46,:73-77)
        r["rule"] = mechanism_rule(meta, inflight, r["j2_ids"], r["post_access"])
    # positive control: drop one known pre per-call line; the loss scorer must see one more loss
    drop = r.pop("_first_pre_call")
    if drop is None:
        r["positive_control_ok"] = None
    else:
        c = _core(gw, meta, lines[:drop] + lines[drop + 1:], pre_n - 1, stub, driver)
        r["positive_control_ok"] = (c["loss_pre"] - c["extra_pre"]) == (r["loss_pre"] - r["extra_pre"]) + 1
    flog = os.path.join(run_dir, "gwlog", "gw-file.log")
    r["sinks"] = {"docker_logs": _sink(gw, lines), "file": _sink(gw, _read(flog)) if os.path.exists(flog) else None}
    reqs = _jsonl(os.path.join(run_dir, "stub-requests.jsonl")) or _jsonl(os.path.join(run_dir, "stub.jsonl"))
    mpath = os.path.join(run_dir, "metrics.txt")
    r["leak"] = {
        "upstream_headers": sorted({h for x in reqs for h in leak_headers(x.get("headers", {}))}),
        "response_headers": sorted({h for x in driver for h in leak_headers(x.get("resp_headers") or {})}),
        "metrics": bool(re.search(r"(request|connection)[._]id", "\n".join(_read(mpath)))) if os.path.exists(mpath) else None,
    }
    return dict({"run": os.path.basename(os.path.normpath(run_dir)), "cell": meta.get("cell"),
                 "gateway": gw, "arm": meta.get("arm"), "draw": meta["draw"]}, **r)


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(json.dumps(score(d), default=str))
