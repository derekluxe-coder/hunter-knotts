#!/usr/bin/env python
"""Re-render the one DISTINCT legible-looking control candidate at 5x for the
eye, with headroom still clamped to half the measured gap to foreign ink.

Candidate 02 from token_controls_14sep.py: native [1166,1634,154,40],
0.00% foreign ink, 18 px clearance above / 62 px below, on the line the
Transkribus pass reads as 'fity legitime levante ministro viro valentin'.

The line text is printed for the RECORD only. The expect is assigned from the
ink, not from that string -- the whole defect this session measured in c2 is an
expect taken from a machine transcription of the same ink.
"""
from PIL import Image

FRAME = "scratch/matricula/216_folio97_1777.jpg"
TOK = (1166, 1634, 154, 40)      # x, y, w, h -- the token's own ink extent
ABOVE, BELOW = 18, 62            # measured clearance to foreign ink

img = Image.open(FRAME).convert("L")
x, y, w, h = TOK
pad_up = ABOVE // 2
pad_dn = min(BELOW // 2, 46)
box = (x - 10, y - pad_up, x + w + 10, y + h + pad_dn)
crop = img.crop(box)
for scale in (5,):
    big = crop.resize((crop.size[0] * scale, crop.size[1] * scale), Image.LANCZOS)
    out = f"scratch/prep_de/_cand02_x{scale}_14sep.jpg"
    big.save(out, quality=96)
    print(f"native [{box[0]},{box[1]},{box[2] - box[0]},{box[3] - box[1]}] "
          f"-> {big.size[0]}x{big.size[1]}  {out}")

# the same token with NO clamp, purely to see what the clamp is holding back
wide = img.crop((x - 10, y - ABOVE, x + w + 10, y + h + BELOW))
wide = wide.resize((wide.size[0] * 5, wide.size[1] * 5), Image.LANCZOS)
wide.save("scratch/prep_de/_cand02_unclamped_14sep.jpg", quality=96)
print("unclamped witness (NOT a card, for the eye only): "
      "scratch/prep_de/_cand02_unclamped_14sep.jpg")
