"""Re-stage the two identification bands.

They were refused on the first pass because --scale takes an INT and 1.5 was
passed. Recorded rather than quietly fixed: a refusal is the chain working, and
this one cost nothing because the engine refused instead of silently rounding.
Restaged at scale 2.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MEDIA = os.path.join(ROOT, "deploy", "main", "media")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Q_ROWS, SCRIPT_PEN  # noqa: E402

IMG = {
    "386": os.path.join(MEDIA, "386_1906_death_certificate_Delaware_Co_Harrison_Twp_rec268.jpg"),
    "387": os.path.join(MEDIA, "387_1906_death_certificate_Delaware_Co_Harrison_Twp_rec269.jpg"),
}

TARGETS = [
    {"id": "HUT386-ident", "img": "386", "region": "830,585,2520,890", "scale": "2",
     "controls": [("sex", "980,790,320,140", "Male")]},
    {"id": "GAR387-ident", "img": "387", "region": "830,585,2520,890", "scale": "2",
     "controls": [("sex", "960,770,620,165", "Female")]},
]

staged = []
for t in TARGETS:
    for reader in ["cowork-opus", "cowork-fable"]:
        cmd = [sys.executable, os.path.join(ROOT, "tools", "reading_engine.py"), "ask",
               "--id", t["id"], "--image", IMG[t["img"]], "--region", t["region"],
               "--scale", t["scale"], "--pad", "20",
               "--question", Q_ROWS, "--script", SCRIPT_PEN, "--reader", reader]
        for name, region, expect in t["controls"]:
            cmd += ["--control", "name=%s;image=%s;region=%s;expect=%s"
                    % (name, IMG[t["img"]], region, expect)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        out = (r.stdout or "") + (r.stderr or "")
        print("=" * 70)
        print("%s / %s -> rc=%d" % (t["id"], reader, r.returncode))
        for line in out.splitlines()[-6:]:
            if line.strip():
                print("   ", line.strip()[:150])
        if r.returncode == 0:
            staged.append((t["id"], reader))

print("\nSTAGED %d more runs" % len(staged))
