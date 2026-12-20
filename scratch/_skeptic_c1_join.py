#!/usr/bin/env python3
"""SKEPTIC check of claim c1: control_specs[] joins POSITIONALLY to the
control-role entries of <run_id>_key.json in INSERTION ORDER (not by slot name).

Independent of build_deck.py: re-cut every control spec with the engine's own
local_crop logic and ask WHICH archived slot file <run_dir>/<slot>.jpg it
reproduces byte-for-byte.  That gives the TRUE spec->slot pairing from the
pixels.  Then compare with (a) the insertion-order positional join and
(b) the sorted-slot-name join.
"""
import io, json, os, collections, hashlib
from PIL import Image

WS = r"C:\users\derek\hunter-knotts"
ENG = os.path.join(WS, "scratch", "vision_test", "engine")


def cut_bytes(src, region, scale):
    im = Image.open(src)
    if region:
        x, y, w, h = region
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), im.width - x), min(int(h), im.height - y)
        im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
st = collections.Counter()
pos_ok = pos_bad = name_ok = name_bad = 0
shuffle_nonidentity = 0
examples_pos_bad = []
examples_name_bad = []
decisive = 0            # runs where the two joins differ AND bytes decide
decisive_pos = decisive_name = 0
runs_with_any_match = 0

for r in runs:
    specs = r.get("control_specs") or []
    if not specs:
        st["no_control_specs"] += 1
        continue
    rid = r["run_id"]
    kp = os.path.join(ENG, rid + "_key.json")
    if not os.path.exists(kp):
        st["missing_key"] += 1
        continue
    key = json.load(open(kp, encoding="utf-8"))
    ctrls = [(f, e) for f, e in key.get("entries", {}).items() if e.get("role") == "control"]
    if len(ctrls) != len(specs):
        st["len_mismatch"] += 1
        continue
    st["joinable_runs"] += 1
    slots_ins = [f for f, _ in ctrls]
    slots_sorted = sorted(slots_ins)
    if slots_ins != slots_sorted:
        shuffle_nonidentity += 1
    rdir = os.path.join(ENG, rid)
    if not os.path.isdir(rdir):
        st["run_dir_missing"] += 1
        continue
    # byte map of archived slot files
    arch = {}
    for fn in os.listdir(rdir):
        if fn.lower().endswith(".jpg") and fn[:-4] in slots_ins:
            arch[fn[:-4]] = open(os.path.join(rdir, fn), "rb").read()
    if not arch:
        st["run_dir_has_no_slot_jpgs"] += 1
        continue
    any_match = False
    for i, spec in enumerate(specs):
        img = spec.get("image")
        if not img:
            st["spec_iiif_no_local"] += 1
            continue
        src = os.path.normpath(os.path.join(WS, img))
        if not os.path.exists(src):
            st["source_image_missing"] += 1
            continue
        try:
            b = cut_bytes(src, spec.get("region"), spec.get("scale", 1))
        except Exception as e:
            st["cut_failed"] += 1
            continue
        hit = [s for s, ab in arch.items() if ab == b]
        if not hit:
            st["spec_no_byte_match"] += 1
            continue
        any_match = True
        st["spec_byte_matched"] += 1
        true_slot = hit[0]
        if len(hit) > 1:
            st["spec_matched_multiple_slots"] += 1
        p_slot = slots_ins[i]
        n_slot = slots_sorted[i]
        if p_slot == true_slot:
            pos_ok += 1
        else:
            pos_bad += 1
            if len(examples_pos_bad) < 8:
                examples_pos_bad.append((rid, i, p_slot, true_slot))
        if n_slot == true_slot:
            name_ok += 1
        else:
            name_bad += 1
            if len(examples_name_bad) < 8:
                examples_name_bad.append((rid, i, n_slot, true_slot,
                                          key["entries"][n_slot]["expect"],
                                          key["entries"][true_slot]["expect"]))
        if p_slot != n_slot:
            decisive += 1
            decisive_pos += (p_slot == true_slot)
            decisive_name += (n_slot == true_slot)
    if any_match:
        runs_with_any_match += 1

print("runs total                :", len(runs))
print("joinable runs (spec+key, equal length):", st["joinable_runs"])
print("  of those, slot insertion order != sorted order:", shuffle_nonidentity)
print("runs with >=1 byte-identical repro:", runs_with_any_match)
print()
print("SPEC-LEVEL byte-identical reproductions:", st["spec_byte_matched"])
print("  positional(insertion-order) join CORRECT:", pos_ok, " WRONG:", pos_bad)
print("  sorted-slot-name        join CORRECT:", name_ok, " WRONG:", name_bad)
print("  specs where the two joins DISAGREE (decisive):", decisive,
      "-> positional right:", decisive_pos, " name right:", decisive_name)
print()
print("counters:", dict(st))
print("pos-join failures (run, idx, joined_slot, true_slot):")
for e in examples_pos_bad:
    print("   ", e)
print("name-join failures (run, idx, name_slot, true_slot, name_expect, true_expect):")
for e in examples_name_bad:
    print("   ", e)
