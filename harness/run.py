"""Orchestrator: one randomized crash-restart run of one cell (grown from the probe's run_probe.sh).
Usage: python3 -I harness/run.py --cell <gateway.log.arm> --draw <index> [--phase smoke|pilot|confirm]
       (seed string r24|<phase>|<cell>|<j>, duplicates within a cell and phase redrawn)
       python3 -I harness/run.py --list | --egress-test
Writes $R24_RAW/<run_id>/ (default runs/raw/): stub.jsonl (oracle), driver.jsonl, gw-pre.log
(docker logs after the signal, before the restart), gw-all.log (docker logs at the end),
gwlog/gw-file.log (bind-mounted file log when the gateway has one), stub-requests.jsonl (every
upstream request's headers), metrics.txt (gateway /metrics after phase B, when it has one),
run.json (run record).
Only containers and networks named r24-* are created or removed."""
import argparse, hashlib, json, os, random, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NET = "r24-net"
STUB, GW = "r24-stub", "r24-gw"
LIM = ["--cpus", "1", "--pids-limit", "256", "--cap-drop", "ALL", "--security-opt", "no-new-privileges"]
LOAD_LIMIT = 10  # plan RV10


def load_cells(path=os.path.join(ROOT, "harness", "cells.json")):
    with open(path) as f:
        return json.load(f)


def all_cells(spec):
    return [f"{g}.{l}.{a}" for g, gs in spec["gateways"].items() for l, lc in gs["logs"].items()
            for a in lc.get("arms", spec["arms"])]


def parse_cell(spec, cell):
    parts = cell.split(".")
    if len(parts) != 3 or cell not in all_cells(spec):
        raise ValueError(f"unknown cell {cell!r}")
    g, l, a = parts
    return spec["gateways"][g], spec["gateways"][g]["logs"][l], a


def draw(seed):
    rng = random.Random(seed)
    return {"N": rng.randint(1, 30), "M": rng.randint(0, 40), "k": rng.choice([1, 4])}


def cell_draw(cell, phase, index, drawer=draw):
    """Draw number `index` of a cell and phase, from seeds r24|<phase>|<cell>|<j> (protocol section 5).
    A draw identical to an earlier accepted draw of the same cell and phase is skipped and redrawn."""
    seen, j, skipped = set(), 0, []
    while True:
        seed = f"r24|{phase}|{cell}|{j}"
        d = drawer(seed)
        j += 1
        key = (d["N"], d["M"], d["k"])
        if key in seen:
            skipped.append(seed)
            continue
        if len(seen) == index:
            return {"seed": seed, "draw": d, "skipped": skipped}
        seen.add(key)
        skipped = []


def load_gate(getload=os.getloadavg, sleep=time.sleep, limit=LOAD_LIMIT, max_waits=90, interval=20):
    waits = 0
    while (l1 := getload()[0]) > limit:
        if waits >= max_waits:
            sys.exit(f"load {l1:.2f} stayed above {limit} for {waits} waits; run not started")
        print(f"load {l1:.2f} > {limit}, waiting {interval}s", file=sys.stderr)
        waits += 1
        sleep(interval)
    return {"load1": round(l1, 2), "waits": waits, "limit": limit}


def _mib(mem):
    return int(mem[:-1]) * (1024 if mem[-1].lower() == "g" else 1)


def docker_run_args(name, image, memory="256m", mounts=(), env=None, env_file=None, cmd=(), detach=True, ro=False):
    if not name.startswith("r24-"):
        raise ValueError(f"container name {name!r} must start with r24-")
    if _mib(memory) > 1024:
        raise ValueError("memory above 1g is outside the brief")
    a = ["docker", "run", "-d" if detach else "--rm", "--name", name, "--network", NET, "--memory", memory] + LIM
    a += ["--read-only"] if ro else []
    for host, ctr, mode in mounts:
        a += ["-v", f"{host}:{ctr}:{mode}"]
    for k, v in (env or {}).items():
        a += ["-e", f"{k}={v}"]
    a += ["--env-file", env_file] if env_file else []
    return a + [image] + list(cmd)


def network_create_args(name=NET):
    return ["docker", "network", "create", "--internal", name]


