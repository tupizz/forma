"""Capture tools/list from an MCP stdio server and count o200k_base tokens (same method as tests/e2e/helpers.py:363)."""
import json, subprocess, sys, tiktoken
cmd = sys.argv[1:-1]; out = sys.argv[-1]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=None)
def send(m):
    p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
def recv():
    return json.loads(p.stdout.readline())
send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}})
init = recv()
send({"jsonrpc":"2.0","method":"notifications/initialized"})
send({"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}})
raw_line = p.stdout.readline()
p.stdin.close(); p.wait(timeout=10)
resp = json.loads(raw_line)
tools = resp["result"]["tools"]
open(out + ".raw-response.json", "w").write(raw_line)
json.dump(tools, open(out + ".tools.pretty.json", "w"), indent=2, ensure_ascii=False)
enc = tiktoken.get_encoding("o200k_base")
compact = json.dumps(tools, separators=(",", ":"))  # repo method: ASCII-escaped compact JSON of the tools array
compact_utf8 = json.dumps(tools, separators=(",", ":"), ensure_ascii=False)
raw = raw_line.rstrip("\n")
result_compact = json.dumps(resp["result"], separators=(",", ":"))
def stats(label, s):
    print(f"{label}: o200k_tokens={len(enc.encode(s))} bytes={len(s.encode('utf-8'))} chars={len(s)} chars/4={len(s)/4:.0f}")
print("server:", init["result"].get("serverInfo"), "exit:", p.returncode)
print("tools:", [t["name"] for t in tools])
stats("tools array, compact json.dumps (repo method)", compact)
stats("tools array, compact, ensure_ascii=False", compact_utf8)
stats("result object, compact", result_compact)
stats("raw tools/list response line as sent by server", raw)
stats("tools array, pretty indent=2", json.dumps(tools, indent=2))
for t in tools:
    stats(f"  tool {t['name']}", json.dumps(t, separators=(",", ":")))
