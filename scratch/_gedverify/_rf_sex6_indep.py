"""Independent re-derivation of finding sex-inference #6, from raw bytes only.
Reads record/hunter-knotts.ged and record/persons.json. Writes nothing."""
import json, os, re, collections

ROOT = r"C:\users\derek\hunter-knotts"
GED = os.path.join(ROOT, "record", "hunter-knotts.ged")
raw = open(GED, encoding="utf-8").read().split("\n")
# 1-indexed line list
L = [(i + 1, t) for i, t in enumerate(raw)]

# ---- 1. parse INDI blocks straight out of the bytes ----
cur = None
indi = {}          # id -> {"line": n, "sex": (line,val)|None, "name": (line,val), "famc": [], "fams": []}
fam = {}
for n, t in L:
    m = re.match(r"^0 @([^@]+)@ (INDI|FAM)$", t)
    if m:
        cur = (m.group(2), m.group(1))
        if m.group(2) == "INDI":
            indi[m.group(1)] = {"line": n, "sex": None, "name": None, "famc": [], "fams": []}
        else:
            fam[m.group(1)] = {"line": n, "husb": [], "wife": [], "chil": []}
        continue
    if t.startswith("0 "):
        cur = None
        continue
    if cur and cur[0] == "INDI":
        d = indi[cur[1]]
        if t.startswith("1 SEX "):  d["sex"] = (n, t[6:])
        elif t.startswith("1 NAME "): d["name"] = (n, t[7:])
        elif t.startswith("1 FAMC "): d["famc"].append(t[7:].strip("@"))
        elif t.startswith("1 FAMS "): d["fams"].append(t[7:].strip("@"))
    if cur and cur[0] == "FAM":
        d = fam[cur[1]]
        for tag in ("HUSB", "WIFE", "CHIL"):
            if t.startswith(f"1 {tag} "):
                d[tag.lower()].append(t[7:].strip().strip("@"))

print(f"INDI parsed: {len(indi)}   FAM parsed: {len(fam)}")
tally = collections.Counter((d["sex"][1] if d["sex"] else None) for d in indi.values())
print("SEX tally from bytes:", dict(tally))

u = [(pid, d) for pid, d in indi.items() if d["sex"] and d["sex"][1] == "U"]
nosex = [pid for pid, d in indi.items() if d["sex"] is None]
print(f"\nSEX U count = {len(u)}   no-SEX-line count = {len(nosex)}")

# ---- 2. join to record/persons.json ----
P = json.load(open(os.path.join(ROOT, "record", "persons_joined.json"), encoding="utf-8"))
RAWP = json.load(open(os.path.join(ROOT, "record", "persons.json"), encoding="utf-8"))
by = {p["id"]: p for p in P}
print("persons_joined.json count:", len(P), " persons.json count:", len(RAWP))
print("any explicit 'sex' key in persons_joined.json:", any("sex" in p for p in P))
print("any explicit 'sex' key in persons.json:", any("sex" in p for p in RAWP))

print("\n--- the four SEX U rows ---")
for pid, d in sorted(u):
    p = by.get(pid, {})
    print(f"  {pid}  gedline {d['sex'][0]:>4}  SEX U   NAMEline {d['name'][0]}='{d['name'][1]}'")
    print(f"        persons.json: name={p.get('name')!r} ahn={p.get('ahn')} living={p.get('living')}")
    # what role does this person hold in the FAM records?
    roles = []
    for fid, f in fam.items():
        if pid in f["husb"]: roles.append(f"HUSB of {fid} (line {f['line']})")
        if pid in f["wife"]: roles.append(f"WIFE of {fid} (line {f['line']})")
        if pid in f["chil"]: roles.append(f"CHIL of {fid}")
    print(f"        FAM roles published in the SAME file: {roles}")
    # parity rule the emitter applies to everyone else
    ahn = p.get("ahn") or []
    par = ("M" if ahn[0] == 1 else ("M" if ahn[0] % 2 == 0 else "F")) if ahn else None
    print(f"        build.py parity rule (lines 307-311) would yield: {par}")

print("\n--- living flag in persons.json vs SEX U set ---")
living = sorted(p["id"] for p in P if p.get("living"))
print("living ids:", living, " == SEX U ids:", sorted(x[0] for x in u), " ->", living == sorted(x[0] for x in u))

print("\n--- HEAD/SUBM: does the file already publish P0001's real name? ---")
for n, t in L[:12]:
    print(f"  {n:>3}: {t}")

print("\n--- the 17 with NO SEX line (finding says 'the emitter already does for 17 other people') ---")
for pid in sorted(nosex)[:20]:
    p = by.get(pid, {})
    print(f"  {pid} ahn={p.get('ahn')} living={p.get('living')} name={p.get('name')!r}")
