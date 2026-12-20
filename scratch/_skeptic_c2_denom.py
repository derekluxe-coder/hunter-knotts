import collections, hashlib, io, json, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(WS, "scratch", "vision_test", "engine")
deck = json.load(open(os.path.join(WS, "scratch", "flashcards", "deck.json"),
                     encoding="utf-8"))
dk = {(c["source"]["recorded_path"], tuple(c["region_native"]), c["expect"]): c
      for c in deck["cards"]}

def rel(p):
    q = (p or "").replace("\\", "/"); a = WS.replace("\\", "/").lower()
    return q[len(a):].lstrip("/") if q.lower().startswith(a) else q.lstrip("/")

EXCL = ("/matricula/", "/mcp_crops/")
runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))

eng_crops = 0            # every English control crop in the ledger
eng_crop_files = 0       # ... whose archived slot file exists
deck_crops = 0
per_card_sha = collections.defaultdict(set)
per_card_scale = collections.defaultdict(set)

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
        srel = rel(spec.get("image") or "")
        if not srel:
            continue
        if any(x in "/" + srel.lower() for x in EXCL):
            continue
        eng_crops += 1
        f = os.path.join(ENG, r["run_id"], slot + ".jpg")
        if os.path.exists(f):
            eng_crop_files += 1
        k = (srel, tuple(spec.get("region") or []), entry.get("expect"))
        if k in dk:
            deck_crops += 1
            per_card_sha[dk[k]["card_id"]].add(hashlib.sha1(open(f, "rb").read()).hexdigest())
            per_card_scale[dk[k]["card_id"]].add(spec.get("scale"))

print("English control crops in the ledger (all runs) :", eng_crops)
print("  ... with an archived slot file on disk       :", eng_crop_files)
print("crops belonging to the 57 SHIPPED cards        :", deck_crops)
print("  => provenance-checked share of English crops : %.1f%%"
      % (100.0 * deck_crops / eng_crops))
print()
allsha = set()
for v in per_card_sha.values():
    allsha |= v
print("distinct archived-crop IMAGES behind the 384 files:", len(allsha))
print("cards whose 384-file set has >1 distinct image   :",
      sum(1 for v in per_card_sha.values() if len(v) > 1))
print("cards cut at >1 recorded scale                   :",
      sum(1 for v in per_card_scale.values() if len(v) > 1))
mult = collections.Counter(len(v) for v in per_card_sha.values())
print("histogram distinct-images-per-card:", dict(sorted(mult.items())))
n = collections.Counter()
for cid, v in per_card_sha.items():
    n[cid] = 0
tot = collections.Counter()
for c in deck["cards"]:
    tot[c["card_id"]] = c["provenance_check"]["archived_crops_checked"]
print("files per card: min %d max %d mean %.1f"
      % (min(tot.values()), max(tot.values()), sum(tot.values()) / len(tot)))
print("redundancy: %d files / %d distinct images = %.1fx"
      % (sum(tot.values()), len(allsha), sum(tot.values()) / len(allsha)))
