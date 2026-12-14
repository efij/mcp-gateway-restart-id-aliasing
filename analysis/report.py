"""R7 report over the frozen scorers' output. Definitions: docs/protocol.md; this file adds no definition.
Usage: python3 -I analysis/report.py <runs_dir> <scores.jsonl> <manifest.csv> <summary.json> <out_dir>
Writes stats.json (endpoints with Wilson 95% intervals), metrics.csv (one row per cell), sensitivity.json,
results.md (tables) and two SVG figures. Output is deterministic: same inputs, same bytes."""
import csv, json, math, os, statistics, sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import parsers, score  # noqa: E402

Z = 1.959963984540054
Z2 = Z * Z


def wilson(x, n):
    """Wilson score 95% interval for x of n (protocol section 9); None when n is 0."""
    if n == 0:
        return None
    p = x / n
    c = (p + Z2 / (2 * n)) / (1 + Z2 / n)
    h = Z * math.sqrt(p * (1 - p) / n + Z2 / (4 * n * n)) / (1 + Z2 / n)
    return [round(max(0.0, c - h), 6), round(min(1.0, c + h), 6)]


def prop(x, n):
    return {"x": x, "n": n, "wilson95": wilson(x, n)}


def _rows(scores, cell):
    return [s for s in scores if s["cell"] == cell]


def reissue(run_dir, s):
    """For each J2 id i: rank of the bound access line among post-restart access lines by start time
    (the rule says it is the i-th post-restart request), and seconds from the restart line to it."""
    with open(os.path.join(run_dir, "gw-all.log"), errors="replace") as f:
        lines = f.read().splitlines()
    with open(os.path.join(run_dir, "gw-pre.log"), errors="replace") as f:
        pre_n = len(f.read().splitlines())
    ev = parsers.parse("agw", lines)
    restart = [e for e in ev if e["kind"] == "start" and e["n"] >= pre_n]
    post = sorted((e["t"] - (e["dur"] or 0), e["id"]) for e in ev if e["kind"] == "access" and e["n"] >= pre_n)
    out = []
    for i in s["j2_ids"]:
        rank = next(r for r, (_, rid) in enumerate(post, 1) if rid == i)
        t0 = restart[-1]["t"]
        span = post[-1][0] - post[0][0]
        out.append({"run": s["run"], "id": i, "rank": rank, "seconds_after_restart": round(post[rank - 1][0] - t0, 3),
                    "post_rate_per_s": round((len(post) - 1) / span, 2) if span > 0 else None})
    return out


