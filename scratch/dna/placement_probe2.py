# -*- coding: utf-8 -*-
import json, os, re, sys, collections
ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT,"dna","gedmatch")
new = json.load(open(os.path.join(G,"NEW_vs_FTDNA_20260919.json"), encoding="utf-8"))
full = json.load(open(os.path.join(G,"onetomany_20260919.json"), encoding="utf-8"))["data"]
clusters = json.load(open(os.path.join(G,"TRIANGULATION_CLUSTERS.json"), encoding="utf-8"))
tagged = json.load(open(os.path.join(G,"CLUSTERS_SIDETAGGED.json"), encoding="utf-8"))

# map tags onto clusters by (chr,start,end)
tmap = {(t["chr"], t["start"], t["end"]): t["tag"] for t in tagged}
print("tagged entries", len(tagged), "clusters", len(clusters))
matched = sum(1 for c in clusters if (c["chr"], c["start"], c["end"]) in tmap)
print("clusters matched to a tag by (chr,start,end):", matched)
print("tag counts:", collections.Counter(tmap.values()))
# people count agreement
mismatch = [ (c["chr"],c["start"],c["end"]) for c in clusters
             if (c["chr"],c["start"],c["end"]) in tmap and
                next(t for t in tagged if (t["chr"],t["start"],t["end"])==(c["chr"],c["start"],c["end"]))["people"] != len(c["members"])]
print("clusters where tagged 'people' != len(members):", len(mismatch))

xkits = {r["kit_num"] for r in full if (r.get("x_shared_cm") or 0) > 0}
nk = {r["kit_num"] for r in new}
print("X kits:", len(xkits))

memb = collections.defaultdict(list)   # kit -> cluster idx
for i,c in enumerate(clusters):
    for m in c["members"]:
        memb[m["kit"]].append(i)
xclusters = sorted({i for k in xkits for i in memb.get(k,[])})
print("clusters containing an X-certified kit:", xclusters)
for i in xclusters:
    c = clusters[i]
    tag = tmap.get((c["chr"],c["start"],c["end"]))
    inn = sum(1 for m in c["members"] if m["kit"] in nk)
    print(f"  cluster {i}: chr{c['chr']} {int(c['start'])}-{int(c['end'])} members={len(c['members'])} in_new={inn} filetag={tag}")
x_infer = {m["kit"] for i in xclusters for m in clusters[i]["members"]}
print("kits inheriting mother-side SUGGESTION via X-anchored cluster:", len(x_infer), "of which in new pool:", len(x_infer & nk))

# file-tag based side per new-pool kit
side_by_tag = collections.defaultdict(set)
for i,c in enumerate(clusters):
    tag = tmap.get((c["chr"],c["start"],c["end"]))
    for m in c["members"]:
        if m["kit"] in nk: side_by_tag[tag].add(m["kit"])
print("new-pool kits by FILE tag (a kit may appear under several):",
      {k: len(v) for k,v in side_by_tag.items()})
mo = side_by_tag.get("MOTHER-side", set()); fa = side_by_tag.get("FATHER-side candidate", set())
print("kits in BOTH a MOTHER-side and a FATHER-side-candidate pile:", len(mo & fa))
print("kits ONLY mother:", len(mo-fa), "ONLY father-cand:", len(fa-mo))

# uniqueness of query tuple in the new pool
for fields in [("shared_cm","largest","overlap","days"),("shared_cm","largest","overlap","days","sex","source")]:
    c = collections.Counter(tuple(r.get(f) for f in fields) for r in new)
    print("NEW pool query", fields, "dup tuples:", sum(1 for v in c.values() if v>1), "rows:", sum(v for v in c.values() if v>1))
