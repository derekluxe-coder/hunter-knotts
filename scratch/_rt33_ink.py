"""RT0033 control cutting, from INK — not from rectangles.

Four rectangle-cut candidates were rejected by eye on 17 Sep (boxes recorded in
scratch/RT0033_STAGING.md, never to be re-cut). The lesson there was that this
hand is tightly spaced: a rectangle either clips the word or imports its
neighbour. So this cuts from the word's OWN ink, the way
scratch/prep_de/seg_controls_13sep.py does for the German frames — except that
frame had Transkribus PAGE XML to supply line polygons and this certificate has
none, so lines and words are found by projection profile instead.

Threshold rule, learned the hard way (22.20(5), 22.22(5)): measure against THIS
CROP'S OWN paper tone, never a global histogram, and LOOK at the overlay before
believing any number. The first pass here used paper*0.62 = 157 and swallowed
the faint printed "TO THE BEST OF MY KNOWLEDGE" caption plus the form's ruled
lines, merging the whole block into one 1016px "word". Pen ink on this
certificate is near-black; the printed caption is mid-grey. The threshold is
therefore a PEN-INK threshold, stated and checked, not a paper-relative one.

Nothing here stamps a card. It writes candidates + measurements + an overlay;
the eye decides.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

SRC = "scratch/rt33_cap_a.jpg"
OUT = "scratch/_rt33_ink"
# The informant block, trimmed INSIDE the form's printed rules (measured off
# _block_ctx_x2.png: top rule y~2593-2605, bottom rule y~2824-2848, right
# column rule x~1596). Structurally outside the parentage target band
# (x 470-1660, y 2080-2610) and answers none of its questions.
BLOCK = (620, 2610, 1590, 2820)
PEN = 110       # pen ink is near-black; the printed caption sits ~150-200
MIN_W = 55      # narrower than this is a fragment, not a word


def runs(v, lo):
    """Contiguous [start, end) spans where v > lo."""
    out, s = [], None
    for i, x in enumerate(v):
        if x > lo and s is None:
            s = i
        elif x <= lo and s is not None:
            out.append((s, i))
            s = None
    if s is not None:
        out.append((s, len(v)))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    full = Image.open(SRC).convert("L")
    bx1, by1, bx2, by2 = BLOCK
    g = np.asarray(full.crop(BLOCK)).astype(np.int16)

    # state the tone distribution so the threshold is a measurement, not a guess
    for lo, hi in ((0, 90), (90, 110), (110, 150), (150, 200), (200, 256)):
        frac = float(((g >= lo) & (g < hi)).mean())
        print(f"  tone {lo:3d}-{hi:3d}: {frac:7.4f}")
    mask = g < PEN
    print(f"block {BLOCK}  pen_threshold={PEN}  pen_ink_fraction={mask.mean():.4f}")

    rowsum = mask.sum(axis=1)
    lines = [(a, b) for a, b in runs(rowsum, 2) if b - a >= 12]
    print(f"\n{len(lines)} pen-ink line(s):")

    ov = full.crop(BLOCK).convert("RGB")
    d = ImageDraw.Draw(ov)
    recs = []
    for li, (ly1, ly2) in enumerate(lines):
        band = mask[ly1:ly2, :]
        colsum = band.sum(axis=0)
        spans = runs(colsum, 0)
        merged = []
        for a, b in spans:
            if merged and a - merged[-1][1] < 9:
                merged[-1] = (merged[-1][0], b)
            else:
                merged.append((a, b))
        merged = [(a, b) for a, b in merged if b - a >= MIN_W]
        print(f"  line {li}: y {by1+ly1}-{by1+ly2} ({ly2-ly1}px), "
              f"{len(merged)} span(s) >= {MIN_W}px")
        d.rectangle([0, ly1, ov.width - 1, ly2], outline=(255, 0, 0), width=2)
        for wi, (wx1, wx2) in enumerate(merged):
            sub = mask[ly1:ly2, wx1:wx2]
            nz = np.nonzero(sub.sum(axis=1))[0]
            if not len(nz):
                continue
            ty1, ty2 = ly1 + int(nz[0]), ly1 + int(nz[-1]) + 1
            d.rectangle([wx1, ty1, wx2, ty2], outline=(0, 160, 255), width=2)

            # pad, clamped to half the gap to the nearest OTHER pen-ink line
            up = [b for (a, b) in lines if b <= ty1]
            dn = [a for (a, b) in lines if a >= ty2]
            gap_up = (ty1 - max(up)) if up else 40
            gap_dn = (min(dn) - ty2) if dn else 40
            pad_t, pad_b, pad_x = (max(3, min(18, gap_up // 2)),
                                   max(3, min(18, gap_dn // 2)), 8)
            px1, py1 = bx1 + wx1 - pad_x, by1 + ty1 - pad_t
            px2, py2 = bx1 + wx2 + pad_x, by1 + ty2 + pad_b
            card = full.crop((px1, py1, px2, py2))
            cm = np.asarray(card).astype(np.int16) < PEN
            e = 6
            edges = dict(top=float(cm[:e, :].mean()), bottom=float(cm[-e:, :].mean()),
                         left=float(cm[:, :e].mean()), right=float(cm[:, -e:].mean()))
            name = f"rt33ink_L{li}W{wi}"
            card.resize((card.width * 4, card.height * 4),
                        Image.LANCZOS).save(f"{OUT}/{name}_x4.png")
            recs.append(dict(name=name, native_box=[px1, py1, px2, py2],
                             native_size=[px2 - px1, py2 - py1],
                             pad=dict(x=pad_x, top=pad_t, bottom=pad_b),
                             gap_to_line_above=int(gap_up),
                             gap_to_line_below=int(gap_dn),
                             pen_threshold=PEN,
                             edge_ink_fraction={k: round(v, 4)
                                                for k, v in edges.items()}))
            print(f"    {name:14s} native {px2-px1:4d}x{py2-py1:3d} "
                  f"@({px1},{py1})  gapU{gap_up:3d} gapD{gap_dn:3d}  "
                  f"edges t{edges['top']:.3f} b{edges['bottom']:.3f} "
                  f"l{edges['left']:.3f} r{edges['right']:.3f}")
    ov.resize((ov.width * 2, ov.height * 2),
              Image.LANCZOS).save(f"{OUT}/_overlay_x2.png")
    json.dump(recs, open(f"{OUT}/candidates.json", "w"), indent=1)
    print(f"\n{len(recs)} candidate card(s) at 4x + _overlay_x2.png. "
          f"NOTHING IS STAMPED — eye every card before use.")


if __name__ == "__main__":
    sys.exit(main())
