"""Compute, for each proposed coverage unit, the fraction actually read.

This mirrors rules/checks/check_negatives.unit_reads so the negative declares
only what the engine runs provably cover. Declaring an roi wider than the reads
is precisely the overclaim the coverage law exists to stop.
"""
import json
import os

runs = json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))
by = {r["run_id"]: r for r in runs}

P304 = "390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P305 = "391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"
P306 = "392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p306_heirs_signature_probate.jpg"

UNITS = {
    "p304-will-text": (P304, [290, 2190, 1800, 1210],
                       ["r0588_20260920_173312", "r0588_20260920_173313"]),
    "p305-upper":     (P305, [100, 140, 1960, 1660],
                       ["r0588_20260920_173315", "r0588_20260920_173317"]),
    "p305-lower":     (P305, [100, 1730, 1960, 1670],
                       ["r0588_20260920_173318", "r0588_20260920_173320"]),
    "p306-top":       (P306, [280, 170, 1820, 1290],
                       ["r0599_20260920_175230", "r0599_20260920_175231"]),
    "p306-children":  (P306, [290, 360, 1810, 660],
                       ["r0586_20260920_172937", "r0586_20260920_172939"]),
    "p306-executor":  (P306, [280, 1370, 1820, 820],
                       ["r0594_20260920_174358", "r0594_20260920_174359"]),
    "p306-probate":   (P306, [280, 2130, 1820, 1270],
                       ["r0594_20260920_174400", "r0594_20260920_174401"]),
}


def clip(r, roi):
    x0 = max(r[0], roi[0]); y0 = max(r[1], roi[1])
    x1 = min(r[0] + r[2], roi[0] + roi[2]); y1 = min(r[1] + r[3], roi[1] + roi[3])
    if x1 <= x0 or y1 <= y0:
        return None
    return [x0, y0, x1 - x0, y1 - y0]


def union_area(rects):
    if not rects:
        return 0
    xs = sorted({r[0] for r in rects} | {r[0] + r[2] for r in rects})
    ys = sorted({r[1] for r in rects} | {r[1] + r[3] for r in rects})
    total = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = xs[i], ys[j]
            w, h = xs[i + 1] - cx, ys[j + 1] - cy
            if any(r[0] <= cx and cy >= r[1] and cx + w <= r[0] + r[2]
                   and cy + h <= r[1] + r[3] for r in rects):
                total += w * h
    return total


ok = True
for name, (img, roi, rids) in UNITS.items():
    rects, readers, problems = [], set(), []
    for rid in rids:
        r = by.get(rid)
        if not r:
            problems.append(f"{rid} not on ledger"); continue
        if r.get("status") != "OK" or not r.get("controls_ok"):
            problems.append(f"{rid} controls not ok"); continue
        spec = r.get("target_spec") or {}
        if os.path.basename(str(spec.get("image"))) != img:
            problems.append(f"{rid} read a different image"); continue
        readers.add(r["reader"])
        rects.append(spec["region"])
    clipped = [c for c in (clip(r, roi) for r in rects) if c]
    frac = union_area(clipped) / float(roi[2] * roi[3])
    flag = "OK " if frac >= 0.98 and len(readers) >= 2 else "BAD"
    if flag == "BAD":
        ok = False
    print(f"{flag} {name:16s} readers={sorted(readers)} coverage={frac:.1%} {problems or ''}")

print("\nALL UNITS SATISFY 2 strong readers and >=98% coverage:", ok)
