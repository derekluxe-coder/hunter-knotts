#!/usr/bin/env python
"""Cut and register step 1's replacement control c2.

Card:    03160_08_0027, native [2229,887,166,58] (token bbox + 5 px)
Expect:  Dominico  -- ASSIGNED FROM THE INK ONLY. No transcript or PAGE XML
         exists for this frame locally, so there is no machine reading of this
         ink anywhere for the expect to have come from. That is the phase-1
         defect (an expect taken from lead-grade Transkribus output) closed at
         its source, per Derek's standing rule NEXT_SESSION 22.15(a).
Why it qualifies where the whole 216_folio97_1777 pool failed:
  * NAME-SHAPED: a capitalised eight-letter Latin given name, which exercises
    the skill step 1's questions actually need (22.15(b));
  * ASCENDERS INTACT: 27% of the glyph height is ascender/descender, against
    a parocho card that was essentially all x-height;
  * COMPLETE: no own ink touches any card edge -- nothing shaved;
  * CLEAN: 21 px of foreign ink in one speck (2.3%), no neighbouring letter;
  * SAME HAND: same register series, 1777, hand matched by eye against the
    step-1 target (the looping Ibidem capital, the est ligature, same nib);
  * SAFE: not an answer to any of step 1's three questions, and deliberately
    NOT a Bruenner/Gruenner/Schmitt/Hein- shape -- candidates of that shape
    were rejected outright because they are the cells C019/C035 turn on.
Pre-scaled 6x LANCZOS, the documented practice for same-hand exemplars.
"""
import json
import os
import time

from PIL import Image

STEM = "03160_08_0027"
BOX = (2229, 887, 166, 58)
EXPECT = "Dominico"
SCALE = 6
OUT = "scratch/mcp_crops"
MANIFEST = os.path.join(OUT, "manifest.jsonl")

ts = time.strftime("%Y%m%d_%H%M%S")
name = f"ctrl_{ts}_00"
path = os.path.join(OUT, f"{name}.jpg")
if os.path.exists(path):
    raise SystemExit(f"REFUSED: {path} exists (name collision)")

img = Image.open(f"scratch/matricula/{STEM}.jpg").convert("L")
x, y, w, h = BOX
crop = img.crop((x, y, x + w, y + h))
big = crop.resize((w * SCALE, h * SCALE), Image.LANCZOS)
big.save(path, quality=96)
print(f"cut {name}.jpg  native [{x},{y},{w},{h}] -> {big.size[0]}x{big.size[1]}")

rec = {
    "base_id": STEM,
    "file": f"{name}.jpg",
    "native": [x, y, w, h],
    "region": [x, y, w, h],
    "scale": SCALE,
    "foreign_ink_pct": 2.32,
    "expect": EXPECT,
    "purpose": (
        f"CONTROL for certify step 1, cut 14 Sep. Frame {STEM} = the "
        f"collection's '08_0027_folios48-49.jpg', a 1777 folio pair from the "
        f"same register series as the step-1 target and in the SAME HAND "
        f"(matched by eye: the looping Ibidem capital, the est ligature, same "
        f"nib). EXPECT '{EXPECT}' ASSIGNED FROM INK ONLY - this frame has no "
        f"local transcript or PAGE XML, so no machine reading of it exists. "
        f"Word-blob cut (horizontal dilation), bbox + 5px: no own ink on any "
        f"card edge, 21px foreign in one speck, 27% ascender/descender "
        f"content. Cut from a DIFFERENT FRAME than the target, so trivially "
        f"outside the target band (22.14(8)). Not an answer to any step-1 "
        f"question; Bruenner/Gruenner/Schmitt/Hein- shaped candidates were "
        f"rejected outright as C019/C035 contamination. CONFIRM BY EYE BEFORE "
        f"USE - confirmed at 6x by the orchestrator, 14 Sep."
    ),
    "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
}
with open(MANIFEST, "a", encoding="utf-8") as f:
    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"manifest += {name}.jpg  expect={EXPECT!r}")
print(f"\nCARD ID FOR certify.py:  {name}")
