#!/usr/bin/env python3
"""Independent re-derivation of flashcard claim c2.

Does NOT import build_deck.  Re-walks scratch/vision_test/engine/runs.json,
re-does the positional spec<->key join, re-cuts every crop with plain PIL,
and byte-compares against the archived <run_id>/<slot>.jpg.

Restricted to the 57 (source, region, expect) triples that deck.json actually
shipped, so the denominator is the deck's own.
"""
import collections
import hashlib
import io
import json
import os

WS = r"C:\users\derek\hunter-knotts"
ENG = os.path.join(WS, "scratch", "vision_test", "engine")
DECK = os.path.join(WS, "scratch", "flashcards", "deck.json")

deck = json.load(open(DECK, encoding="utf-8"))
cards = deck["cards"]

# the deck's own card keys: (source_rel, region tuple, expect)
deck_keys = {}
for c in cards:
    k = (c["source"]["recorded_path"], tuple(c["region_native"]), c["expect"])
    deck_keys[k] = c


def rel_to_ws(p):
    if not p:
        return ""
    q = p.replace("\\", "/")
    low = q.lower()
    anchor = WS.replace("\\", "/").lower()
    if low.startswith(anchor):
        return q[len(anchor):].lstrip("/")
    return q.lstrip("/")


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


from PIL import Image
import PIL
print("PIL version:", PIL.__version__)

runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
print("runs in runs.json:", len(runs))

checked = matched = 0
missing_file = 0
mismatch = []
pairs = set()
crop_sha_counts = collections.Counter()
per_card = collections.Counter()
readers_seen = collections.Counter()

for r in runs:
    specs = r.get("control_specs") or []
    if not specs:
        continue
    kp = os.path.join(ENG, r["run_id"] + "_key.json")
    if not os.path.exists(kp):
        continue
    key = json.load(open(kp, encoding="utf-8"))
    ctrls = [(f, e) for f, e in key.get("entries", {}).items()
             if e.get("role") == "control"]
    if len(ctrls) != len(specs):
        continue
    for spec, (slot, entry) in zip(specs, ctrls):
        src_rel = rel_to_ws(spec.get("image") or "")
        k = (src_rel, tuple(spec.get("region") or []), entry.get("expect"))
        if k not in deck_keys:
            continue
        old = os.path.join(ENG, r["run_id"], slot + ".jpg")
        pairs.add((r["run_id"], slot))
        if not os.path.exists(old):
            missing_file += 1
            continue
        src = os.path.join(WS, src_rel.replace("/", os.sep))
        if not os.path.exists(src):
            mismatch.append((r["run_id"], slot, "SOURCE MISSING"))
            checked += 1
            continue
        checked += 1
        buf = io.BytesIO()
        cut(src, spec.get("region"), spec.get("scale") or 1).save(
            buf, "JPEG", quality=95)
        mine = hashlib.sha1(buf.getvalue()).hexdigest()
        theirs = hashlib.sha1(open(old, "rb").read()).hexdigest()
        crop_sha_counts[theirs] += 1
        if mine == theirs:
            matched += 1
            per_card[deck_keys[k]["card_id"]] += 1
        else:
            mismatch.append((r["run_id"], slot, "BYTES DIFFER"))
        readers_seen[r.get("reader")] += 1

print()
print("distinct (run_id, slot) pairs touched :", len(pairs))
print("archived crop files MISSING on disk   :", missing_file)
print("crops actually compared               :", checked)
print("byte-identical                        :", matched)
print("mismatches                            :", len(mismatch))
for m in mismatch[:20]:
    print("   ", m)
print()
print("distinct archived-crop sha1s among the", checked, "compared:",
      len(crop_sha_counts))
dupes = {s: n for s, n in crop_sha_counts.items() if n > 1}
print("crop contents that appear more than once:", len(dupes),
      "covering", sum(dupes.values()), "of the compared files")
print("cards with >=1 verified reproduction   :", len(per_card))
print("deck cards total                       :", len(cards))
print("readers contributing:", dict(readers_seen))
