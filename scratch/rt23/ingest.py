"""RT0023 - ingest the 1900 Pipe Creek transcripts."""
import os
import subprocess
import sys

ENG = "scratch/vision_test/engine"
for r in sorted(d for d in os.listdir(ENG)
                if d.startswith("rt23-") and os.path.isdir(os.path.join(ENG, d))):
    d = os.path.join(ENG, r)
    if not os.path.exists(os.path.join(d, "transcript.txt")):
        print("still PENDING   ", r)
        continue
    if not os.path.exists(os.path.join(d, "pending.json")):
        print("already ingested", r)
        continue
    p = subprocess.run([sys.executable, "tools/reading_engine.py", "answer", "--run", r],
                       capture_output=True, text=True)
    out = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
    keep = [l for l in out if any(k in l for k in ("CONTROL", "VOID", "tier", "REFUSED"))]
    print("%-44s %s" % (r, " / ".join(keep[:3]) if keep else (out[-1] if out else "?")))