def stats(scores, manifest, runs_dir):
    st = {"valid_draws": sum(r["valid"] == "True" for r in manifest), "attempts": len(manifest)}
    info, dbg = _rows(scores, "agw.info.kill"), _rows(scores, "agw.debug.kill")
    st["H-info"] = {
        "cell": "agw.info.kill",
        "draws_j2_zero_request": prop(sum(not s["j2_ids"] for s in info), len(info)),
        "draws_j2_zero_connection": prop(sum(not s["conn"]["j2_ids"] for s in info), len(info)),
        "draws_j1_access_gt0": prop(sum(s["j1_access"] > 0 for s in info), len(info)),
        "draws_j1_access_eq_min_N_M_plus_2": prop(
            sum(s["j1_access"] == min(s["draw"]["N"], s["draw"]["M"]) + 2 for s in info), len(info)),
        "j1_access_total": sum(s["j1_access"] for s in info),
        "j1_access_connection_total": sum(s["conn"]["j1_access"] for s in info),
    }
    conc = [s for s in dbg if s["rule"]["m2_ok"] and s["rule"]["concordant"] is not None]
    mism = sum(not s["rule"]["concordant"] for s in conc)
    st["H-alias"] = {
        "cell": "agw.debug.kill", "qualifier": "at global debug",
        "concordant": prop(len(conc) - mism, len(conc)), "mismatch": prop(mism, len(conc)),
        "j2_ids_observed": sum(len(s["j2_ids"]) for s in dbg),
        "j2_ids_predicted": sum(len(s["rule"]["predicted_j2"]) for s in dbg),
        "draws_with_j2": sum(bool(s["j2_ids"]) for s in dbg),
        "connection_id_equals_request_id_j2": sum(s["conn"]["j2_ids"] == s["j2_ids"] for s in dbg),
        "inflight_calls": sum(s["draw"]["k_applied"] for s in dbg),
    }
    n_wb = sum(s["disamb"]["n"] for s in dbg)
    st["H-disamb"] = {"wrong_bindings": n_wb, **{
        d: {"available": prop(sum(s["disamb"][d]["available"] for s in dbg), n_wb),
            "exposes": prop(sum(s["disamb"][d]["exposes"] for s in dbg), n_wb)} for d in ("D1", "D2", "D3", "D4")}}
    st["H-loss"] = {}
    for c in sorted({s["cell"] for s in scores}):
        rs = _rows(scores, c)
        k = sum(s["draw"]["k_applied"] for s in rs)
        lost = sum(s["loss_pre"] for s in rs)
        st["H-loss"][c] = {
            "draws": len(rs), "inflight_calls": k,
            "loss_pre": lost, "loss_post": sum(s["loss_post"] for s in rs),
            "extra_pre": sum(s["extra_pre"] for s in rs), "extra_post": sum(s["extra_post"] for s in rs),
            "never_written_pre": sum(s["never_written_pre"] for s in rs),
            "written_but_lost_pre": sum(s["written_but_lost_pre"] for s in rs),
            "config_no_line": sum(s["config_no_line_pre"] + s["config_no_line_post"] for s in rs),
            "missing_completions": None if rs[0]["missing_completions"] is None else sum(s["missing_completions"] for s in rs),
            "draws_loss_and_extra": sum(s["loss_and_extra"] for s in rs),
            "inflight_lost_share": None if rs[0]["no_per_call_line"] or k == 0 else prop(lost, k),
        }
    st["H-sinks"], st["H-leak"] = {}, {}
    for gw in ("agw", "dmg", "cf"):
        rs = [s for s in scores if s["gateway"] == gw]
        st["H-sinks"][gw] = {sink: {
            "draws_with_sink": sum(s["sinks"][sink] is not None for s in rs),
            "draws_restart_lines_as_arm": sum(s["sinks"][sink] is not None and s["sinks"][sink]["restart_lines"] ==
                                              (1 if s["arm"] == "none" else 2) for s in rs),
            "draws_timestamped": sum(bool(s["sinks"][sink] and s["sinks"][sink]["timestamped"]) for s in rs),
        } for sink in ("docker_logs", "file")}
        st["H-leak"][gw] = {
            "upstream_headers": sorted({h for s in rs for h in s["leak"]["upstream_headers"]}),
            "response_headers": sorted({h for s in rs for h in s["leak"]["response_headers"]}),
            "draws_metrics_scraped": sum(s["leak"]["metrics"] is not None for s in rs),
            "draws_metrics_with_id": sum(s["leak"]["metrics"] is True for s in rs),
            "trace_sink": "not configured (docs/harness.md)",
        }
    agw = [s for s in scores if s["gateway"] == "agw"]
    st["secondary"] = {c: {"j1_access": sum(s["j1_access"] for s in _rows(scores, c)),
                           "j2_ids": sum(len(s["j2_ids"]) for s in _rows(scores, c)),
                           "j3": sum(s["j3_session_id_collisions"] for s in _rows(scores, c)),
                           "j4a": sum(s["j4a_wrong"] for s in _rows(scores, c)),
                           "j4b": sum(s["j4b_wrong"] or 0 for s in _rows(scores, c))}
                       for c in sorted({s["cell"] for s in agw})}
    st["m2_check"] = prop(sum(s["rule"]["m2_ok"] for s in agw), len(agw))
    rei = [x for s in dbg if s["j2_ids"] for x in reissue(os.path.join(runs_dir, s["run"]), s)]
    st["reissue_derived"] = {"bindings": len(rei), "rank_equals_id": sum(x["rank"] == x["id"] for x in rei),
                             "seconds_after_restart_median": statistics.median(x["seconds_after_restart"] for x in rei) if rei else None,
                             "per_binding": rei}
    return st


