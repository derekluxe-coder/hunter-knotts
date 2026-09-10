"""RT0021 - ingest the blind transcripts, and QUARANTINE the two targets whose
answers were leaked to every subagent by the harness.

THE LEAK, found by two readers unprompted and confirmed against the repository:
the Claude Code harness injects the last five commit messages into every
subagent's start-up context, and commit bcb9e9e contains the sentence
"RT0021 (Elmer La Fayette Kilgore, d. 26 May 1937 Alexandria)".  So for the
targets rt21-fullname and rt21-deathdate the answer was in front of the reader
before it opened an image.  Those four runs are moved OUT of the engine
directory and never enter the ledger (the house practice for a run that was
void by construction - NEXT_SESSION section 5 item 9).

Partially affected, and declared on the reading rather than quarantined,
because the DECIDING element of each was not in the leaked sentence:
  rt21-father-name  surname "Kilgore" leaked; "Gilbert" not
  rt21-spouse       surname "Kilgore" leaked; "Laura" not
  rt21-burial       "Alexandria" leaked; "Park View Cemetery"/"May 29" not
Unaffected: rt21-mother-maiden, rt21-informant, rt21-birthplace, rt21-age.
"""
import os
import shutil
import subprocess
import sys

ENG = "scratch/vision_test/engine"
QUAR = "out/_tmp/abandoned_rt21_leak"
LEAKED_TARGETS = ("rt21-fullname", "rt21-deathdate")

os.makedirs(QUAR, exist_ok=True)

runs = sorted(d for d in os.listdir(ENG)
              if d.startswith("rt21-") and os.path.isdir(os.path.join(ENG, d)))

for r in runs:
    tid = r.split("__")[0]
    src = os.path.join(ENG, r)
    if tid in LEAKED_TARGETS:
        dst = os.path.join(QUAR, r)
        if not os.path.exists(dst):
            shutil.move(src, dst)
        key = os.path.join(ENG, r + "_key.json")
        if os.path.exists(key):
            shutil.move(key, os.path.join(QUAR, r + "_key.json"))
        print("QUARANTINED (context leak)  %s" % r)
        continue
    if not os.path.exists(os.path.join(src, "transcript.txt")):
        print("still PENDING               %s" % r)
        continue
    if not os.path.exists(os.path.join(src, "pending.json")):
        print("already ingested            %s" % r)
        continue
    p = subprocess.run([sys.executable, "tools/reading_engine.py", "answer", "--run", r],
                       capture_output=True, text=True)
    out = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
    verdict = [l for l in out if any(k in l for k in
               ("CONTROL", "VOID", "RECORDED", "OK", "REFUSED", "tier", "TIER"))]
    print("%-46s %s" % (r, " / ".join(verdict[:4]) if verdict else out[-1] if out else "?"))

open(os.path.join(QUAR, "WHY.txt"), "w", encoding="utf-8").write(__doc__)
