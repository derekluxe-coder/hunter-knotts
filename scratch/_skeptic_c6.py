import json, hashlib, io, os
from PIL import Image

HERE = "C:/users/derek/hunter-knotts"
os.chdir(HERE)
d = json.load(open("scratch/flashcards/deck.json", encoding="utf-8"))
cs = d["cards"]


def cut(p, region, scale):
    im = Image.open(p)
    if region:
        x, y, w, h = region
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), im.width - x), min(int(h), im.height - y)
        im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    return im


bad = []
okc = 0
oob = 0
for c in cs:
    twin = c["source"]["byte_identical_copies"][0]
    reg = c["region_native"]
    sc = c["deck_scale"]
    im0 = Image.open(twin)
    x, y, w, h = reg
    if x + w > im0.width or y + h > im0.height:
        oob += 1
    b = io.BytesIO()
    cut(twin, reg, sc).save(b, "JPEG",
                            quality=c["card_jpeg"]["quality"],
                            subsampling=c["card_jpeg"]["subsampling"])
    s = hashlib.sha1(b.getvalue()).hexdigest()
    disk = hashlib.sha1(
        open(os.path.join("scratch/flashcards", c["card_file"]), "rb").read()).hexdigest()
    if s == c["card_sha1"] == disk:
        okc += 1
    else:
        bad.append((c["card_id"], c["expect"], twin, s, c["card_sha1"], disk))

print("cards re-cut FROM THE DEPLOY TWIN reproducing the shipped card byte-for-byte:",
      okc, "of", len(cs))
print("regions out of bounds of the deploy twin (silently clamped):", oob)
for x in bad[:10]:
    print("MISMATCH", x)