def sensitivity(scores, manifest, runs_dir):
    """Not in the frozen protocol; reported next to it. (a) tau 0.5 s and 2 s for J4b and D2; (b) draws with no
    load-gate wait only; (c) k = 1 vs k = 4 (plan H5, descriptive)."""
    out = {"tau": {}}
    dbg = [s for s in scores if s["cell"] in ("agw.debug.kill", "agw.info.kill")]
    keep = score.TAU
    for tau in (0.5, 2.0):
        score.TAU = tau
        rs = [score.score(os.path.join(runs_dir, s["run"])) for s in dbg]
        out["tau"][str(tau)] = {"j4b_wrong": sum(r["j4b_wrong"] or 0 for r in rs),
                                "D2_exposes": sum(r["disamb"]["D2"]["exposes"] for r in rs),
                                "D2_available": sum(r["disamb"]["D2"]["available"] for r in rs)}
    score.TAU = keep
    nowait = {r["run_id"] for r in manifest if r["load_waits"] == "0"}
    d0 = [s for s in scores if s["cell"] == "agw.debug.kill" and s["run"] in nowait]
    out["no_load_wait"] = {"agw.debug.kill_concordant": prop(sum(s["rule"]["concordant"] for s in d0), len(d0)),
                           "kill_cells_lost_of_inflight": {c: [sum(s["loss_pre"] for s in rs), sum(s["draw"]["k_applied"] for s in rs)]
                                                           for c in ("agw.info.kill", "agw.debug.kill", "dmg.logcalls.kill", "cf.info.kill")
                                                           for rs in [[s for s in scores if s["cell"] == c and s["run"] in nowait]]}}
    out["by_k"] = {c: {str(k): {"draws": len(rs), "j2_ids": sum(len(s["j2_ids"]) for s in rs),
                                "loss_pre": sum(s["loss_pre"] for s in rs),
                                "missing_completions": sum(s["missing_completions"] or 0 for s in rs)}
                       for k in (1, 4) for rs in [[s for s in scores if s["cell"] == c and s["draw"]["k"] == k]]}
                   for c in ("agw.info.kill", "agw.debug.kill", "dmg.logcalls.kill", "cf.info.kill")}
    return out


def metrics_rows(summary):
    keys = sorted({k for c in summary.values() for k in c})
    for c, v in summary.items():
        yield {"cell": c, **{k: ";".join(map(str, v[k])) if isinstance(v.get(k), list) else v.get(k, 0) for k in keys}}


CSS = """<style>
.s{fill:#ffffff}.t{fill:#191919}.m{fill:#666666}.g{stroke:#e6e6e6}.a{stroke:#666666}.b1{fill:#257de0}.o1{stroke:#257de0}.b2{fill:#f47230}.o2{stroke:#f47230}
@media (prefers-color-scheme: dark){.s{fill:#191919}.t{fill:#efefef}.m{fill:#9c9c9c}.g{stroke:#333333}.a{stroke:#9c9c9c}.b1{fill:#338ced}.o1{stroke:#338ced}.b2{fill:#e76624}.o2{stroke:#e76624}}
text{font:12px system-ui,-apple-system,Segoe UI,sans-serif}</style>"""


