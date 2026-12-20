import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont

FC = r"C:\users\derek\hunter-knotts\scratch\flashcards"
d = json.load(open(os.path.join(FC, "deck.json"), encoding="utf-8"))


def load_font(size):
    for name in ("DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    try:
        return ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


fb, fs = load_font(34), load_font(20)


def textw(s, f):
    p = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    b = p.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


pad, head = 24, 96
LINE3 = ("KEY-BEARING contact strip - auditor only. "
         "Never show eye/ to a model under test.")
EXP = "   " + "expect" + chr(58) + " "

badhead, badfoot, badW, clipped = [], [], [], []
for r in d["cards"]:
    cid = r["card_id"]
    c = Image.open(os.path.join(FC, "cards", cid + ".jpg")).convert("RGB")
    e = Image.open(os.path.join(FC, "eye", cid + ".jpg")).convert("RGB")
    vw, vh = c.size
    if vw > 1600:
        s = 1600 / vw
        vw, vh = int(vw * s), int(vh * s)
    ink = r["ink"]["edge_ink_fraction"]
    l1 = cid + EXP + r["expect"]
    l2 = ("%s  region %s  x%s  %sx%spx   edge-ink T%.3f B%.3f L%.3f R%.3f "
          "(SCREEN ONLY)") % (
        r["source"]["recorded_path"], r["region_native"], r["deck_scale"],
        r["ink"]["card_px"][0], r["ink"]["card_px"][1],
        ink["top"], ink["bottom"], ink["left"], ink["right"])
    W = max(vw, textw(l1, fb), textw(l2, fs), textw(LINE3, fs)) + pad * 2
    H = vh + head + pad * 2 + 30
    if (W, H) != e.size:
        badW.append((cid, (W, H), e.size))
    for s_, f_ in ((l1, fb), (l2, fs), (LINE3, fs)):
        if pad + textw(s_, f_) > e.size[0] - 1:
            clipped.append((cid, s_[:45]))
    strip = Image.new("RGB", (e.size[0], H), (245, 245, 245))
    dr = ImageDraw.Draw(strip)
    dr.text((pad, 14), l1, font=fb, fill=(10, 10, 10))
    dr.text((pad, 58), l2, font=fs, fill=(70, 70, 70))
    dr.text((pad, head + vh + 12), LINE3, font=fs, fill=(150, 0, 0))
    A = np.asarray(strip.crop((0, 0, e.size[0], 54)), float)
    B = np.asarray(e.crop((0, 0, e.size[0], 54)), float)
    dh = float(np.abs(A - B).mean())
    if dh > 4:
        badhead.append((cid, round(dh, 2)))
    fy = head + vh + 8
    A2 = np.asarray(strip.crop((0, fy, e.size[0], min(H, fy + 30))), float)
    B2 = np.asarray(e.crop((0, fy, e.size[0], min(e.size[1], fy + 30))), float)
    df = float(np.abs(A2 - B2).mean())
    if df > 4:
        badfoot.append((cid, round(df, 2)))

print("cards checked:", len(d["cards"]))
print("strip size != formula:", badW)
print("text wider than strip (clipped):", clipped)
print("headers NOT matching re-rendered id+answer line:", badhead)
print("footers NOT matching the KEY-BEARING line:", badfoot)
