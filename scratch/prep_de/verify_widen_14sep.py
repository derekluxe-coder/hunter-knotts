"""14 Sep staging: verify the widened control pools.

1. Global pixel-md5 dedup: none of the new batch's cards may duplicate ANY
   existing ctrl_ card (the 13 Sep lesson: duplicates counted as pool width).
2. Contact sheets for eye-grading (chair pass by the staging session).
"""
import hashlib
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
CROPS = ROOT / "scratch" / "mcp_crops"
MANIFEST = CROPS / "manifest.jsonl"
OUT = ROOT / "scratch" / "prep_de"

BATCHES = {
    "step2_225_folio43_1779": "ctrl_20260913_220934",
    "step2b_225_folio43_1779": "ctrl_20260913_220632",
    "step3_03168_03_0009R": "ctrl_20260913_220936",
    "step4_03168_03_0019L": "ctrl_20260913_220944",
    "step5_03161_03_0018": "ctrl_20260913_221008",
}


def pmd5(path):
    im = Image.open(path).convert("L")
    return hashlib.md5(im.tobytes()).hexdigest()


def main():
    # ---- global dedup ----
    existing = {}
    new_files = {}
    for line in MANIFEST.open(encoding="utf-8"):
        if not line.strip():
            continue
        e = json.loads(line)
        f = e.get("file", "")
        if f.startswith("ctrl_") and not f.endswith("_clahe.jpg"):
            new_files[f] = e  # last manifest entry per file wins
    for f, e in new_files.items():
        p = CROPS / f
        if p.exists():
            existing.setdefault(pmd5(p), []).append(f)

    print("== DEDUP CHECK (new batches vs every existing card) ==")
    dupes = 0
    batch_cards = {}
    for label, ts in BATCHES.items():
        cards = sorted(p for p in CROPS.glob(f"{ts}_*.jpg")
                       if not p.name.endswith("_clahe.jpg"))
        batch_cards[label] = cards
        for p in cards:
            h = pmd5(p)
            hits = [x for x in existing.get(h, []) if x != p.name]
            if hits:
                dupes += 1
                print(f"  DUPLICATE {p.name} == {hits}")
    print(f"  {sum(len(v) for v in batch_cards.values())} new cards, "
          f"{dupes} pixel-duplicates vs existing pool")

    # ---- contact sheets ----
    print("== CONTACT SHEETS ==")
    for label, cards in batch_cards.items():
        if not cards:
            continue
        cols = 3
        cell_w, cell_h, label_h = 640, 300, 34
        rows = (len(cards) + cols - 1) // cols
        sheet = Image.new("L", (cols * cell_w, rows * (cell_h + label_h)), 255)
        d = ImageDraw.Draw(sheet)
        for i, p in enumerate(cards):
            m = re.search(r"word=(\S+)",
                          new_files.get(p.name, {}).get("purpose", ""))
            expect = m.group(1) if m else "?"
            r, c = divmod(i, cols)
            x0, y0 = c * cell_w, r * (cell_h + label_h)
            card = Image.open(p).convert("L")
            card.thumbnail((cell_w - 20, cell_h - 20), Image.LANCZOS)
            sheet.paste(card, (x0 + 10, y0 + label_h + 10))
            d.rectangle([x0, y0, x0 + cell_w - 1, y0 + label_h + cell_h - 1],
                        outline=0)
            d.text((x0 + 8, y0 + 8),
                   f"{i:02d} {p.name[-6:]} expect={expect}", fill=0)
        out = OUT / f"ctrl_sheet_widen_14sep_{label.split('_')[0]}.png"
        sheet.save(out)
        print(f"  {out.name}: {len(cards)} cards")


if __name__ == "__main__":
    main()
