#!/usr/bin/env python
"""Identify the register volume by testing the FLAT-IMAGE-NUMBER hypothesis
against TWO known images at once.

Hypothesis: the '216'/'225'/'228' prefixes are Matricula viewer image numbers,
i.e. flat positions across a whole register, while the folio numbers restart
per section (baptisms f.97 in 1777, marriages f.43 in 1779, deaths f.39 in
1776 -- folios falling as image numbers rise is the signature of sectioned
foliation).

The test is joint and therefore strong: a volume is only accepted if its flat
image 216 matches 216_folio97_1777.jpg AND its flat image 225 matches
225_folio43_1779.jpg. One coincidence is possible; two is not.

Only volumes with >=228 frames can carry image 228, so 03158 (92) and 03161
(114) are excluded outright.
"""
import base64
import json
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image

MAPS = {v: f"record/archives/matricula_{v}_frames.json"
        for v in ("03159", "03160", "03168")}
KNOWN = {216: "scratch/matricula/216_folio97_1777.jpg",
         225: "scratch/matricula/225_folio43_1779.jpg"}
SIG = 32
PACE = 2.5


def sig(path):
    im = Image.open(path).convert("L").resize((SIG, SIG), Image.LANCZOS)
    a = np.asarray(im, dtype=float)
    return (a - a.mean()) / (a.std() + 1e-6)


targets = {n: sig(p) for n, p in KNOWN.items()}
for n, p in KNOWN.items():
    print(f"known image {n}: {os.path.basename(p)} {Image.open(p).size}")

plan = []
for vol, mp in MAPS.items():
    keys = sorted(json.load(open(mp, encoding="utf-8")))
    print(f"\n{vol}: {len(keys)} frames")
    for n in KNOWN:
        for base, label in ((1, "1-based"), (0, "0-based")):
            idx = n - base
            if 0 <= idx < len(keys):
                plan.append((vol, keys[idx], n, label))
                print(f"  image {n} {label:8} -> {keys[idx]}")

seen, results = set(), []
for i, (vol, frame, n, label) in enumerate(plan):
    if (vol, frame) in seen:
        continue
    seen.add((vol, frame))
    path = f"scratch/matricula/{vol}_{frame}.jpg"
    if not os.path.exists(path):
        time.sleep(PACE)
        subprocess.run([sys.executable, "scratch/bg_matricula_fetch.py", vol, frame],
                       capture_output=True, text=True)
    if not os.path.exists(path):
        print(f"  FETCH FAILED {vol}_{frame}")
        continue
    try:
        d = float(np.abs(sig(path) - targets[n]).mean())
    except Exception as exc:
        print(f"  unreadable {vol}_{frame}: {exc!r}")
        continue
    results.append((d, vol, frame, n, label, Image.open(path).size))

results.sort()
print("\n=== ranked against the image each candidate is supposed to BE ===")
for d, vol, frame, n, label, size in results:
    flag = "  <== MATCH" if d < 0.08 else ""
    print(f"  {d:7.4f}  {vol}_{frame:8} vs known {n} ({label})  "
          f"{size[0]}x{size[1]}{flag}")

matched = [r for r in results if r[0] < 0.08]
if matched:
    vols = {r[1] for r in matched}
    print(f"\nMATCHED volume(s): {vols}. Confirm BOTH known images matched the "
          f"same volume and indexing convention before trusting it.")
else:
    print("\nNO MATCH under the flat-image-number hypothesis. The prefix means "
          "something else; do not guess the neighbour from it.")