def fig_concordance(scores):
    """Every in-flight call at global debug, SIGKILL: its id (x) against post-restart requests M + 2 (y).
    The rule binds the call (J2) exactly when y >= x; filled = observed J2, ring = not bound."""
    pts = [(i, s["draw"]["M"] + 2, i in s["j2_ids"], s["run"]) for s in scores if s["cell"] == "agw.debug.kill"
           for i in s["rule"]["draw_inflight_ids"]]
    W, H, L, B, T, R = 640, 420, 56, 52, 64, 150
    mx = 45
    X = lambda v: L + (W - L - R) * v / mx
    Y = lambda v: H - B - (H - B - T) * v / mx
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">', CSS,
         '<title id="t">Rule concordance at global debug</title>',
         f'<desc id="d">{len(pts)} in-flight calls in 30 SIGKILL draws of agentgateway at global debug. A call is bound to a '
         'different session\'s line exactly when post-restart requests reach its id.</desc>',
         f'<rect class="s" width="{W}" height="{H}"/>',
         f'<text class="t" x="{L}" y="24" style="font-weight:600;font-size:14px">Wrong binding happens exactly where the counter catches up</text>',
         f'<text class="m" x="{L}" y="42">agentgateway v1.8.1, global debug, SIGKILL; one mark per in-flight call (n = {len(pts)})</text>']
    for v in range(0, mx + 1, 10):
        o.append(f'<line class="g" x1="{L}" x2="{X(mx)}" y1="{Y(v)}" y2="{Y(v)}"/>')
        o.append(f'<text class="m" x="{L - 8}" y="{Y(v) + 4}" text-anchor="end">{v}</text>')
        o.append(f'<text class="m" x="{X(v)}" y="{H - B + 18}" text-anchor="middle">{v}</text>')
    o.append(f'<line class="a" x1="{X(0)}" y1="{Y(0)}" x2="{X(mx)}" y2="{Y(mx)}" stroke-dasharray="4 4"/>')
    o.append(f'<text class="m" x="{X(mx) + 6}" y="{Y(mx) + 4}">rule: y = x</text>')
    o.append(f'<text class="m" x="{(L + X(mx)) / 2}" y="{H - 12}" text-anchor="middle">In-flight call id (N + 3 to N + 2 + k)</text>')
    o.append(f'<text class="m" transform="translate(16 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Post-restart requests (M + 2)</text>')
    for i, y, hit, run in sorted(pts, key=lambda p: (p[0], p[1], p[3])):
        tip = f"<title>{run}: id {i}, post-restart requests {y}, {'bound (J2)' if hit else 'not bound'}</title>"
        if hit:
            o.append(f'<circle class="b1" cx="{X(i):.1f}" cy="{Y(y):.1f}" r="5" stroke-width="2" stroke="none">{tip}</circle>')
        else:
            o.append(f'<circle class="o2" cx="{X(i):.1f}" cy="{Y(y):.1f}" r="5" fill="none" stroke-width="2">{tip}</circle>')
    nb = sum(p[2] for p in pts)
    lx = W - R + 16
    o.append(f'<circle class="b1" cx="{lx}" cy="{T + 48}" r="5"/><text class="t" x="{lx + 12}" y="{T + 52}">bound (J2): {nb}</text>')
    o.append(f'<circle class="o2" cx="{lx}" cy="{T + 70}" r="5" fill="none" stroke-width="2"/>'
             f'<text class="t" x="{lx + 12}" y="{T + 74}">not bound: {len(pts) - nb}</text>')
    o.append("</svg>\n")
    return "\n".join(o)


