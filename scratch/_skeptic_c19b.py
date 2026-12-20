"""Independent re-cut: is every cards/*.jpg literally just a crop of an
original document (so it CANNOT carry an added caption), and does its sha1
match what deck.json recorded?"""
import json, os, io, hashlib
from PIL import Image

FC = r"C:\users\derek\hunter-knotts\scratch\flashcards"
d = json.load(open(os.path.join(FC, "deck.json"), encoding="utf-8"))
JQ = d["jpeg"]
print("deck jpeg settings:", JQ)
Q = JQ.get("quality", 95)
SS = JQ.get("subsampling", 0)
if isinstance(SS, str):
    SS = 0


def cut(src, region, scale):
    im = Image.open(src)
    if region:
        x, y, w, h = region
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), im.width - x), min(int(h), im.height - y)
        im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    return im


sha_ok = recut_ok = 0
missing_src, sha_bad, recut_bad = [], [], []
for r in d["cards"]:
    cid = r["card_id"]
    p = os.path.join(FC, "cards", cid + ".jpg")
    disk = hashlib.sha1(open(p, "rb").read()).hexdigest()
    if disk == r["card_sha1"]:
        sha_ok += 1
    else:
        sha_bad.append((cid, disk[:12], r["card_sha1"][:12]))
    src = r["source"]["absolute_path"]
    if not os.path.exists(src):
        missing_src.append((cid, src))
        continue
    ssha = hashlib.sha256(open(src, "rb").read()).hexdigest()
    im = cut(src, r["region_native"], r["deck_scale"])
    b = io.BytesIO()
    im.save(b, "JPEG", quality=Q, subsampling=SS)
    same = hashlib.sha1(b.getvalue()).hexdigest() == disk
    if same and ssha == r["source_sha256"]:
        recut_ok += 1
    else:
        recut_bad.append((cid, "bytes_match=%s" % same,
                          "src_sha_match=%s" % (ssha == r["source_sha256"])))

n = len(d["cards"])
print("cards:", n)
print("card_sha1 on disk == deck.json:", sha_ok, "mismatched:", sha_bad)
print("source file missing:", missing_src)
print("card is byte-identical to a fresh crop of its source:", recut_ok)
print("re-cut failures:", recut_bad[:8])
