"""Ingest the m351 re-ask and the RT0025 runs."""
import os
import subprocess
import sys

ENG = "scratch/vision_test/engine"
for r in sorted(d for d in os.listdir(ENG)
                if (d.startswith("m351-c3-") or d.startswith("h1907-"))
                and os.path.isdir(os.path.join(ENG, d))):
    d = os.path.join(ENG, r)
    if not os.path.exists(os.path.join(d, "transcript.txt")):
        print("still PENDING   ", r)
        continue
    if not os.path.exists(os.path.join(d, "pending.json")):
        continue
    p = subprocess.run([sys.executable, "tools/reading_engine.py", "answer", "--run", r],
                       capture_output=True, text=True)
    out = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
    keep = [l for l in out if any(k in l for k in ("CONTROL", "VOID", "tier", "REFUSED"))]
    print("%-46s %s" % (r, " / ".join(keep[:3]) if keep else (out[-1] if out else "?")))