def fig_loss(st):
    """In-flight calls with no per-call line, per gateway and signal arm (single series, labelled counts)."""
    rows = [(c, v) for c, v in st["H-loss"].items() if v["inflight_lost_share"] is not None]
    names = {"agw": "agentgateway", "dmg": "Docker MCP Gateway", "cf": "ContextForge"}
    arm = {"kill": "SIGKILL", "term": "SIGTERM"}
    W, rowh, L, T = 640, 30, 250, 70
    H = T + rowh * len(rows) + 40
    bw = W - L - 110
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">', CSS,
         '<title id="t">In-flight calls missing from the gateway log</title>',
         '<desc id="d">Share of calls in flight at the signal that have no per-call line, per gateway, log config and signal.</desc>',
         f'<rect class="s" width="{W}" height="{H}"/>',
         '<text class="t" x="16" y="24" style="font-weight:600;font-size:14px">No per-call line for any agentgateway in-flight call; the others log before forwarding</text>',
         '<text class="m" x="16" y="42">In-flight calls with no per-call line in the gateway\'s own log, confirmatory draws</text>']
    for j, (c, v) in enumerate(rows):
        g, lg, a = c.split(".")
        y = T + j * rowh
        x, n = v["loss_pre"], v["inflight_calls"]
        w = bw * x / n
        o.append(f'<text class="t" x="{L - 10}" y="{y + 15}" text-anchor="end">{names[g]} {lg}, {arm[a]}</text>')
        o.append(f'<line class="g" x1="{L}" x2="{L + bw}" y1="{y + 11}" y2="{y + 11}"/>')
        if x:
            o.append(f'<rect class="b1" x="{L}" y="{y + 3}" width="{w:.1f}" height="16" rx="4"><title>{c}: {x} of {n}</title></rect>')
        o.append(f'<text class="t" x="{L + max(w, 0) + 8}" y="{y + 15}">{x} of {n}</text>')
    o.append(f'<line class="a" x1="{L}" x2="{L}" y1="{T - 4}" y2="{T + rowh * len(rows)}"/>')
    o.append("</svg>\n")
    return "\n".join(o)


def pct(p):
    """Count only: every proportion in results.md is fixed by the code and the draw, so an interval would describe
    sampling variation that does not exist. The registered Wilson intervals stay in stats.json."""
    return f"{p['x']} of {p['n']}"


