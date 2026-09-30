"""Stage the marriage-entry read: one PENDING engine run per (target, required family)."""
import json, subprocess, sys
sys.path.insert(0, "scratch/_s0930c")
from targets_mr2 import IMG, SCRIPT, CTRL, TARGETS
x, y, w, h = CTRL["region"]
ctrl = f"name={CTRL['name']};image={IMG};region={x},{y},{w},{h};expect={CTRL['expect']};scale=3;pad={CTRL['pad']}"
staged = []
for t in TARGETS:
    x, y, w, h = t["region"]
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [sys.executable, "tools/reading_engine.py", "ask", "--id", t["id"], "--image", IMG,
               "--region", f"{x},{y},{w},{h}", "--scale", str(t["scale"]), "--pad", str(t["pad"]),
               "--question", t["q"], "--script", SCRIPT, "--reader", reader, "--control", ctrl]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        line = next((l for l in p.stdout.splitlines() if l.startswith("PENDING")), None)
        run_id = line.split()[1] if line else None
        print(t["id"], reader, "->", run_id or ("FAILED rc=%d %s" % (p.returncode, (p.stdout + p.stderr)[-400:])))
        staged.append({"target": t["id"], "reader": reader, "run_id": run_id})
json.dump(staged, open("scratch/_s0930c/runs_staged_mr2.json", "w"), indent=1)
