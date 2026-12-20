import json, re, collections
srcs = json.load(open("record/sources.json", encoding="utf-8"))
if isinstance(srcs, dict): srcs = srcs.get("sources", srcs)
cap = {s["id"]: (s.get("caption") or s["id"]) for s in srcs}
def norm(c): return re.sub(r"[\r\n\t]+", " ", c).strip()

ged = open("scratch/_gedverify/_audited_59bd9eb.ged", encoding="utf-8").read().split("\n")
recs = []; cur = None
for i, L in enumerate(ged, 1):
    if L.startswith("0 @") and L.endswith(" SOUR"):
        cur = {"x": L[2:].rsplit(" ", 1)[0], "t": None, "f": None}; recs.append(cur)
    elif L.startswith("0 "): cur = None
    elif cur and L.startswith("1 TITL "): cur["t"] = L[7:]
    elif cur and L.startswith("2 FILE "): cur["f"] = L[7:]

# 1. Does current sources.json still reproduce the AUDITED TITLs exactly?
def emit(n): return n if len(n) <= 200 else n[:200].rsplit(" ", 1)[0] + "…"
mism = [r for r in recs if emit(norm(cap[r["f"]])) != r["t"]]
print("TITLs current sources.json fails to reproduce:", len(mism), "/", len(recs))
for r in mism[:3]:
    print("  ", r["x"], r["f"])

# 2. The CAPTURED-provenance preamble: how many captions are capture telemetry,
#    not a document title?
pre = sum(1 for r in recs if norm(cap[r["f"]]).startswith("CAPTURED"))
print("captions beginning 'CAPTURED' (capture telemetry, not a title):", pre, "/", len(recs))
# how much of the TRUNCATED content is such telemetry vs document description
print("of the 268 truncated, beginning 'CAPTURED':",
      sum(1 for r in recs if r["t"].endswith("…") and norm(cap[r["f"]]).startswith("CAPTURED")))

# 3. Is the discarded text recoverable from the SAME SOUR record's FILE line?
#    Test: for each truncated record, what fraction of CAPITALIZED NAME tokens
#    discarded from the caption appear in the FILE path?
def caps_tokens(s):
    return set(w for w in re.findall(r"\b[A-Z][A-Za-z']{2,}\b", s))
rec_ok = 0; tested = 0
for r in recs:
    if not r["t"].endswith("…"): continue
    n = norm(cap[r["f"]])
    disc = n[len(r["t"]) - 1:]
    # proper-noun-ish tokens in the discarded tail
    toks = set(t.lower() for t in re.findall(r"\b[A-Z]{3,}\b", disc))
    if not toks: continue
    tested += 1
    fl = r["f"].lower()
    if any(t in fl for t in toks): rec_ok += 1
print("truncated recs whose discarded ALLCAPS names partly survive in 2 FILE:",
      rec_ok, "/", tested)

# 4. @S1@ specifically
r1 = [r for r in recs if r["x"] == "@S1@"][0]
n1 = norm(cap[r1["f"]])
print("\n@S1@ discarded text:", repr(n1[len(r1["t"]) - 1:]))
print("@S1@ 2 FILE value  :", r1["f"])
print("  'THOMAS REYNOLDS' present in FILE?", "Thomas_Reynolds" in r1["f"])
print("  'CATHERINE WILLIS' present in FILE?", "Catherine_Willis" in r1["f"])

# 5. discarded-char recount, both conventions
d_excl = d_incl = 0
for r in recs:
    if not r["t"].endswith("…"): continue
    n = norm(cap[r["f"]])
    d_excl += len(n) - (len(r["t"]) - 1)   # ellipsis replaces nothing
    d_incl += len(n) - len(r["t"])         # ellipsis counted as a kept char
print("\ndiscarded chars (ellipsis excluded from kept):", d_excl)
print("discarded chars (ellipsis counted as kept)   :", d_incl)

# 6. "79 truncations cut immediately after a label or preposition"
PREP = set("of in on at to for from by with the a an and or as per under near".split())
n_bad = 0
for r in recs:
    if not r["t"].endswith("…"): continue
    last = r["t"][:-1].rstrip().rsplit(" ", 1)[-1].strip(",;:").lower()
    if last in PREP or r["t"][:-1].rstrip().endswith((":", ",", "-", "—")):
        n_bad += 1
print("truncations ending on a preposition/article/punctuation label:", n_bad)

# 7. do the colliding pairs even get CITED anywhere in the ged (2 SOUR ptr)?
for x in ("@S231@", "@S232@", "@S272@", "@S273@"):
    n = sum(1 for L in ged if L == "2 SOUR " + x)
    print("citations to", x, ":", n)
