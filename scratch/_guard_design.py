#!/usr/bin/env python3
"""Design check for the idmap invariant guard: find every legitimate by_ahn/by_label
overlap so the guard cannot produce a false positive. READ-ONLY."""
import json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = json.load(open(os.path.join(ROOT, "record/idmap.json"), encoding="utf-8"))
ps = json.load(open(os.path.join(ROOT, "record/persons.json"), encoding="utf-8"))

name_by_ahn = {}
for p in ps:
    for a in (p.get("ahn") or []):
        name_by_ahn[str(a)] = p.get("name") or ""


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\s*\(.*?\)\s*$", "", s)
    return re.sub(r"[^a-z0-9 ]", " ", s).split()


print("=== (a) next vs highest issued ===")
allv = list(im["by_ahn"].values()) + list(im["by_label"].values())
mx = max(int(v[1:]) for v in allv)
print(f"   next={im['next']}  max issued=P{mx:04d}  -> {'OK' if im['next'] > mx else 'VIOLATION'}")

print()
print("=== (b1) an id under two different ahn keys ===")
seen = {}
dup = []
for k, v in im["by_ahn"].items():
    if v in seen:
        dup.append((v, seen[v], k))
    seen[v] = k
print("   ", dup or "none")

print()
print("=== (b2) ids appearing in BOTH by_ahn and by_label — legit alias or collision? ===")
ahn_of = {v: k for k, v in im["by_ahn"].items()}
for lbl, pid in im["by_label"].items():
    if pid not in ahn_of:
        continue
    a = ahn_of[pid]
    nm = name_by_ahn.get(a, "<no persons.json entry>")
    lt, nt = set(norm(lbl)), set(norm(nm))
    shared = lt & nt
    verdict = "ALIAS (shares a name token)" if shared else "*** COLLISION — no shared name token ***"
    print(f"   {pid}  label={lbl!r}")
    print(f"        ahn {a} = {nm!r}   shared tokens={sorted(shared)}  -> {verdict}")

print()
print("=== label-only ids (no by_ahn entry) — must NOT be flagged ===")
lonly = [(l, p) for l, p in im["by_label"].items() if p not in ahn_of]
print(f"   {len(lonly)} label-only ids, e.g. {lonly[:3]}")
