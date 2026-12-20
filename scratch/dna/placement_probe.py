# -*- coding: utf-8 -*-
import json, os, re, sys, collections
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dna_crosscheck as X

new = json.load(open(os.path.join(ROOT,"dna","gedmatch","NEW_vs_FTDNA_20260919.json"), encoding="utf-8"))
full = json.load(open(os.path.join(ROOT,"dna","gedmatch","onetomany_20260919.json"), encoding="utf-8"))["data"]

# name shapes
tokcount = collections.Counter()
commas = 0; stars = 0; nonascii=0
for r in new:
    n = str(r.get("name") or "")
    if "," in n: commas += 1
    if n.strip().startswith("*"): stars += 1
    if any(ord(c)>127 for c in n): nonascii += 1
    toks = [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t)>=3]
    tokcount[len(toks)] += 1
print("name token counts:", sorted(tokcount.items()))
print("commas", commas, "leading-*", stars, "nonascii", nonascii)

classes, by_ahn, persons = X.build_chart_index()
print("chart surname classes:", len(classes), "persons:", len(persons), "ahns:", len(by_ahn))
key2class = {}
amb = collections.defaultdict(set)
for cname, e in classes.items():
    for k in e["keys"]:
        if k in key2class and key2class[k]!=cname:
            amb[k].add(key2class[k]); amb[k].add(cname)
        key2class[k] = cname
print("distinct keys:", len(key2class), "AMBIGUOUS keys (two classes share a key):", dict(amb))

def last_token(n):
    n = str(n or "")
    n = re.sub(r"\(.*?\)", " ", n)
    if "," in n:
        n = n.split(",")[0]
    toks = [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t)>=3]
    return toks[-1] if toks else None

hits_last = collections.Counter(); hits_any = collections.Counter()
for r in new:
    lt = last_token(r.get("name"))
    if lt:
        for k in X.keys_of(lt):
            if k in key2class: hits_last[key2class[k]] += 1; break
    toks = [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", str(r.get("name") or "")) if len(t)>=3]
    seen=set()
    for t in toks:
        for k in X.keys_of(t):
            if k in key2class: seen.add(key2class[k])
    for c in seen: hits_any[c]+=1
print("LAST-TOKEN join total rows hit:", sum(hits_last.values()))
print(hits_last.most_common(30))
print("ANY-TOKEN join (class-mention count):", sum(hits_any.values()))
print(hits_any.most_common(30))

# query uniqueness
for fields in [("shared_cm","largest"), ("shared_cm","largest","overlap"), ("shared_cm","largest","gen","sex"), ("shared_cm","largest","overlap","days")]:
    c = collections.Counter(tuple(r.get(f) for f in fields) for r in full)
    dup = sum(1 for v in c.values() if v>1)
    print("query fields", fields, "dup tuples in 1900:", dup, "rows involved:", sum(v for v in c.values() if v>1))
