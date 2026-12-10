"""Self-check for analyze.py on a synthetic run: python3 -I test_analyze.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import analyze

acc = lambda i, s: {"scope": "request", "request.id": i, "mcp.session.id": s, "mcp.method.name": "tools/call"}
dbg = lambda i: {"scope": "x", "request.id": i}
pre = [acc(1, "a"), acc(2, "a"), dbg(3)]          # id 3 was in flight at the kill
post = [acc(1, "b"), acc(2, "b"), acc(3, "b"), acc(4, "b")]
with tempfile.TemporaryDirectory() as d:
    w = lambda n, xs: open(f"{d}/{n}", "w").write("".join(json.dumps(x) + "\n" for x in xs))
    w("gw-pre.log", pre); w("gw-all.log", pre + post)
    w("stub.jsonl", [{"call_uid": "u3"}]); w("driver.jsonl", [{"call_uid": "u3", "ok": False}])
    r = analyze(d)
assert r["colliding_ids"] == 3 and r["j1_post_access_joined_to_precrash"] == 3, r
assert [x["request.id"] for x in r["j2_unique_wrong"]] == [3], r
assert r["compound_session_request_collisions"] == 0 and r["failed_but_executed_upstream"] == ["u3"], r
print("ok")
