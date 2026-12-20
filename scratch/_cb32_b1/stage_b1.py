"""Stage batch 1: one PENDING engine run per (target, required reader family). Stages only;
dispatch is scratch/_s0930b/wt_dispatch.py. Writes scratch/_cb32_b1/runs_staged_b1.json."""
import json, subprocess, sys
sys.path.insert(0, "scratch/_cb32_b1")
from targets_b1 import CTRL, TARGETS
staged = []
for t in TARGETS:
    c = CTRL[t["ctrl"]]; cx, cy, cw, ch = c["region"]
    ctrl = f"name={c['name']};image={c['image']};region={cx},{cy},{cw},{ch};expect={c['expect']};scale=3;pad={c['pad']}"
    x, y, w, h = t["region"]
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [sys.executable, "tools/reading_engine.py", "ask", "--id", t["id"], "--image", t["img"],
               "--region", f"{x},{y},{w},{h}", "--scale", str(t["scale"]), "--pad", str(t["pad"]),
               "--question", t["q"], "--script", t["script"], "--reader", reader, "--control", ctrl]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        line = next((l for l in p.stdout.splitlines() if l.startswith("PENDING")), None)
        run_id = line.split()[1] if line else None
        print(t["id"], reader, "->", run_id or ("FAILED rc=%d %s" % (p.returncode, (p.stdout + p.stderr)[-500:])))
        staged.append({"target": t["id"], "event": t["event"], "reader": reader, "run_id": run_id})
json.dump(staged, open("scratch/_cb32_b1/runs_staged_b1.json", "w"), indent=1)
