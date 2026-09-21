#!/usr/bin/env python3
"""Read-only probe: where does the chart card count actually come from?"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cards_in(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    i = h.find("var P = [")
    if i < 0:
        return None
    a = h.index("[", i)
    depth = 0
    instr = False
    esc = False
    b = None
    for k in range(a, len(h)):
        c = h[k]
        if esc:
            esc = False
            continue
        if c == "\\":
            esc = True
            continue
        if c == '"':
            instr = not instr
            continue
        if instr:
            continue
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                b = k + 1
                break
    return json.loads(h[a:b])


print("=== DEPLOYED / SHELL CARD COUNTS ===")
for rel in ("deploy/main/index.html", "deploy/share/index.html", "snap/main/index.html", "out/index.html"):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print(f"{rel:32} MISSING")
        continue
    P = cards_in(p)
    if P is None:
        print(f"{rel:32} no 'var P = [' found")
        continue
    byahn = {c.get("ahn"): c for c in P}
    print(f"{rel:32} CARDS={len(P)}")
    for a in (165, 330, 331, 662, 663):
        c = byahn.get(a)
        if c:
            print(f"    ahn {a:>4}  t={c.get('t')!r:5} {c.get('nm')!r} yr={c.get('yr')!r}")
        else:
            print(f"    ahn {a:>4}  -- NO CARD --")
    from collections import Counter
    print("    tier histogram:", dict(Counter(c.get("t") for c in P)))

print()
print("=== persons.json BEFORE vs AFTER commit 5d738831 ===")
raw = subprocess.run(["git", "show", "5d738831^:record/persons.json"],
                     cwd=ROOT, capture_output=True)
before = json.loads(raw.stdout.decode("utf-8"))
after = json.load(open(os.path.join(ROOT, "record/persons.json"), encoding="utf-8"))
print("BEFORE total", len(before), "with ahn", len([p for p in before if p.get('ahn')]))
print("AFTER  total", len(after), "with ahn", len([p for p in after if p.get('ahn')]))
bmap = {}
for p in before:
    for a in (p.get("ahn") or []):
        bmap[a] = p
amap = {}
for p in after:
    for a in (p.get("ahn") or []):
        amap[a] = p
for a in (165, 330, 331, 662, 663):
    pb, pa = bmap.get(a), amap.get(a)
    print(f"ahn {a}:")
    print("   BEFORE:", (pb.get("id"), pb.get("name"), pb.get("father_id"), pb.get("mother_id")) if pb else "ABSENT")
    print("   AFTER :", (pa.get("id"), pa.get("name"), pa.get("father_id"), pa.get("mother_id")) if pa else "ABSENT")
print("ahns added by the commit:", sorted(set(amap) - set(bmap)))
print("ahns removed by the commit:", sorted(set(bmap) - set(amap)))
