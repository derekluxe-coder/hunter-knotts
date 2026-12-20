# -*- coding: utf-8 -*-
"""SKEPTIC C19: independently regex the delivered report for privacy leaks.
Read-only. Never prints a forbidden VALUE -- prints counts and redacted shapes only."""
import io, json, os, re, sys

ROOT = r"C:\users\derek\hunter-knotts"
MD = os.path.join(ROOT, "scratch", "dna", "DNA_CROSSCHECK_17SEP.md")
RAW = os.path.join(ROOT, "dna", "ftdna", "matches_20260904.json")
RUN = os.path.join(ROOT, "scratch", "dna", "_run.json")

md = io.open(MD, encoding="utf-8").read()
print("REPORT", MD)
print("  bytes", len(md.encode("utf-8")), " chars", len(md))

CHECKS = [
    (r"_ekit=", "eKit token"),
    (r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "email"),
    (r"\bB\d{7}\b", "kit number"),
    (r"[A-Za-z0-9+/]{14,}={1,2}", "padded base64"),
]
print("\n-- A. literal pattern checks on the .md --")
for pat, what in CHECKS:
    hits = re.findall(pat, md)
    print(f"  {what:16s}: {len(hits)} hit(s)" + ("" if not hits else "  FIRST SHAPE=" + re.sub(r"\w", "x", hits[0][:14])))

d = json.load(io.open(RAW, encoding="utf-8"))
rows = d["matches"]
print("\n-- B. raw file --")
print("  rows", len(rows), " header totalCount", d.get("totalCount"), " match_count", d.get("match_count"))

# every 'name' value, and constructed first+last, checked against the .md
PUB = {"Donna Biby Goble", "Joyce Biby", "R Biby"}
name_hits = {}
last_hits = {}
for r_ in rows:
    nm = (r_.get("name") or "").strip()
    if len(nm) >= 5 and re.search(r"(?<![\w'])" + re.escape(nm) + r"(?![\w'])", md):
        name_hits.setdefault(nm, 0)
        name_hits[nm] += 1
    ln = (r_.get("lastName") or "").strip()
    if len(ln) >= 3:
        last_hits.setdefault(ln, 0)

print("\n-- C. full match 'name' values appearing verbatim in the .md --")
print("  distinct full names found:", len(name_hits))
for nm in sorted(name_hits):
    tag = "PUBLISHED-OK" if nm in PUB else "*** NOT PUBLISHED ***"
    shown = nm if nm in PUB else (nm[0] + "." + "*" * (len(nm) - 1))
    print(f"    {tag}  {shown}")

# D. surnames of the specific rows the report discusses (Y / mt / X) -- the gate's own denominator
print("\n-- D. Y / mt / X row surnames vs the .md --")
sens = []
for r_ in rows:
    y = (r_.get("yDnaHaplogroup") or "")
    mt = (r_.get("mtDnaHaplogroup") or "")
    if y == "R-SRY2627" or mt.startswith("H13") or r_.get("isXMatch"):
        sens.append(r_)
print("  sensitive rows (Y R-SRY2627 | mt H13* | isXMatch):", len(sens))
leaked = []
for r_ in sens:
    for fld in ("lastName", "firstName", "name"):
        v = (r_.get(fld) or "").strip()
        if len(v) >= 3 and v not in PUB and re.search(r"\b" + re.escape(v) + r"\b", md):
            leaked.append((fld, v))
print("  sensitive-row name tokens present in the .md:", len(leaked))
for fld, v in leaked:
    print(f"    LEAK field={fld} value={v[0] + '.' + '*' * (len(v) - 1)}  (len {len(v)})")