def results_md(st, sens):
    a, i, d = st["H-alias"], st["H-info"], st["H-disamb"]
    L = ["# Results (generated by `make report`; do not edit)", "",
         "Counts only. These outcomes are fixed by the code and the draw, so no interval is printed; the Wilson 95% "
         "intervals registered in protocol section 9 are in `stats.json`.", "",
         f"Draws: {st['valid_draws']} valid of {st['attempts']} attempts. M + 2 check: {pct(st['m2_check'])} agentgateway draws.", "",
         "## H-info: agentgateway `info,request=debug`, SIGKILL", "",
         f"- Draws with J2 = 0 (`request.id`): {pct(i['draws_j2_zero_request'])}; (`connection.id`): {pct(i['draws_j2_zero_connection'])}.",
         f"- Draws with J1-access > 0: {pct(i['draws_j1_access_gt0'])}; J1-access = min(N, M) + 2: {pct(i['draws_j1_access_eq_min_N_M_plus_2'])}. Total J1-access lines: {i['j1_access_total']}. N is pre-crash calls, M post-restart calls; + 2 counts the two session-setup requests.", "",
         "## Orphaned-call id rebinding (protocol H-alias): agentgateway global debug, SIGKILL", "",
         "J2 is a killed call's id whose lookup over access lines returns exactly one line, from another session (a wrong binding). Every J2 number here is at global debug.", "",
         f"- Rule concordance: {pct(a['concordant'])}; mismatch {pct(a['mismatch'])}.",
         f"- J2 ids at global debug: {a['j2_ids_observed']} observed, {a['j2_ids_predicted']} predicted by the draw-only rule, over {a['inflight_calls']} in-flight calls; draws with any J2: {a['draws_with_j2']} of 30. Counts follow the experimenter's draw distribution and are not a rate.",
         f"- `connection.id` J2 equals `request.id` J2 in {a['connection_id_equals_request_id_j2']} of 30 draws.", "",
         "## H-disamb: checks per wrong binding (docker logs, global debug)", "",
         "D1 session header, D2 duration arithmetic, D3 restart line between the call and the bound line, D4 timestamp order alone. "
         "Exposes: the check shows the bound line belongs to another call. Available: the sink holds the check's fields.", "",
         "| Check | Available | Exposes | Basis |", "|---|---|---|---|"]
    basis = {"D1": "by construction: a wrong binding is to another session",
             "D2": "by construction whenever the bound line's duration is shorter than the time since the restart line",
             "D3": "by construction: the bound line is a post-restart line",
             "D4": "by construction: the access line is written at completion, so a later time fits a long call"}
    L += [f"| {k} | {pct(d[k]['available'])} | {pct(d[k]['exposes'])} | {basis[k]} |" for k in ("D1", "D2", "D3", "D4")]
    L += ["", "## H-loss: per cell", "",
          "| Cell | Draws | In flight | Loss pre | Never-written | Written-but-lost | Extra | Missing completions | No line by config | Loss post |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for c, v in st["H-loss"].items():
        L.append(f"| {c} | {v['draws']} | {v['inflight_calls']} | {v['loss_pre']} | {v['never_written_pre']} | {v['written_but_lost_pre']} | "
                 f"{v['extra_pre'] + v['extra_post']} | {'n/a' if v['missing_completions'] is None else v['missing_completions']} | {v['config_no_line']} | {v['loss_post']} |")
    L += ["", "## Secondary joins (agentgateway)", "",
          "J1-access: post-restart access lines whose id also appears on a pre-crash access line (a lookup finds two lines). "
          "J3 joins on session plus id, J4a on id within one process lifetime (split at restart lines), J4b on id plus a start time within 1 s of the killed call. "
          "J3, J4a and J4b count wrong bindings.", "", "| Cell | J1-access | J2 ids | J3 | J4a | J4b |", "|---|---|---|---|---|---|"]
    L += [f"| {c} | {v['j1_access']} | {v['j2_ids']} | {v['j3']} | {v['j4a']} | {v['j4b']} |" for c, v in st["secondary"].items()]
    L += ["", "## H-sinks and H-leak", "", "| Gateway | Sink | Draws with sink | Restart lines as arm | Timestamped |", "|---|---|---|---|---|"]
    for g, v in st["H-sinks"].items():
        for s, x in v.items():
            L.append(f"| {g} | {s} | {x['draws_with_sink']} | {x['draws_restart_lines_as_arm']} | {x['draws_timestamped']} |")
    L += ["", "| Gateway | Id headers upstream | Id headers in responses | /metrics scraped, with id | Trace sink |", "|---|---|---|---|---|"]
    for g, v in st["H-leak"].items():
        L.append(f"| {g} | {', '.join(v['upstream_headers']) or 'none'} | {', '.join(v['response_headers']) or 'none'} | "
                 f"{v['draws_metrics_scraped']}, {v['draws_metrics_with_id']} | {v['trace_sink']} |")
    r = st["reissue_derived"]
    L += ["", "## Time to reissue (derived)", "",
          f"- The bound line is the i-th post-restart request for {r['rank_equals_id']} of {r['bindings']} bindings; median {r['seconds_after_restart_median']} s from the restart line.", "",
          "## Sensitivity (not in the frozen protocol)", "",
          f"- tau: {json.dumps(sens['tau'])}",
          f"- Draws with no load-gate wait: global debug concordance {pct(sens['no_load_wait']['agw.debug.kill_concordant'])}; lost of in flight per K cell {json.dumps(sens['no_load_wait']['kill_cells_lost_of_inflight'])}",
          f"- By k: {json.dumps(sens['by_k'])}", ""]
    return "\n".join(L)


def main(runs_dir, scores_p, manifest_p, summary_p, out):
    with open(scores_p) as f:
        scores = [json.loads(l) for l in f if l.strip()]
    with open(manifest_p) as f:
        manifest = list(csv.DictReader(f))
    with open(summary_p) as f:
        summary = json.load(f)
    valid = {r["run_id"] for r in manifest if r["valid"] == "True"}
    scores = [s for s in scores if s["run"] in valid]
    st, sens = stats(scores, manifest, runs_dir), sensitivity(scores, manifest, runs_dir)
    os.makedirs(out, exist_ok=True)
    files = {"stats.json": json.dumps(st, indent=1, sort_keys=True) + "\n",
             "sensitivity.json": json.dumps(sens, indent=1, sort_keys=True) + "\n",
             "results.md": results_md(st, sens),
             "fig-concordance.svg": fig_concordance(scores), "fig-loss.svg": fig_loss(st)}
    for name, text in files.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(text)
    rows = list(metrics_rows(summary))
    with open(os.path.join(out, "metrics.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:6])
