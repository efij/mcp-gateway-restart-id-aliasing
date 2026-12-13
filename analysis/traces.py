"""Redacted traces for git: runs/traces/<run_id>/{run.json, score.json, gw-excerpt.log}.
Usage: python3 -I analysis/traces.py <out_dir> <raw_run_dir> [...]
The excerpt keeps the scored lines of gw-all.log (start, access and completion lines, and lines that
carry an in-flight id), each prefixed with its 0-based line number; "pre" lines are those below pre_n.
Redaction runs on every file written: home paths, e-mail addresses, this host's name, bearer tokens and JWTs.
Bundle mode: python3 -I analysis/traces.py --bundle <out.tar.gz> <raw_run_dir> [...] writes the redacted files
score.py reads (INPUTS), as a deterministic tarball, so a fresh clone can rerun the scoring offline."""
import gzip, io, json, os, re, socket, sys, tarfile

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import parsers, score  # noqa: E402

_HOST = socket.gethostname().split(".")[0]
RULES = [
    (re.compile(r"/(Users|home)/[^/\s\"']+"), r"/\1/<user>"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<email>"),
    (re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*"), "<jwt>"),
    (re.compile(r"(Bearer )[A-Za-z0-9._-]+"), r"\1<token>"),
] + ([(re.compile(re.escape(_HOST), re.I), "<host>")] if len(_HOST) >= 4 else [])


def redact(text):
    for rx, sub in RULES:
        text = rx.sub(sub, text)
    return text


def excerpt(gw, lines, pre_n, keep_ids=()):
    ev = parsers.parse(gw, lines)
    keep = {e["n"] for e in ev if e["kind"] in ("start", "access", "end") or (e["id"] is not None and e["id"] in keep_ids)}
    return [f"{n}{'p' if n < pre_n else 'q'}: {lines[n]}" for n in sorted(keep)]


def export(run_dir, out_root):
    with open(os.path.join(run_dir, "run.json")) as f:
        meta = json.load(f)
    out = os.path.join(out_root, meta["run_id"])
    os.makedirs(out, exist_ok=True)
    s = score.score(run_dir, meta)
    with open(os.path.join(run_dir, "gw-all.log"), errors="replace") as f:
        lines = f.read().splitlines()
    with open(os.path.join(run_dir, "gw-pre.log"), errors="replace") as f:
        pre_n = len(f.read().splitlines())
    keep = set(s.get("rule", {}).get("log_inflight_ids", []))
    files = {"run.json": json.dumps(meta, indent=1), "score.json": json.dumps(s, indent=1, default=str),
             "gw-excerpt.log": "".join(l + "\n" for l in excerpt(meta["gateway"], lines, pre_n, keep))}
    for name, text in files.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(redact(text))
    return out


INPUTS = ("run.json", "gw-all.log", "gw-pre.log", "stub.jsonl", "driver.jsonl", "stub-requests.jsonl",
          "metrics.txt", "gwlog/gw-file.log")


def bundle(run_dirs, out_path):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for d in sorted(os.path.normpath(x) for x in run_dirs):
            for name in INPUTS:
                p = os.path.join(d, name)
                if not os.path.exists(p):
                    continue
                with open(p, errors="replace") as f:
                    data = redact(f.read()).encode()
                ti = tarfile.TarInfo(f"{os.path.basename(d)}/{name}")
                ti.size, ti.mtime, ti.mode = len(data), 0, 0o644
                tar.addfile(ti, io.BytesIO(data))
    with open(out_path, "wb") as f:  # mtime 0 and no file name in the gzip header: same input, same bytes
        f.write(gzip.compress(buf.getvalue(), compresslevel=9, mtime=0))
    return out_path


if __name__ == "__main__":
    if sys.argv[1] == "--bundle":
        print(bundle(sys.argv[3:], sys.argv[2]))
        sys.exit()
    for d in sys.argv[2:]:
        print(export(d, sys.argv[1]))
