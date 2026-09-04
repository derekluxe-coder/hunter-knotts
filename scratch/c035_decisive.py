# -*- coding: utf-8 -*-
"""C035 decisive crop reads: Agnes Heinlein burial candidates, 03160 deaths."""
import json, subprocess, sys, os, datetime, io

WS = r"C:\Users\derek\hunter-knotts"
CTL_G = "name=g;base=JXKQUDSXOQEVCLJFWWVORHPL;region=1989,2197,191,69;expect=Georgi"
CTL_B = "name=b;base=JXKQUDSXOQEVCLJFWWVORHPL;region=882,1205,162,67;expect=B"
FR = os.path.join(WS, "scratch", "c035")

JOBS = [
 ("c035-dec-08_0026-p46low",
  os.path.join(FR, "08_0026.jpg"), "0,900,1500,2738", 3,
  "This is a magnified crop of the lower part of page 46 (left page) of the Mechenried burial register, entries of 1777-1778. Transcribe EVERY entry in this crop: date, deceased's name, spouse or parent named. Is there an entry for AGNES — Agnes Brünner / Agnes Brüner / Agnes nata Heinlein, wife of Caspar Brünner? If yes transcribe that entry letter by letter. Do not guess at unclear strokes."),
 ("c035-dec-08_0027-jan1779",
  os.path.join(FR, "08_0027.jpg"), "0,0,2994,1400", 3,
  "This is the top half of a double page of the Mechenried burial register covering 1778 into early 1779. A scan found a probable BRÜNER-surname entry dated January 1779 (possibly mentioning Klein Steinach). Transcribe every entry you can in this crop, date + name + spouse. Find the Brünner entry and transcribe it letter by letter — who is it, and is the deceased AGNES, wife of Caspar Brünner? Do not guess."),
 ("c035-dec-08_0029-r3",
  os.path.join(FR, "08_0029.jpg"), "1500,0,3005,1400", 3,
  "This is the top half of the RIGHT page of a Mechenried burial register double page. A scan flagged the third entry (row ~3) as possibly reading 'Agnes Br[ü]nn[er]'. Transcribe the first six entries of this page letter by letter: date, name, spouse. State exactly what the third entry reads. Do not guess at unclear strokes — mark them [?]."),
]

log = io.open(os.path.join(FR, "decisive_results.jsonl"), "a", encoding="utf-8")
for tid, img, region, scale, q in JOBS:
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] RUN {tid}", flush=True)
    cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask",
           "--id", tid, "--image", img, "--region", region, "--scale", str(scale),
           "--question", q, "--control", CTL_G, "--control", CTL_B, "--reader", "claude-opus"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WS, timeout=1200)
    tail = "\n".join((r.stdout or "").strip().splitlines()[-3:])
    print("   ->", tail[:250], flush=True)
    log.write(json.dumps({"target": tid, "rc": r.returncode, "summary": tail,
                          "ts": datetime.datetime.now().isoformat(timespec="seconds")},
                         ensure_ascii=False) + "\n")
    log.flush()
print("C035 DECISIVE DONE", flush=True)
