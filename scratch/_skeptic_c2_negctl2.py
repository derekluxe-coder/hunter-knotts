#!/usr/bin/env python3
"""Proper negative control: hold the deck's 384 true (spec, slot) pairs fixed,
but compare each re-cut crop against every OTHER slot file in the SAME run.
A discriminating test must mismatch on all of those."""
import collections, hashlib, io, json, os
from PIL import Image

WS = r"C:\users\derek\hunter-knotts"
ENG = os.path.join(WS, "scratch", "vision_test", "engine")
deck = json.load(open(os.path.join(WS, "scratch", "flashcards", "deck.json"),
                     encoding="utf-8"))
deck_keys = {(c["source"]["recorded_path"], tuple(c["region_native"]),
              c["expect"]): c for c in deck["cards"]}


def rel_to_ws(p):
    q = (p or "").replace("\\", "/")
    a = WS.replace("\\", "/").lower()
    return q[len(a):].lstrip("/") if q.lower().startswith(a) else q.lstrip("/")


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


_c = {}
def crop_sha(src, region, scale):
    k = (src, tuple(region or []), scale)
    if k not in _c:
        b = io.BytesIO(); cut(src, region, scale).save(b, "JPEG", quality=95)
        _c[k] = hashlib.sha1(b.getvalue()).hexdigest()
    return _c[k]

_f = {}
def file_sha(p):
    if p not in _f:
        _f[p] = hashlib.sha1(open(p, "rb").read()).hexdigest()
    return _f[p]


runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
true_hit = 0
wrong_checked = wrong_hit = 0
no_alt = 0
all_slot_files = collections.Counter()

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
    slots = [s for s, _ in ctrls]
    for spec, (slot, entry) in zip(specs, ctrls):
        srel = rel_to_ws(spec.get("image") or "")
        k = (srel, tuple(spec.get("region") or []), entry.get("expect"))
        if k not in deck_keys:
            continue
        sp = os.path.join(WS, srel.replace("/", os.sep))
        mine = crop_sha(sp, spec.get("region"), spec.get("scale") or 1)
        tgt = os.path.join(ENG, r["run_id"], slot + ".jpg")
        if os.path.exists(tgt) and mine == file_sha(tgt):
            true_hit += 1
        alts = [s for s in slots if s != slot]
        if not alts:
            no_alt += 1
        for s in alts:
            p = os.path.join(ENG, r["run_id"], s + ".jpg")
            if not os.path.exists(p):
                continue
            wrong_checked += 1
            if mine == file_sha(p):
                wrong_hit += 1

print("true  (spec -> its own slot file)   byte-identical:", true_hit, "/ 384")
print("WRONG (spec -> a sibling slot file) byte-identical:",
      wrong_hit, "/", wrong_checked)
print("deck reads in a run with no sibling slot:", no_alt)
print()
print("=> false-positive rate of the join test:",
      f"{100.0*wrong_hit/max(wrong_checked,1):.2f}%")
