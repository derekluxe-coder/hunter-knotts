"""Does the crop check actually prove the SOURCE FILE is bit-for-bit the one?

Take a real shipped card, copy its source to a scratch file, alter the file's
BYTES so its sha256 changes, and re-run the exact provenance comparison.
If the altered copy still reproduces the archived crop byte-identically, the
check proves pixel-equality inside the card's region -- not file identity.

Nothing outside scratch/ is touched; the original source is only ever READ.
"""
import hashlib, io, json, os, shutil
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(WS, "scratch", "vision_test", "engine")
deck = json.load(open(os.path.join(WS, "scratch", "flashcards", "deck.json"),
                     encoding="utf-8"))

# pick the card with the most archived crops
card = max(deck["cards"], key=lambda c: c["provenance_check"]["archived_crops_checked"])
src_rel = card["source"]["recorded_path"]
src = os.path.join(WS, src_rel.replace("/", os.sep))
region = card["region_native"]
print("card        :", card["card_id"], "expect =", repr(card["expect"]))
print("source      :", src_rel)
print("region      :", region)
print("crops       :", card["provenance_check"]["archived_crops_checked"])
print("recorded sha256 in deck:", card["source_sha256"][:24], "...")
print("live sha256 of file    :",
      hashlib.sha256(open(src, "rb").read()).hexdigest()[:24], "...")

# find one archived crop + its recorded scale from runs.json
runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
def rel(p):
    q = (p or "").replace("\\", "/"); a = WS.replace("\\", "/").lower()
    return q[len(a):].lstrip("/") if q.lower().startswith(a) else q.lstrip("/")

targets = []
for r in runs:
    specs = r.get("control_specs") or []
    kp = os.path.join(ENG, r["run_id"] + "_key.json")
    if not specs or not os.path.exists(kp):
        continue
    key = json.load(open(kp, encoding="utf-8"))
    ctrls = [(f, e) for f, e in key.get("entries", {}).items()
             if e.get("role") == "control"]
    if len(ctrls) != len(specs):
        continue
    for spec, (slot, entry) in zip(specs, ctrls):
        if (rel(spec.get("image") or ""), tuple(spec.get("region") or []),
                entry.get("expect")) == (src_rel, tuple(region), card["expect"]):
            targets.append((os.path.join(ENG, r["run_id"], slot + ".jpg"),
                            spec.get("scale") or 1))
print("archived crops located for this card:", len(targets))

def cut_sha(path, region, scale):
    im = Image.open(path)
    x, y, w, h = region
    x, y = max(0, int(x)), max(0, int(y))
    w, h = min(int(w), im.width - x), min(int(h), im.height - y)
    im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=95)
    return hashlib.sha1(b.getvalue()).hexdigest()

tamp = os.path.join(WS, "scratch", "_skeptic_c2_tampered_source.jpg")
shutil.copyfile(src, tamp)
with open(tamp, "ab") as f:                      # bytes appended AFTER the EOI marker
    f.write(b"\n<!-- not the same file -->\n" + os.urandom(64))

print()
print("original file size %d  sha256 %s"
      % (os.path.getsize(src), hashlib.sha256(open(src, "rb").read()).hexdigest()[:16]))
print("TAMPERED file size %d  sha256 %s"
      % (os.path.getsize(tamp), hashlib.sha256(open(tamp, "rb").read()).hexdigest()[:16]))
print("files are byte-identical:", open(src, "rb").read() == open(tamp, "rb").read())

ok_orig = ok_tamp = 0
for path, scale in targets:
    a = hashlib.sha1(open(path, "rb").read()).hexdigest()
    ok_orig += (cut_sha(src, region, scale) == a)
    ok_tamp += (cut_sha(tamp, region, scale) == a)
print()
print("provenance check vs ORIGINAL source : %d / %d byte-identical" % (ok_orig, len(targets)))
print("provenance check vs TAMPERED source : %d / %d byte-identical" % (ok_tamp, len(targets)))
os.remove(tamp)
print("(tampered scratch copy deleted)")
