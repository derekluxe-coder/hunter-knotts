"""Cut and MEASURE control-card candidates for the RT0033 blind read.

The five criteria this project paid for one at a time:
  1. a single isolated word (multi-word cards are VOID)
  2. clean edges -- no foreign ink bleeding in from neighbours
  3. cut from OUTSIDE the target band (22.14(8): a control cut from the target
     destroys its own independence)
  4. clear and NAME-SHAPED (22.15(b)) -- it must calibrate the skill actually
     being tested, which here is reading a written NAME
  5. it must not ANSWER any of the step's questions, in prose or in a margin
     (22.17(3) -- step 2's c2 was the answer and the reader proved it)

TARGET BAND for this read is the parentage block, x470-1660 y2080-2610. Both
candidates come from the informant block several hundred pixels below it, and
neither is a parent's name, so 3 and 5 hold by construction rather than by
argument.

Edge ink is measured against EACH CARD'S OWN parchment tone, not a global
threshold -- 22.20(5): on a mostly-blank card a mean-minus-std threshold reads
paper texture as ink, and that metric called visibly clean cards dirty.
"""
from pathlib import Path

from PIL import Image
import statistics

ROOT = Path(__file__).resolve().parent.parent
im = Image.open(ROOT / "scratch" / "rt33_cap_a.jpg").convert("L")
out = ROOT / "scratch" / "rt33_controls"
out.mkdir(parents=True, exist_ok=True)

CANDIDATES = {
    # name            box (full-res)                eye-assigned expect
    # v1 boxes were measured AND eyed and both were dirty: 'Maynard' carried a
    # fragment of the preceding word on the left, the printed column rule on
    # the right, and the line below at the bottom; 'Modoc' was worse. Re-cut
    # tighter here. Recorded so the next session does not re-walk them.
    "cand_maynard": ((950, 2640, 1615, 2750), "Maynard"),
    "cand_modoc":   ((745, 2730, 1150, 2825), "Modoc"),
    "v2_maynard":   ((1035, 2641, 1520, 2742), "Maynard"),
    "v2_modoc":     ((775, 2745, 1105, 2818), "Modoc"),
}


def edge_ink(img):
    """Fraction of dark pixels on each 6px edge, judged against this card's own
    paper tone (median of the card) rather than a global threshold."""
    px = list(img.getdata())
    paper = statistics.median(px)
    thr = paper - 60          # clearly darker than this card's own paper
    w, h = img.size
    def frac(pts):
        if not pts:
            return 0.0
        return round(sum(1 for p in pts if p < thr) / len(pts), 4)
    top = [img.getpixel((x, y)) for y in range(0, 6) for x in range(w)]
    bot = [img.getpixel((x, y)) for y in range(h - 6, h) for x in range(w)]
    lef = [img.getpixel((x, y)) for x in range(0, 6) for y in range(h)]
    rig = [img.getpixel((x, y)) for x in range(w - 6, w) for y in range(h)]
    return {"paper_tone": paper, "thr": thr, "top": frac(top), "bottom": frac(bot),
            "left": frac(lef), "right": frac(rig)}


for name, (box, expect) in CANDIDATES.items():
    c = im.crop(box)
    m = edge_ink(c)
    big = c.resize((c.width * 4, c.height * 4), Image.LANCZOS)
    p = out / f"{name}.jpg"
    big.save(p, quality=96)
    print(f"{name}: box={box} size={c.size} -> card {big.size}")
    print(f"   expect (EYE, from the ink): {expect!r}")
    print(f"   edge ink  top={m['top']} bottom={m['bottom']} "
          f"left={m['left']} right={m['right']}   (paper tone {m['paper_tone']})")
    print()
print("LOOK AT EVERY CARD BEFORE BELIEVING ANY NUMBER (22.20(5)).")
