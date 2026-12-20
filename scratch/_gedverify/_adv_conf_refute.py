import json, re, collections, os
R = r"C:\users\derek\hunter-knotts"
G = open(os.path.join(R, "record", "hunter-knotts.ged"), encoding="utf-8").read().split("\n")

# 1. tag-level: QUAY / NOTE as actual TAGS (not substrings)
tags = collections.Counter()
for l in G:
    m = re.match(r"^(\d+) (?:@\S+@ )?(\w+)", l)
    if m: tags[(m.group(1), m.group(2))] += 1
print("QUAY tags:", sum(v for (lv, t), v in tags.items() if t == "QUAY"))
print("NOTE tags:", sum(v for (lv, t), v in tags.items() if t == "NOTE"))
print("MARR tags (all 65 FAM):", sum(v for (lv, t), v in tags.items() if t == "MARR"))
print("'NOTE' as a substring anywhere:", sum(1 for l in G if "NOTE" in l), "-> line 2195 is 'BAPTIST NOTES' inside a TITL")

# 2. fact level, recomputed from the build output
P = json.load(open(os.path.join(R, "record", "persons_joined.json"), encoding="utf-8"))
def g_date(d, prec):
    M = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    if prec == "range" and "/" in d:
        a, b = d.split("/"); return f"BET {a} AND {b}"
    p = d.split("-")
    if prec == "day" and len(p) == 3: return f"{int(p[2])} {M[int(p[1])-1]} {p[0]}"
    if prec == "month" and len(p) >= 2: return f"{M[int(p[1])-1]} {p[0]}"
    return f"ABT {p[0]}" if prec == "year" else p[0]
CONF = ("CONFIRMED", "CONFIRMED (as written on the certificate)")
rows = []
for p in P:
    if p.get("living"): continue
    for k in ("birth", "death", "burial"):
        b = p.get(k)
        if b and b.get("date"):
            rows.append((p, k, b, g_date(b["date"], b.get("precision")), bool(b.get("sources"))))
nc = [r for r in rows if r[2].get("confidence") not in CONF]
print("\ndated BIRT/DEAT/BURI emitted:", len(rows), dict(collections.Counter(r[2].get("confidence") for r in rows)))
print("non-CONFIRMED facts:", len(nc), "over persons:", len({r[0]['id'] for r in nc}))
print("  ALL 81 facts carry >=1 SOUR? ", all(r[4] for r in rows), "-> SOUR presence discriminates NOTHING")
flat = [r for r in nc if re.fullmatch(r"\d{1,2} [A-Z]{3} \d{4}", r[3])]
print("  non-CONFIRMED rendered ABT/BET/month (visible hedge):", len(nc) - len(flat))
print("  non-CONFIRMED rendered as a flat exact date       :", len(flat))

# 3. person level: the disavowed field
RAW = json.load(open(os.path.join(R, "record", "persons.json"), encoding="utf-8"))
print("\npersons.json confidence:", dict(collections.Counter(r.get("confidence") for r in RAW)))
indi, living = set(), []
for r in RAW:
    c = r.get("confidence")
    if c in (None, "CONFIRMED") or not r.get("ahn"): continue
    hit = [p for p in P if p.get("ahn") == r["ahn"]]
    if not hit: continue
    if hit[0].get("living"): living.append((r["ahn"], r["name"], c)); continue
    indi.add(hit[0]["id"])
print("non-CONFIRMED graded -> a REAL (non-suppressed) INDI:", len(indi))
print("non-CONFIRMED graded -> a SUPPRESSED 'Living' INDI  :", living)
factset = {r[0]["id"] for r in nc}
print("UNION:", len(factset | indi), " (finding claims 49)")
print("reached ONLY through the disavowed persons.json field:", len(indi - factset))

# 4. is the person-level vocabulary even real?
pol = open(os.path.join(R, "record", "CONFIDENCE_POLICY.md"), encoding="utf-8").read()
polj = json.dumps(json.load(open(os.path.join(R, "record", "policy.json"), encoding="utf-8")))
evj = json.dumps(json.load(open(os.path.join(R, "record", "events.json"), encoding="utf-8")))
print("\nvocabulary check (the record's THREE grades are CONFIRMED/PROBABLE/UNVERIFIED):")
for w in ("HYPOTHESIS", "CANDIDATE", "LEAD"):
    print(f"  {w}: CONFIDENCE_POLICY.md={pol.count(w)}  policy.json={polj.count(w)}  events.json={evj.count(w)}  persons.json={sum(1 for r in RAW if r.get('confidence')==w)}")

# 5. the flagship example
H = open(os.path.join(R, "out", "index.html"), encoding="utf-8").read()
print("\ngrade words in the PUBLISHED SITE out/index.html : PROBABLE=%d UNVERIFIED=%d ochre=%d"
      % (H.count("PROBABLE"), H.count("UNVERIFIED"), H.count("ochre")))
ged = "\n".join(G)
print("grade words in the PUBLISHED GEDCOM             : PROBABLE=%d (line 1367, inside a source TITL caption)" % ged.count("PROBABLE"))
