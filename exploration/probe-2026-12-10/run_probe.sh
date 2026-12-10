#!/usr/bin/env bash
# Crash probe: N calls, SIGKILL the gateway while call N+1 is held in flight at the stub,
# restart the same container, M calls. Repeats REPS times. Every container and the network
# are named r24probe-*; nothing else is touched. Internal network: no egress.
# Usage: [GW_CFG=file TAG=name CONTROL=1] run_probe.sh [N] [M] [REPS]  (CONTROL=1: no-kill control)
set -euo pipefail
N=${1:-8}; M=${2:-8}; REPS=${3:-5}
HERE=$(cd "$(dirname "$0")" && pwd)
GW_IMG=ghcr.io/agentgateway/agentgateway@sha256:d6298255637ec9712b02287d7eb097dc419dd2093b0946567714b51838b9b695
PY_IMG=python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
NET=r24probe-net
CFG=${GW_CFG:-gw-config.yaml}; TAG=${TAG:-info}
LIM=(--cpus 1 --memory 256m --pids-limit 128 --security-opt no-new-privileges --cap-drop ALL)

load_gate() {  # skip/wait while the 1-minute load average is above 16
  for _ in $(seq 1 30); do
    l=$(sysctl -n vm.loadavg | awk '{print $2}')
    awk -v l="$l" 'BEGIN{exit !(l<=16)}' && return 0
    echo "load $l > 16, waiting"; sleep 20
  done
  echo "load stayed above 16, skipping"; exit 3
}

cleanup() { docker rm -f r24probe-gw r24probe-stub r24probe-drv >/dev/null 2>&1 || true; }
trap cleanup EXIT
docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null

for rep in $(seq 1 "$REPS"); do
  load_gate
  cleanup
  R=$HERE/runs/$TAG-${CONTROL:+control-}rep$rep; rm -rf "$R"; mkdir -p "$R"; chmod 777 "$R"
  docker run -d --name r24probe-stub --network $NET "${LIM[@]}" --read-only \
    -v "$HERE/stub_mcp.py:/app/stub_mcp.py:ro" -v "$R:/out" -e STUB_OUT=/out/stub.jsonl \
    $PY_IMG python -I /app/stub_mcp.py 8000 >/dev/null
  docker run -d --name r24probe-gw --network $NET "${LIM[@]}" \
    -v "$HERE/$CFG:/cfg/config.yaml:ro" $GW_IMG -f /cfg/config.yaml >/dev/null
  drv() { docker run --rm --name r24probe-drv --network $NET "${LIM[@]}" --read-only \
    -v "$HERE/driver.py:/app/driver.py:ro" -v "$R:/out" $PY_IMG python -I /app/driver.py "$@"; }

  if [ -n "${CONTROL:-}" ]; then
    drv A "$N" 0 "$rep"; docker logs r24probe-gw > "$R/gw-pre.log" 2>&1
  else
    drv A "$N" 8 "$rep" & DPID=$!
    uid="r24-$rep-A-$(printf %03d $((N+1)))"
    for _ in $(seq 1 100); do grep -q "$uid" "$R/stub.jsonl" 2>/dev/null && break; sleep 0.2; done
    grep -q "$uid" "$R/stub.jsonl" || { echo "in-flight call never reached stub"; exit 4; }
    sleep 0.5
    python3 -c 'import time;print(time.time())' > "$R/kill_time.txt"
    docker kill --signal KILL r24probe-gw >/dev/null
    wait $DPID || true
    docker logs r24probe-gw > "$R/gw-pre.log" 2>&1   # everything that survived the crash
    docker start r24probe-gw >/dev/null
  fi
  drv B "$M" 0 "$rep"
  sleep 1
  docker logs r24probe-gw > "$R/gw-all.log" 2>&1
  docker inspect r24probe-gw --format '{{.RestartCount}} {{.State.StartedAt}} {{.Image}}' > "$R/gw-inspect.txt"
  echo "rep $rep done: $R"
done
