import json, os, re, collections, statistics
from xml.etree import ElementTree as ET
ROOT = r"C:\users\derek\hunter-knotts"
TK = os.path.join(ROOT, "scratch", "tk_results")
wl = json.load(open(os.path.join(ROOT, "record/work_ledger.json")))["items"]
tk = [i for i in wl if i["type"] == "transkribus_read" and i["status"] == "prepped"]
keys = [i["key"] for i in tk]

# char total measured by KEY stem
tot = 0
n_ok = 0
for k in keys:
    fp = os.path.join(TK, k + ".txt")
    if os.path.exists(fp):
        tot += len(open(fp, encoding="utf-8", errors="replace").read())
        n_ok += 1
print("by-key .txt found:", n_ok, "of", len(keys), "| total chars:", tot)

# distinct physical page after stripping variant suffixes
def base(k):
    b = k
    for suf in ("_titan", "_kurrent27457", "_kurrent", ".jpg", "."):
        if b.endswith(suf):
            b = b[: -len(suf)]
    b = re.sub(r"(_titan|_kurrent\d*|\.jpg)+$", "", b)
    b = b.rstrip(".")
    return b
bases = collections.Counter(base(k) for k in keys)
print("distinct physical pages (variant-stripped):", len(bases))
print("film prefix distribution:",
      collections.Counter(k.split("_")[0] for k in keys).most_common(8))

# how many transcripts correspond to an already-registered source
srcs = json.load(open(os.path.join(ROOT, "record/sources.json")))
imgs = [s.get("image") or "" for s in srcs if isinstance(s, dict)]
hits = []
for k in keys:
    b = base(k)
    for im in imgs:
        stem = os.path.splitext(os.path.basename(im))[0]
        if b and (b in stem or stem.endswith(b)):
            hits.append((k, im))
            break
print("transcripts matching a registered source image:", len(set(h[0] for h in hits)))
for h in sorted(set(hits))[:12]:
    print("   ", h[0], "->", h[1])

# XML page size vs registered media dimensions for 216/225/228
try:
    from PIL import Image
    have_pil = True
except Exception:
    have_pil = False
print("\nPIL available:", have_pil)
for stem, media in (
    ("216_folio97_1777", "216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg"),
    ("225_folio43_1779", "225_Mechenried_marriages_folio43_1779_Glueckert_Bruenner.jpg"),
    ("228_folio39_1776", "228_Mechenried_marriages_folio39_1776_KASPAR_BRUENNER_marriage.jpg"),
):
    xp = os.path.join(TK, stem + ".page.xml")
    if not os.path.exists(xp):
        print(stem, "XML MISSING")
        continue
    root = ET.parse(xp).getroot()
    pg = None
    for el in root.iter():
        if el.tag.endswith("Page"):
            pg = el
            break
    xw, xh = (pg.get("imageWidth"), pg.get("imageHeight")) if pg is not None else (None, None)
    mp = os.path.join(ROOT, "snap", "main", "media", media)
    if have_pil and os.path.exists(mp):
        with Image.open(mp) as im:
            mw, mh = im.size
    else:
        mw = mh = None
    print(f"{stem}: XML {xw}x{xh} | media {mw}x{mh} | media exists={os.path.exists(mp)} | MATCH={str(xw)==str(mw) and str(xh)==str(mh)}")
