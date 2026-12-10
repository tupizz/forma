#!/bin/bash
# The same slow script (12 statements, each a union of 160 spheres) through the CLI and through sculta-server.
# usage: ./run-deadline.sh <sculta from main 739a894> <sculta from #433 701d0c0> <sculta-server from #433>
set -u
MAIN="$1"; PR="$2"; SERVER="$3"
cd "$(dirname "$0")"
t() { python3 -c 'import subprocess,sys,time; t=time.perf_counter(); r=subprocess.run(sys.argv[1:],capture_output=True,text=True); out=(r.stdout+r.stderr).splitlines(); print("\n".join(l for l in out if l.startswith(("OK","ERR")))); print("exit %d, %.1f s" % (r.returncode, time.perf_counter()-t))' "$@" | sed -E 's/\[[0-9.]+ms\]/[time masked]/'; }
echo '$ sculta eval slow.sculta   # main 739a894'; t "$MAIN" eval slow.sculta
echo '$ sculta eval slow.sculta   # #433 701d0c0'; t "$PR" eval slow.sculta
echo '$ sculta eval --timeout 2 slow.sculta   # #433 701d0c0'; t "$PR" eval --timeout 2 slow.sculta
PORT=18733
"$SERVER" --bind 127.0.0.1:$PORT --workers 1 --eval-timeout 2 > /dev/null 2>&1 &
SP=$!; sleep 1
python3 - "$PORT" <<'PY'
import json, sys, time, urllib.request, urllib.error
body = json.dumps({"code": open("slow.sculta").read()}).encode()
req = urllib.request.Request(f"http://127.0.0.1:{sys.argv[1]}/v1/eval", data=body, headers={"Content-Type": "application/json"})
t = time.perf_counter()
try:
    r = urllib.request.urlopen(req, timeout=60); status, text = r.status, r.read().decode()
except urllib.error.HTTPError as e:
    status, text = e.code, e.read().decode()
print("$ POST /v1/eval slow.sculta   # sculta-server #433 701d0c0, --eval-timeout 2")
try: text = json.loads(text).get("text", text)
except Exception: pass
print(f"HTTP {status} after {time.perf_counter() - t:.1f} s: {text.strip()[:200]}")
PY
kill $SP
