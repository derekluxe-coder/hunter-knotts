"""Stdio handshake self-test for reading_server.py.

Speaks minimal JSON-RPC to the server as ZCode would: initialize ->
initialized -> tools/list -> tools/call health_check. Prints PASS/FAIL per
step and exits nonzero on any failure. Read-only toward the system (spawns
the server process, kills it at the end).
"""
import json
import subprocess
import sys
import os

VENV_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "Scripts", "python.exe")
SERVER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reading_server.py")

proc = subprocess.Popen([VENV_PY, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True, encoding="utf-8")
_next_id = [0]


def send(method, params=None, notify=False):
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        _next_id[0] += 1
        msg["id"] = _next_id[0]
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if notify:
        return None
    while True:
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("server closed stdout")
        resp = json.loads(line)
        if resp.get("id") == _next_id[0]:
            return resp


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" | {detail}" if detail else ""))
    if not cond:
        proc.kill()
        sys.exit(1)


try:
    r = send("initialize", {"protocolVersion": "2024-11-05",
                            "capabilities": {},
                            "clientInfo": {"name": "selftest", "version": "0"}})
    expect("initialize", "result" in r, str(r.get("result", {}).get("serverInfo", "")))
    send("notifications/initialized", notify=True)
    r = send("tools/list")
    names = sorted(t["name"] for t in r["result"]["tools"])
    expect("tools/list", len(names) >= 13, f"{len(names)} tools: {names}")
    r = send("tools/call", {"name": "health_check", "arguments": {}})
    txt = json.dumps(r.get("result", {}))
    expect("health_check", '"ok": true' in txt, txt[:200])
    print("\nSELFTEST COMPLETE — server is safe to register in config.")
finally:
    try:
        proc.stdin.close()
    except Exception:
        pass
    proc.terminate()
