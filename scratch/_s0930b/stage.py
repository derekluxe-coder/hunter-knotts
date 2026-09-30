"""Stage the bounded batch: one PENDING engine run per (target, required family)."""
import json, os, subprocess, sys
sys.path.insert(0, "scratch/_s0930b")
from targets import IMG, SCRIPT, TARGETS, CTRL_A, CTRL_B
def ctrl(c):
    x, y, w, h = c["region"]
    return f"name={c['name']};image={IMG};region={x},{y},{w},{h};expect={c['expect']};scale=3;pad={c.get('pad', 0)}"
staged = []
for t in TARGETS:
    x, y, w, h = t["region"]
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [sys.executable, "tools/reading_engine.py", "ask", "--id", t["id"], "--image", IMG,
               "--region", f"{x},{y},{w},{h}", "--scale", str(t["scale"]), "--pad", str(t["pad"]),
               "--question", t["q"], "--script", SCRIPT, "--reader", reader,
               "--control", ctrl(CTRL_A if t["ctrl"] == "A" else CTRL_B)]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        line = next((l for l in p.stdout.splitlines() if l.startswith("PENDING")), None)
        run_id = line.split()[1] if line else None
        print(t["id"], reader, "->", run_id or ("FAILED rc=%d %s" % (p.returncode, (p.stdout + p.stderr)[-300:])))
        staged.append({"target": t["id"], "reader": reader, "run_id": run_id})
json.dump(staged, open("scratch/_s0930b/runs_staged.json", "w"), indent=1)
