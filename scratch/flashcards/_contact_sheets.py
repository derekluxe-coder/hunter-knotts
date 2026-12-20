"""One-off auditor helper: stack every deck card into a few contact sheets so a
human/agent can eyeball the whole deck. KEY-BEARING (expects are printed)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
deck = json.load(open(os.path.join(HERE, "deck.json"), encoding="utf-8"))
cards = deck["cards"]
try:
    F = ImageFont.truetype("arial.ttf", 22)
except Exception:
    F = ImageFont.load_default()
PER = 10
H = 150
CAPW = 300
MAXW = 1250
out = os.path.join(HERE, "_sheets")
os.makedirs(out, exist_ok=True)
for s in range((len(cards) + PER - 1) // PER):
    grp = cards[s * PER:(s + 1) * PER]
    thumbs = []
    for c in grp:
        im = Image.open(os.path.join(HERE, c["card_file"])).convert("RGB")
        w = int(im.width * H / im.height)
        if w > MAXW:
            w = MAXW
        thumbs.append((c, im.resize((w, H), Image.LANCZOS)))
    W = CAPW + max(t.width for _, t in thumbs) + 20
    sheet = Image.new("RGB", (W, len(thumbs) * (H + 10) + 10), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    y = 6
    for c, t in thumbs:
        d.text((6, y + 4), c["card_id"], font=F, fill=(0, 0, 0))
        d.text((6, y + 32), "= " + c["expect"], font=F, fill=(150, 0, 0))
        d.text((6, y + 60), f"{t.width}x{H} of {c['ink']['card_px'][0]}x{c['ink']['card_px'][1]}",
               font=F, fill=(90, 90, 90))
        sheet.paste(t, (CAPW, y))
        d.rectangle((CAPW - 1, y - 1, CAPW + t.width, y + H), outline=(220, 0, 160))
        y += H + 10
    p = os.path.join(out, f"sheet{s+1}.jpg")
    sheet.save(p, "JPEG", quality=90)
    print(p, sheet.size)
