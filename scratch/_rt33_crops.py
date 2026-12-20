"""Overview + full-resolution crops of the RT0033 capture.

The question that decides the whole read: are this certificate's ENTRIES
typewritten or handwritten? record/policy.json lets the orchestrator read
typed/printed text at magnification with the OCR cross-check and needs no
engine target; a HANDWRITTEN entry needs two blind reader families, and
cowork-fable is credit-blocked tonight. So the hand is established by looking,
before anything is transcribed or registered.

Crops are cut from the FULL-RESOLUTION file (NEXT_SESSION: blind-folder images
crop from the full-res file, never a downsized one).
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
src = ROOT / "scratch" / "rt33_cap_a.jpg"
out = ROOT / "scratch" / "rt33_crops"
out.mkdir(parents=True, exist_ok=True)

im = Image.open(src)
W, H = im.size
print(f"source {src.name}  {W}x{H}")

# Overview, readable in one look
ov = im.copy()
ov.thumbnail((1600, 1600), Image.LANCZOS)
ov.save(out / "overview.jpg", quality=92)
print("overview:", ov.size)

# Horizontal bands across the whole sheet, full resolution, generous overlap.
# A 1917 Indiana certificate puts personal/parentage data in the upper-middle
# and the medical certification lower down; banding the whole sheet avoids
# guessing where a field is before having looked at it.
bands = 6
overlap = int(H * 0.04)
for i in range(bands):
    y0 = max(0, int(H * i / bands) - overlap)
    y1 = min(H, int(H * (i + 1) / bands) + overlap)
    crop = im.crop((0, y0, W, y1))
    # upscale modestly so faint pen strokes survive JPEG
    crop = crop.resize((int(crop.width * 1.5), int(crop.height * 1.5)),
                       Image.LANCZOS)
    p = out / f"band{i}_y{y0}-{y1}.jpg"
    crop.save(p, quality=95)
    print(f"  {p.name}  {crop.size}")
print("\ndone")
