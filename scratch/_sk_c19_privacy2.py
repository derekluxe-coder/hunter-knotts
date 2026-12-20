# -*- coding: utf-8 -*-
"""SKEPTIC C19 part 2: are the 4 sensitive-row token hits real leaks or coincidence?
Prints CONTEXT with the token masked, so the reader can judge without the value leaking."""
import io, json, os, re

ROOT = r"C:\users\derek\hunter-knotts"
MD = os.path.join(ROOT, "scratch", "dna", "DNA_CROSSCHECK_17SEP.md")
RAW = os.path.join(ROOT, "dna", "ftdna", "matches_20260904.json")
md = io.open(MD, encoding="utf-8").read()
lines = md.split("\n")
rows = json.load(io.open(RAW, encoding="utf-8"))["matches"]
PUB = {"Donna Biby Goble", "Joyce Biby", "R Biby", "Barrett"}

sens = [r for r in rows
        if (r.get("yDnaHaplogroup") or "") == "R-SRY2627"
        or (r.get("mtDnaHaplogroup") or "").startswith("H13")
        or r.get("isXMatch")]

vals = {}
for r in sens:
    for fld in ("lastName", "firstName", "name"):
        v = (r.get(fld) or "").strip()
        if len(v) >= 3 and v not in PUB:
            vals.setdefault(v, set()).add(fld)

for v, flds in sorted(vals.items()):
    mask = v[0] + "." + "*" * (len(v) - 1)
    hits = [(i + 1, ln) for i, ln in enumerate(lines)
            if re.search(r"\b" + re.escape(v) + r"\b", ln)]
    if not hits:
        continue
    print(f"\n=== token {mask} (len {len(v)}, fields {sorted(flds)}) -- {len(hits)} line(s)")
    for n, ln in hits[:6]:
        red = re.sub(r"\b" + re.escape(v) + r"\b", "<<TOKEN>>", ln)
        print(f"  L{n}: {red[:190]}")

# does the token match a CHART person name (record/persons.json) -> coincidence, not a leak?
P = os.path.join(ROOT, "record", "persons.json")
pj = json.load(io.open(P, encoding="utf-8"))
plist = pj if isinstance(pj, list) else (pj.get("persons") or list(pj.values()))
chart_tokens = set()
for p in plist:
    if not isinstance(p, dict):
        continue
    for k in ("name", "given", "surname", "fullName", "display"):
        s = p.get(k)
        if isinstance(s, str):
            for t in re.findall(r"[A-Za-zÀ-ÿ']+", s):
                chart_tokens.add(t)
print("\n-- is each token also a CHART person's own name token? --")
for v in sorted(vals):
    mask = v[0] + "." + "*" * (len(v) - 1)
    if re.search(r"\b" + re.escape(v) + r"\b", md):
        print(f"  {mask}: on chart = {v in chart_tokens}")