def sh(args, check=True, **kw):
    return subprocess.run(args, check=check, capture_output=True, text=True, **kw)


def teardown():
    sh(["docker", "rm", "-f", STUB, GW, "r24-drv-A", "r24-drv-B", "r24-egress", "r24-scrape"], check=False)
    sh(["docker", "network", "rm", NET], check=False)


def save_logs(path):
    with open(path, "w") as f:
        subprocess.run(["docker", "logs", GW], stdout=f, stderr=subprocess.STDOUT, check=True)


def git_state():
    sha = sh(["git", "-C", ROOT, "rev-parse", "HEAD"]).stdout.strip()
    return {"sha": sha, "dirty": bool(sh(["git", "-C", ROOT, "status", "--porcelain"]).stdout.strip())}


STUB_PROBE = ["docker", "exec", STUB, "python", "-I", "-c", "import socket;socket.create_connection(('127.0.0.1',8000),2)"]


def wait_stub(check=lambda: sh(STUB_PROBE, check=False).returncode == 0, sleep=time.sleep, tries=120):
    """Block until the stub accepts TCP: under host load the gateway could start first and find no
    upstream (pilot dmg.logcalls.term index 2, 'connection refused')."""
    for _ in range(tries):
        if check():
            return
        sleep(0.5)
    raise RuntimeError("stub never listened")


def protocol_sha256(path=os.path.join(ROOT, "docs", "protocol.md")):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def confirm_blocker(protocol_text, dirty):
    """Reason a confirmatory run may not start, or None (protocol section 14: runs only at the frozen commit)."""
    if "Status: FROZEN" not in protocol_text:
        return "docs/protocol.md is not FROZEN"
    if dirty:
        return "working tree is dirty; confirmatory runs need the committed harness"
    return None


def cf_register(rec):
    """ContextForge: wait for /health, mint a synthetic admin JWT inside the container, register
    the stub as a gateway and one virtual server. Returns (url, auth)."""
    for _ in range(90):
        if sh(["docker", "exec", GW, "python", "-c", "import urllib.request as u;u.urlopen('http://127.0.0.1:4444/health',timeout=3)"],
              check=False).returncode == 0:
            break
        time.sleep(2)
    else:
        raise RuntimeError("contextforge never became healthy")
    tok = sh(["docker", "exec", GW, "python", "-m", "mcpgateway.utils.create_jwt_token", "--username",
              "admin@example.com", "--exp", "600", "--admin"]).stdout.strip().splitlines()[-1]
    with open(os.path.join(ROOT, "harness", "gateways", "cf_register.py")) as f:
        out = sh(["docker", "exec", "-i", GW, "python", "-", tok], input=f.read()).stdout
    sid = json.loads(out.strip().splitlines()[-1])["server_id"]
    rec["cf_server_id"] = sid
    return f"http://{GW}:4444/servers/{sid}/mcp", "Bearer " + tok


