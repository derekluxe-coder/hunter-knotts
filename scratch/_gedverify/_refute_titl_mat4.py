import json, re
srcs = json.load(open("record/sources.json", encoding="utf-8"))
if isinstance(srcs, dict): srcs = srcs.get("sources", srcs)
cap = {s["id"]: (s.get("caption") or s["id"]) for s in srcs}
def norm(c): return re.sub(r"[\r\n\t]+", " ", c).strip()
ged = open("scratch/_gedverify/_audited_59bd9eb.ged", encoding="utf-8").read().split("\n")
recs = []; cur = None
for L in ged:
    if L.startswith("0 @") and L.endswith(" SOUR"):
        cur = {"x": L[2:].rsplit(" ", 1)[0], "t": None, "f": None}; recs.append(cur)
    elif L.startswith("0 "): cur = None
    elif cur and L.startswith("1 TITL "): cur["t"] = L[7:]
    elif cur and L.startswith("2 FILE "): cur["f"] = L[7:]

PREP = set("of in on at to for from by with the a an and or as per under near".split())
bad = []
for r in recs:
    if not r["t"].endswith("…"): continue
    stem = r["t"][:-1].rstrip()
    last = stem.rsplit(" ", 1)[-1].strip(",;:").lower()
    if last in PREP or stem.endswith((":", ",", "-", "—")):
        bad.append(r)
print("worst-cut truncations:", len(bad), "- showing 6 with their FILE:\n")
for r in bad[:6]:
    print(r["x"], "TITL tail :", repr(r["t"][-70:]))
    print("      FILE      :", r["f"])
    print()

# Is the emitted TITL alone enough to identify the document type+place+date?
# proxy: does the kept 200 chars contain a 4-digit year AND a capitalized place?
import collections
keep_year = sum(1 for r in recs if re.search(r"\b1[6-9]\d\d\b|\b20\d\d\b", r["t"]))
print("emitted TITLs containing a 4-digit year:", keep_year, "/", len(recs))
