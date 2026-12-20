#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Auditor's independent chr-8 overlap re-derivation. Emits no kits/emails/names."""
import io, json, os
from collections import Counter
ROOT = r"C:\users\derek\hunter-knotts"
def J(p):
    with io.open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)
S = J("dna/gedmatch/segments_20260919.json")
TC = J("scratch/night_ahn331/target_contacts.json")
KIT2TAG = {t["kit"]: t["tag"] for t in TC}
segs = S["segments"]          # [kit, chk, chr, b37start, b37end, cM, SNPs, name, sex, email, segs]
print("segments captured_utc =", S.get("captured_utc"), " len(segments) =", len(segs))

hit = {}
for s in segs:
    tag = KIT2TAG.get(s[0])
    if tag:
        hit.setdefault(tag, []).append(s)
print("letter targets appearing in the Tier-1 segment search: %d of %d" % (len(hit), len(TC)))
for t in TC:
    print("   %-20s %s (%d segment rows)" % (t["tag"], "PRESENT" if t["tag"] in hit else "absent",
                                             len(hit.get(t["tag"], []))))
father = {"RIC_R-M167", "Thadeus_R-M167", "Cobourg_R-Z209", "LE_R-M167"}
mother = {"Cogar_H13a1a1a", "Roy_H13a1a1a", "MA_H13a1a1a", "Moktanjin_H13a1a1a"}
print("father-line recipients present: %d of 4 -> %s" % (len(father & set(hit)), sorted(father & set(hit))))
print("mother-line recipients present: %d of 4 -> %s" % (len(mother & set(hit)), sorted(mother & set(hit))))

print("\nchromosome-8 segments for letter targets:")
c8 = {}
for tag, rows in hit.items():
    for s in rows:
        if str(s[2]).strip() == "8":
            c8.setdefault(tag, []).append(s)
            print("   %-20s chr8 %s-%s  cM=%s  SNPs=%s" % (tag, s[3], s[4], s[5], s[6]))
tags = sorted(c8)
print("\npairwise chr-8 intersections:")
found = False
for i in range(len(tags)):
    for j in range(i + 1, len(tags)):
        for a in c8[tags[i]]:
            for b in c8[tags[j]]:
                lo, hi = max(int(a[3]), int(b[3])), min(int(a[4]), int(b[4]))
                if hi > lo:
                    found = True
                    print("   %s x %s : %d-%d  = %.6f Mb" % (tags[i], tags[j], lo, hi, (hi - lo) / 1e6))
if not found:
    print("   (none)")

# also: every chr-8 segment in the whole file that spans the claimed interval
LO, HI = 123853184, 125338216
n = sum(1 for s in segs if str(s[2]).strip() == "8" and int(s[3]) <= LO and int(s[4]) >= HI)
print("\nrows in the WHOLE segment file covering 123,853,184-125,338,216 on chr8: %d" % n)