def main_run(cell, index, phase, spec):
    gw, logc, arm = parse_cell(spec, cell)
    gname, lname = cell.split(".")[:2]
    if phase == "confirm":
        with open(os.path.join(ROOT, "docs", "protocol.md")) as f:
            why = confirm_blocker(f.read(), git_state()["dirty"])
        if why:
            sys.exit(f"confirm run refused: {why}")
    cd = cell_draw(cell, phase, index)
    seed, d = cd["seed"], cd["draw"]
    d["k_applied"] = d["k"] if arm in ("kill", "term") else 0  # planned and no restart: nothing in flight (protocol 5)
    run_id = f"{cell}-{phase}{index}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
    R = os.path.abspath(os.path.join(os.environ.get("R24_RAW", os.path.join(ROOT, "runs", "raw")), run_id))
    for sub in ("", "gwlog", "data"):
        os.makedirs(os.path.join(R, sub), exist_ok=True)
        os.chmod(os.path.join(R, sub), 0o777)  # gateway images run as other uids
    rec = {"run_id": run_id, "cell": cell, "gateway": gname, "log": lname, "arm": arm, "phase": phase, "index": index,
           "seed": seed, "seeds_skipped": cd["skipped"], "draw": d,
           "hold_s": spec["hold_s"], "commit": git_state(), "protocol_sha256": protocol_sha256(),
           "images": {"gateway": gw["image"], "python": spec["python_image"]},
           "memory": gw.get("memory", "256m"), "memory_reason": gw.get("memory_reason"),
           "file_log": bool(gw.get("file_log")), "t": {}, "status": "running"}
    rec["load"] = load_gate()
    rec["t"]["start"] = time.time()
    py, hold = spec["python_image"], spec["hold_s"]
    try:
        teardown()
        sh(network_create_args())
        sh(docker_run_args(STUB, py, ro=True, mounts=[(os.path.join(ROOT, "harness", "stub_mcp.py"), "/app/stub_mcp.py", "ro"),
                                                      (R, "/out", "rw")], cmd=["python", "-I", "/app/stub_mcp.py", "8000"]))
        wait_stub()
        mounts = [(os.path.join(ROOT, h), c, "ro") for h, c in logc.get("mounts", {}).items()]
        mounts += [(os.path.join(R, "gwlog"), "/gwlog", "rw"), (os.path.join(R, "data"), "/data", "rw")]
        env_file = os.path.join(ROOT, gw["env_file"]) if gw.get("env_file") else None
        sh(docker_run_args(GW, gw["image"], memory=gw.get("memory", "256m"), mounts=mounts,
                           env=dict(gw.get("env", {}), **logc.get("env", {})), env_file=env_file, cmd=logc.get("args", [])))
        rec["images"]["gateway_image_id"] = sh(["docker", "inspect", GW, "--format", "{{.Image}}"]).stdout.strip()
        url, auth = (cf_register(rec) if gname == "cf" else (gw["url"], gw.get("auth", "")))
        denv = {"R24_AUTH": auth, "R24_TOOL": gw.get("tool", "record_note")}
        dmounts = [(os.path.join(ROOT, "harness", "driver.py"), "/app/driver.py", "ro"), (R, "/out", "rw")]
        drv = lambda ph, n, k, h: docker_run_args(f"r24-drv-{ph}", py, ro=True, detach=False, mounts=dmounts, env=denv,
                                                  cmd=["python", "-I", "/app/driver.py", url, ph, str(n), str(k), str(h), f"{phase}{index}"])
        rec["t"]["phase_a"] = time.time()
        pa = subprocess.Popen(drv("A", d["N"], d["k_applied"], hold), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if arm in ("kill", "term"):
            want, stub = d["N"] + d["k_applied"], os.path.join(R, "stub.jsonl")
            for _ in range(600):
                if os.path.exists(stub):
                    with open(stub) as f:
                        if sum("-A-" in l for l in f) >= want:
                            break
                time.sleep(0.2)
            else:
                raise RuntimeError("held calls never reached the stub")
            time.sleep(0.5)
            rec["t"]["signal"] = time.time()
            if arm == "kill":
                sh(["docker", "kill", "--signal", "KILL", GW])
            else:
                sh(["docker", "kill", "--signal", "TERM", GW])
                try:
                    sh(["docker", "wait", GW], timeout=40)
                    rec["term_forced_kill"] = False
                except subprocess.TimeoutExpired:
                    sh(["docker", "kill", "--signal", "KILL", GW], check=False)
                    rec["term_forced_kill"] = True
                rec["term_exit_s"] = round(time.time() - rec["t"]["signal"], 3)
            rec["driver_a_out"] = pa.communicate(timeout=hold + 60)[0][-2000:]
        else:
            rec["driver_a_out"] = pa.communicate(timeout=hold + 600)[0][-2000:]
            if arm == "planned":
                rec["t"]["signal"] = time.time()
                sh(["docker", "stop", "-t", "30", GW])
                rec["term_exit_s"] = round(time.time() - rec["t"]["signal"], 3)
        rec["exit_code"] = sh(["docker", "inspect", GW, "--format", "{{.State.ExitCode}}"]).stdout.strip()
        save_logs(os.path.join(R, "gw-pre.log"))
        if arm != "none":
            rec["t"]["restart"] = time.time()
            sh(["docker", "start", GW])
        rec["driver_b_out"] = sh(drv("B", d["M"], 0, 0), check=False, timeout=600).stdout[-2000:]
        time.sleep(1)
        save_logs(os.path.join(R, "gw-all.log"))  # before the scrape, so the scrape adds no line to the scored log
        if gw.get("metrics_url"):
            m = sh(docker_run_args("r24-scrape", py, ro=True, detach=False, cmd=["python", "-I", "-c",
                   f"import urllib.request as u;print(u.urlopen({gw['metrics_url']!r},timeout=10).read().decode())"]), check=False)
            with open(os.path.join(R, "metrics.txt"), "w") as f:
                f.write(m.stdout if m.returncode == 0 else "")
            rec["metrics_scrape"] = "ok" if m.returncode == 0 else f"failed: {m.stderr.strip()[-300:]}"
        rec["gw_restart_state"] = sh(["docker", "inspect", GW, "--format", "{{.RestartCount}} {{.State.StartedAt}}"]).stdout.strip()
        rec["status"] = "ok"
    except Exception as e:  # failed runs stay in the record (intention to test)
        rec["status"] = f"failed: {type(e).__name__}: {e}"
        if not os.path.exists(os.path.join(R, "gw-pre.log")):
            try:
                save_logs(os.path.join(R, "gw-error.log"))
            except subprocess.CalledProcessError:
                pass
    finally:
        rec["t"]["end"] = time.time()
        teardown()
        with open(os.path.join(R, "run.json"), "w") as f:
            json.dump(rec, f, indent=1)
    print(json.dumps({"run_id": run_id, "dir": R, "status": rec["status"], "draw": d, "load": rec["load"]}))
    return rec["status"] == "ok"


EGRESS = """import json, socket
r = {}
try:
    socket.create_connection(("r24-stub", 8000), timeout=5).close(); r["stub"] = "CONNECTED"
except OSError as e:
    r["stub"] = "blocked: " + type(e).__name__ + " " + str(e)
try:
    socket.create_connection(("1.1.1.1", 443), timeout=3); r["ip"] = "CONNECTED"
except OSError as e:
    r["ip"] = "blocked: " + type(e).__name__ + " " + str(e)
try:
    socket.getaddrinfo("example.com", 443); r["dns"] = "RESOLVED"
except OSError as e:
    r["dns"] = "blocked: " + type(e).__name__ + " " + str(e)
print(json.dumps(r))
"""


def egress_ok(r):
    """Outside reach (IP and DNS) blocked, and the positive control (the stub on the same internal
    network) reachable; without the control a broken container would pass as 'blocked'."""
    return (r.get("stub") == "CONNECTED" and all(str(r.get(k, "")).startswith("blocked") for k in ("ip", "dns")))


def egress_test(spec):
    """Runs a container on the harness network (created exactly as for runs) that tries to reach
    1.1.1.1:443 and resolve example.com, and reach the stub on the same network (positive control).
    Passes only when both outside attempts fail and the stub answers."""
    teardown()
    try:
        sh(network_create_args())
        sh(docker_run_args(STUB, spec["python_image"], ro=True, mounts=[(os.path.join(ROOT, "harness", "stub_mcp.py"), "/app/stub_mcp.py", "ro")],
                           cmd=["python", "-I", "/app/stub_mcp.py", "8000"]))
        wait_stub()
        p = sh(docker_run_args("r24-egress", spec["python_image"], detach=False, ro=True,
                               cmd=["python", "-I", "-c", EGRESS]), check=False)
        print(p.stdout.strip() or p.stderr.strip())
        try:
            return egress_ok(json.loads(p.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            return False
    finally:
        teardown()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell")
    ap.add_argument("--draw", type=int, help="draw index within the cell and phase")
    ap.add_argument("--phase", default="smoke", choices=["smoke", "pilot", "confirm"])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--egress-test", action="store_true")
    a = ap.parse_args()
    spec = load_cells()
    if a.list:
        print("\n".join(all_cells(spec)))
    elif a.egress_test:
        ok = egress_test(spec)
        print("egress-test:", "PASS (egress blocked)" if ok else "FAIL (egress reachable)")
        sys.exit(0 if ok else 1)
    elif a.cell and a.draw is not None:
        sys.exit(0 if main_run(a.cell, a.draw, a.phase, spec) else 1)
    else:
        ap.error("--cell and --draw are required")
