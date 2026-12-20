"""Independent skeptic check of C10 / X-DNA-08. Reads only; prints counts, no PII."""
import json, collections, os, sys

P = r"C:\users\derek\hunter-knotts\dna\ftdna\matches_20260904.json"
print("file:", P, "exists:", os.path.exists(P), "bytes:", os.path.getsize(P))
blob = json.load(open(P, encoding="utf-8"))
print("top-level keys:", sorted(blob.keys()))
meta = {k: v for k, v in blob.items() if k != "matches"}
meta["kit"] = "[kit number held privately]"          # PRIVACY: never print a kit number
meta["offsets_done"] = f"{len(meta.get('offsets_done') or [])} offsets"
print("meta:", json.dumps(meta, ensure_ascii=False)[:600])

m = blob.get("matches") or []
print("len(matches):", len(m))

# key census
keycount = collections.Counter()
for r in m:
    keycount.update(r.keys())
print("row-key census (key -> rows present):")
for k, v in sorted(keycount.items()):
    print("   ", k, v)

def census(field):
    c = collections.Counter()
    missing = 0
    for r in m:
        if field not in r:
            missing += 1
            c[("__ABSENT__",)] += 1
        else:
            v = r[field]
            c[(type(v).__name__, repr(v) if not isinstance(v, (list, dict)) else f"len={len(v)}")] += 1
    return c, missing

for f in ("bucketType", "sharedSegments", "isXMatch"):
    c, miss = census(f)
    print(f"\n{f}: absent on {miss} rows; value distribution (type, value) -> count")
    for k, v in c.most_common(20):
        print("   ", k, v)

# surnames[] entries
tot_entries = 0
rows_with_list = 0
rows_no_key = 0
entrykeys = collections.Counter()
icw_vals = collections.Counter()
icw_absent_entries = 0
rows_with_any_icw_true = 0
for r in m:
    if "surnames" not in r:
        rows_no_key += 1
        continue
    s = r["surnames"]
    if not isinstance(s, list):
        icw_vals[("NOT_A_LIST", type(s).__name__)] += 1
        continue
    if s:
        rows_with_list += 1
    any_true = False
    for e in s:
        tot_entries += 1
        if isinstance(e, dict):
            entrykeys.update(e.keys())
            if "isInCommon" in e:
                icw_vals[(type(e["isInCommon"]).__name__, repr(e["isInCommon"]))] += 1
                if e["isInCommon"] in (True, 1, "true", "True"):
                    any_true = True
            else:
                icw_absent_entries += 1
        else:
            entrykeys[("NON_DICT_" + type(e).__name__)] += 1
    if any_true:
        rows_with_any_icw_true += 1

print("\nsurnames: rows lacking key:", rows_no_key, "| rows with non-empty list:", rows_with_list,
      "| total entries:", tot_entries)
print("surnames entry key census:", dict(entrykeys))
print("isInCommon value distribution:", dict(icw_vals),
      "| entries lacking isInCommon:", icw_absent_entries,
      "| rows with any True:", rows_with_any_icw_true)

# hunt for ANY icw / bucket / segment-ish field anywhere in the blob
import re
hay = json.dumps(blob, ensure_ascii=False)
for pat in ("isInCommon", "inCommon", "bucketType", "sharedSegments", "segment", "matrix", "icw"):
    print(f"raw substring count {pat!r}:", hay.count(pat))

# builder's own computation, reproduced verbatim
print("\nbuilder-style truthiness counts:")
print("  sum(1 for r in m if r.get('bucketType')) =", sum(1 for r in m if r.get("bucketType")))
print("  sum(1 for r in m if r.get('sharedSegments')) =", sum(1 for r in m if r.get("sharedSegments")))
print("  bucketType is None on:", sum(1 for r in m if r.get("bucketType", "__X__") is None))
print("  bucketType == 0 on:", sum(1 for r in m if r.get("bucketType", "__X__") == 0))
print("  sharedSegments is None on:", sum(1 for r in m if r.get("sharedSegments", "__X__") is None))
print("  sharedSegments == 0 on:", sum(1 for r in m if r.get("sharedSegments", "__X__") == 0))
