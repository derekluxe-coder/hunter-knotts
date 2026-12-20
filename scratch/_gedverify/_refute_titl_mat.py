import json, io, collections, sys

GED = "scratch/_gedverify/_audited_59bd9eb.ged"
raw = open(GED, "rb").read()
import hashlib
print("md5 of file read:", hashlib.md5(raw).hexdigest())
txt = raw.decode("utf-8")
lines = txt.split("\n")
if lines and lines[-1] == "": lines.pop()
print("lines:", len(lines), "bytes:", len(raw))

# --- parse SOUR records straight out of the bytes -------------------------
recs = []           # (xref, titl, titl_lineno, file, file_lineno)
cur = None
for i, L in enumerate(lines, 1):
    if L.startswith("0 @") and L.endswith(" SOUR"):
        cur = {"xref": L[2:].rsplit(" ", 1)[0], "titl": None, "tl": None,
               "file": None, "fl": None}
        recs.append(cur)
    elif L.startswith("0 "):
        cur = None
    elif cur is not None and L.startswith("1 TITL "):
        cur["titl"] = L[7:]; cur["tl"] = i
    elif cur is not None and L.startswith("2 FILE "):
        cur["file"] = L[7:]; cur["fl"] = i
print("SOUR records parsed:", len(recs))

# --- source of truth ------------------------------------------------------
srcs = json.load(open("record/sources.json", encoding="utf-8"))
if isinstance(srcs, dict): srcs = srcs.get("sources", srcs)
cap = {}
for s in srcs:
    cap[s["id"]] = (s.get("caption") or s["id"])
print("sources.json entries:", len(srcs))

import re
def norm(c):
    return re.sub(r"[\r\n\t]+", " ", c).strip()

matched = sum(1 for r in recs if r["file"] in cap)
print("SOUR FILE values found in sources.json:", matched, "/", len(recs))

trunc = [r for r in recs if r["titl"] and r["titl"].endswith("…")]
print("TITL ending U+2026:", len(trunc))
print("max emitted TITL value len:", max(len(r["titl"]) for r in recs))
print("min emitted TITL value len:", min(len(r["titl"]) for r in recs))
print("empty TITL:", sum(1 for r in recs if not r["titl"]))

# discarded chars: only for records we can match to a caption
disc = 0; ntr = 0; longest = 0
for r in recs:
    c = cap.get(r["file"])
    if c is None: continue
    n = norm(c)
    longest = max(longest, len(n))
    if r["titl"].endswith("…"):
        ntr += 1
        disc += len(n) - (len(r["titl"]) - 1)
print("truncated & matched:", ntr, "discarded chars:", disc,
      "mean:", round(disc / ntr) if ntr else 0)
print("longest original normalized caption:", longest)

# --- collisions -----------------------------------------------------------
by = collections.defaultdict(list)
for r in recs: by[r["titl"]].append(r)
coll = {k: v for k, v in by.items() if len(v) > 1}
print("TITL strings shared by >1 SOUR record:", len(coll),
      "(", sum(len(v) for v in coll.values()), "records )")
for k, v in coll.items():
    print("  ---")
    for r in v:
        print("   ", r["xref"], "TITL line", r["tl"], "FILE line", r["fl"], "=", r["file"])
    a, b = norm(cap.get(v[0]["file"], "")), norm(cap.get(v[1]["file"], ""))
    d = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
    print("    cut at char", len(k) - 1, "| captions first differ at char", d)
    print("    A cont:", repr(a[len(k) - 1: len(k) + 49]))
    print("    B cont:", repr(b[len(k) - 1: len(k) + 49]))
    print("    FILEs identical?", v[0]["file"] == v[1]["file"])
    print("    XREFs identical?", v[0]["xref"] == v[1]["xref"])

# --- do FILE values disambiguate ALL records? -----------------------------
fs = [r["file"] for r in recs]
print("distinct FILE values:", len(set(fs)), "of", len(fs))
xs = [r["xref"] for r in recs]
print("distinct XREFs:", len(set(xs)), "of", len(xs))

# --- ellipsis is real UTF-8? ---------------------------------------------
print("U+2026 raw bytes present:", raw.count(b"\xe2\x80\xa6"))
print("CHAR line:", [L for L in lines[:12] if L.startswith("1 CHAR")])
