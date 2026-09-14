#!/usr/bin/env python
"""Identify which archival frame 216_folio97_1777.jpg actually IS, by pixels.

The '216' prefix is not a Matricula frame number -- the archive's scheme is
DAW_Amtsbuecher-aus-Pfarreien_<vol>_<fiche>_<NNNN>.jpg and no '216' appears in
any frame map. Transkribus holds only the uploaded file name, no archival
pointer. So the name cannot tell us the neighbour; the image has to.

Method: downscale every local matricula frame to a 32x32 grayscale signature
and rank by mean absolute difference against the target. An exact or near
match identifies volume+fiche+frame, and then +/-1 is the adjacent folio.
Local only -- no network, no credits.
"""
import glob
import os

import numpy as np
from PIL import Image

TARGET = "scratch/matricula/216_folio97_1777.jpg"
SIG = 32


def sig(path):
    im = Image.open(path).convert("L").resize((SIG, SIG), Image.LANCZOS)
    a = np.asarray(im, dtype=float)
    return (a - a.mean()) / (a.std() + 1e-6)


t = sig(TARGET)
tw, th = Image.open(TARGET).size
print(f"target {os.path.basename(TARGET)}  {tw}x{th}\n")

rows = []
for f in sorted(glob.glob("scratch/matricula/*.jpg")):
    if os.path.abspath(f) == os.path.abspath(TARGET):
        continue
    try:
        s = sig(f)
        w, h = Image.open(f).size
    except Exception:
        continue
    rows.append((float(np.abs(s - t).mean()), os.path.basename(f), w, h))

rows.sort()
print(f"{len(rows)} local frames compared. Nearest 15 by 32x32 signature:\n")
print(f"{'dist':>7}  {'frame':38} {'size':>12}  {'same h?':>7}")
for d, name, w, h in rows[:15]:
    print(f"{d:7.4f}  {name:38} {w:5d}x{h:<5d}  {'YES' if h == th else '':>7}")

same_h = [r for r in rows if r[3] == th]
print(f"\n{len(same_h)} local frames share the target's exact height ({th}px):")
for d, name, w, h in same_h[:15]:
    print(f"{d:7.4f}  {name:38} {w:5d}x{h:<5d}")
print("\nA distance near 0 = the same page. Anything above ~0.9 is unrelated "
      "content at the same scan settings.")
