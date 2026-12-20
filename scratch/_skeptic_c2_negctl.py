#!/usr/bin/env python3
"""Negative control for claim c2.

c2 says byte-identity of the re-cut crop against <run_id>/<slot>.jpg PROVES
the positional spec<->key join.  A proof must be able to FAIL.  So: redo the
whole comparison with a DELIBERATELY WRONG join (slot names paired to specs
by sorted slot name, and separately by a rotate-by-one), and count how many
crops STILL reproduce byte-identically.

If the wrong join still reproduces, byte-identity does not discriminate it.
"""
import collections
import hashlib
import io
import json
import os

from PIL import Image

WS = r"C:\users\derek\hunter-knotts"
ENG = os.path.join(WS, "scratch", "vision_test", "engine")
DECK = os.path.join(WS, "scratch", "flashcards", "deck.json")

deck = json.load(open(DECK, encoding="utf-8"))
deck_keys = {}
for c in deck["cards"]:
    deck_keys[(c["source"]["recorded_path"], tuple(c["region_native"]),
               c["expect"])] = c


def rel_to_ws(p):
    if not p:
        return ""
    q = p.replace("\\", "/")
    anchor = WS.replace("\\", "/").lower()
    if q.lower().startswith(anchor):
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


_sha = {}


def crop_sha(src, region, scale):
    k = (src, tuple(region or []), scale)
    if k not in _sha:
        buf = io.BytesIO()
        cut(src, region, scale).save(buf, "JPEG", quality=95)
        _sha[k] = hashlib.sha1(buf.getvalue()).hexdigest()
    return _sha[k]


_fsha = {}


def file_sha(p):
    if p not in _fsha:
        _fsha[p] = hashlib.sha1(open(p, "rb").read()).hexdigest()
    return _fsha[p]


runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))

MODES = ["TRUE (insertion order)", "WRONG (sorted slot name)",
         "WRONG (rotate by one)"]
res = {m: collections.Counter() for m in MODES}
# how many runs are even capable of distinguishing a wrong join
run_degenerate = collections.Counter()
ambiguous_slots = 0
deck_slot_total = 0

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

    # does this run contain a deck card at all?
    true_pairs = list(zip(specs, ctrls))
    in_deck = [(s, se) for (s, se) in true_pairs
               if (rel_to_ws(s.get("image") or ""),
                   tuple(s.get("region") or []), se[1].get("expect")) in deck_keys]
    if not in_deck:
        continue

    # per-run degeneracy: do 2+ specs in this run produce identical crop bytes?
    shas = []
    ok = True
    for s in specs:
        srel = rel_to_ws(s.get("image") or "")
        sp = os.path.join(WS, srel.replace("/", os.sep))
        if not srel or not os.path.exists(sp):
            ok = False
            break
        shas.append(crop_sha(sp, s.get("region"), s.get("scale") or 1))
    if ok:
        if len(set(shas)) < len(shas):
            run_degenerate["has duplicate-content specs"] += 1
        else:
            run_degenerate["all specs distinct"] += 1
    else:
        run_degenerate["source unavailable"] += 1

    orders = {
        MODES[0]: ctrls,
        MODES[1]: sorted(ctrls, key=lambda t: t[0]),
        MODES[2]: ctrls[1:] + ctrls[:1],
    }
    for mode, order in orders.items():
        for spec, (slot, entry) in zip(specs, order):
            srel = rel_to_ws(spec.get("image") or "")
            k = (srel, tuple(spec.get("region") or []), entry.get("expect"))
            if k not in deck_keys:
                continue
            old = os.path.join(ENG, r["run_id"], slot + ".jpg")
            if not os.path.exists(old):
                res[mode]["archived file missing"] += 1
                continue
            sp = os.path.join(WS, srel.replace("/", os.sep))
            if not os.path.exists(sp):
                res[mode]["source missing"] += 1
                continue
            res[mode]["checked"] += 1
            if crop_sha(sp, spec.get("region"), spec.get("scale") or 1) == file_sha(old):
                res[mode]["byte identical"] += 1

print("=== does the join test discriminate? ===")
for m in MODES:
    c = res[m]
    print(f"{m:28s} checked={c['checked']:4d}  byte-identical={c['byte identical']:4d}"
          f"  missing_file={c['archived file missing']}")

print()
print("=== per-run degeneracy of the join proof (runs containing deck cards) ===")
for k, v in run_degenerate.items():
    print(f"  {k:32s} {v}")

# how many slot names are even permutable: runs with 1 control can't be wrong
print()
nctrl = collections.Counter()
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
    if any((rel_to_ws(s.get("image") or ""), tuple(s.get("region") or []),
            se[1].get("expect")) in deck_keys for s, se in zip(specs, ctrls)):
        nctrl[len(specs)] += 1
print("control-count histogram over runs that contribute deck cards:",
      dict(sorted(nctrl.items())))
