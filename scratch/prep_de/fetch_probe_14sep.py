#!/usr/bin/env python
"""Fetch a bracket of candidate Matricula frames and rank them against
216_folio97_1777.jpg by pixel signature, to locate the folio adjacent to
folio 97 in the same register.

Free: Matricula is an open archive, no login, no token. Human-paced at 2.5 s
between requests per rule 6 (this is not Ancestry/FamilySearch; the pacing is
kept anyway). Every fetch is logged by bg_matricula_fetch to
scratch/matricula/fetch_log.jsonl.

Working hypothesis under test (NOT assumed -- the pixels decide):
the Transkribus collection titles 08_0025_folios44-45 .. 08_0028_folios50-51
map frame N to folios (2N-6, 2N-5) in volume 03160 fiche 08. Fiche 08 ends at
frame 0029 (folios 52-53), so folio 97 would fall about 21 frames into fiche
09 if the fiches concatenate. Caveat recorded: the '216' prefix does NOT
reconcile with a flat index into this volume, so the chain may be wrong --
which is exactly why this probes a bracket and compares pixels.

Usage: python scratch/prep_de/fetch_probe_14sep.py 03160 09_0018 09_0019 ...
"""
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image

TARGET = "scratch/matricula/216_folio97_1777.jpg"
SIG = 32
PACE = 2.5


def sig(path):
    im = Image.open(path).convert("L").resize((SIG, SIG), Image.LANCZOS)
    a = np.asarray(im, dtype=float)
    return (a - a.mean()) / (a.std() + 1e-6)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    vol, frames = sys.argv[1], sys.argv[2:]
    t = sig(TARGET)
    tw, th = Image.open(TARGET).size
    print(f"target {tw}x{th}\n")
    rows = []
    for i, fr in enumerate(frames):
        path = f"scratch/matricula/{vol}_{fr}.jpg"
        if not os.path.exists(path):
            if i:
                time.sleep(PACE)
            r = subprocess.run([sys.executable, "scratch/bg_matricula_fetch.py",
                                vol, fr], capture_output=True, text=True)
            if not os.path.exists(path):
                print(f"  {vol}_{fr}: FETCH FAILED "
                      f"{(r.stdout + r.stderr).strip()[:120]}")
                continue
        try:
            w, h = Image.open(path).size
            d = float(np.abs(sig(path) - t).mean())
        except Exception as exc:
            print(f"  {vol}_{fr}: unreadable {exc!r}")
            continue
        rows.append((d, f"{vol}_{fr}", w, h, os.path.getsize(path)))
        print(f"  {vol}_{fr}: {w}x{h}  {os.path.getsize(path)/1024:6.0f} KB  "
              f"dist={d:.4f}")

    rows.sort()
    print(f"\nranked ({len(rows)} frames):")
    for d, name, w, h, b in rows:
        flag = "  <== SAME PAGE" if d < 0.08 else ("  <- close" if d < 0.20 else "")
        print(f"  {d:7.4f}  {name:16} {w:5d}x{h:<5d}{flag}")
    if rows and rows[0][0] >= 0.08:
        print("\nNo frame matched. The register/volume chain is wrong -- widen "
              "the bracket or reconsider the volume, do not assume.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
