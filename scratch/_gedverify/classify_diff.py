#!/usr/bin/env python3
"""Classify every difference between the shipped .ged and independent.ged."""
import re, sys, collections, json, difflib, os

SHIP = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
MINE = r"C:\users\derek\hunter-knotts\scratch\_gedverify\independent.ged"


def parse(path):
    recs, cur, order = {}, None, []
    for i, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        m = re.match(r"^0 (?:@([^@]+)@ )?(\w+)", line)
        if m:
            key = m.group(1) or m.group(2)
            cur = {"key": key, "type": m.group(2), "lines": [], "start": i}
            recs[key] = cur
            order.append(key)
            continue
        if cur is not None:
            cur["lines"].append((i, line))
    return recs, order


ship, ship_order = parse(SHIP)
mine, mine_order = parse(MINE)

print("=== RECORD COUNTS ===")
for name, r in (("shipped", ship), ("mine", mine)):
    c = collections.Counter(v["type"] for v in r.values())
    print(" ", name, dict(sorted(c.items())), " total lines",
          sum(1 for _ in open(SHIP if name == "shipped" else MINE, encoding="utf-8")))

print("\n=== RECORDS PRESENT IN ONE FILE ONLY ===")
only_ship = [k for k in ship_order if k not in mine]
only_mine = [k for k in mine_order if k not in ship]
print("  only in shipped:", only_ship)
print("  only in mine   :", only_mine)

print("\n=== TAG PATH TALLY (level1/level2 paths) ===")


def tally(recs):
    t = collections.Counter()
    for r in recs.values():
        stack = {}
        for _, line in r["lines"]:
            lv = int(line.split(" ", 1)[0])
            tag = line.split(" ")[1] if len(line.split(" ")) > 1 else ""
            stack[lv] = tag
            path = r["type"] + "." + ".".join(stack[x] for x in sorted(stack) if x <= lv)
            t[path] += 1
    return t


ts, tm = tally(ship), tally(mine)
allp = sorted(set(ts) | set(tm))
for p in allp:
    a, b = ts.get(p, 0), tm.get(p, 0)
    flag = "" if a == b else "   <-- DIFFERS"
    print("  %-46s shipped %4d   mine %4d%s" % (p, a, b, flag))

# ---------------------------------------------------------------- name lines
print("\n=== NAME LINES THAT DIFFER (INDI) ===")
ndiff = 0
for k in ship_order:
    if ship[k]["type"] != "INDI" or k not in mine:
        continue
    sn = [l for _, l in ship[k]["lines"] if l.startswith("1 NAME")]
    mn = [l for _, l in mine[k]["lines"] if l.startswith("1 NAME")]
    if sn != mn:
        ndiff += 1
        print("  %s  shipped %-52s mine %s" % (k, sn[0][7:] if sn else "-",
                                               " | ".join(x[7:] for x in mn)))
print("  total INDI whose NAME differs:", ndiff)

# --------------------------------------------------------------- date lines
print("\n=== FACT DATE/PLAC LINES THAT DIFFER ===")
ddiff = 0
for k in ship_order:
    if k not in mine or ship[k]["type"] not in ("INDI", "FAM"):
        continue
    def facts(rec):
        out, cur = [], None
        for _, l in rec["lines"]:
            if re.match(r"^1 (BIRT|DEAT|BURI|MARR)", l):
                cur = l.split()[1]
                out.append([cur])
            elif cur and re.match(r"^2 (DATE|PLAC)", l):
                out[-1].append(l)
            elif re.match(r"^[01] ", l) and not re.match(r"^1 (BIRT|DEAT|BURI|MARR)", l):
                cur = None
        return out
    a, b = facts(ship[k]), facts(mine[k])
    if a != b:
        ddiff += 1
        print("  %s shipped=%s  mine=%s" % (k, a, b))
print("  total records whose BIRT/DEAT/BURI/MARR DATE+PLAC differ:", ddiff)

# ------------------------------------------------------------ source records
print("\n=== SOUR RECORD DIFFERENCES ===")
trunc = 0
for k in ship_order:
    if ship[k]["type"] != "SOUR" or k not in mine:
        continue
    st = [l for _, l in ship[k]["lines"] if l.startswith("1 TITL")]
    if st and st[0].endswith("\u2026"):
        trunc += 1
print("  shipped SOUR records whose TITL was truncated with an ellipsis:", trunc)
sf = sum(1 for r in ship.values() for _, l in r["lines"] if l.startswith("2 FILE"))
sform = sum(1 for r in ship.values() for _, l in r["lines"] if l.startswith("3 FORM"))
mf = sum(1 for r in mine.values() for _, l in r["lines"] if l.startswith("2 FILE"))
mform = sum(1 for r in mine.values() for _, l in r["lines"] if l.startswith("3 FORM"))
print("  shipped: 2 FILE=%d with 3 FORM=%d   mine: 2 FILE=%d with 3 FORM=%d" % (sf, sform, mf, mform))

# --------------------------------------------------------- citation coverage
print("\n=== SOURCE CITATION COVERAGE ===")
def cited(recs):
    return set(re.findall(r"@S\d+@", "\n".join(l for r in recs.values()
                                               for _, l in r["lines"]
                                               if re.match(r"^[12] SOUR @", l))))
cs, cm = cited(ship), cited(mine)
declared_ship = {k for k, v in ship.items() if v["type"] == "SOUR"}
declared_mine = {k for k, v in mine.items() if v["type"] == "SOUR"}
print("  shipped: %d SOUR records declared, %d ever cited (%d orphan SOUR records)"
      % (len(declared_ship), len(cs), len(declared_ship) - len(cs)))
print("  mine   : %d SOUR records declared, %d ever cited (%d orphan SOUR records)"
      % (len(declared_mine), len(cm), len(declared_mine) - len(cm)))

# ------------------------------------------------------------- raw line diff
a = open(SHIP, encoding="utf-8").read().splitlines()
b = open(MINE, encoding="utf-8").read().splitlines()
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
eq = ins = dele = rep = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        eq += i2 - i1
    elif tag == "insert":
        ins += j2 - j1
    elif tag == "delete":
        dele += i2 - i1
    else:
        rep += max(i2 - i1, j2 - j1)
print("\n=== RAW LINE DIFF (shipped -> mine) ===")
print("  shipped lines %d, mine lines %d" % (len(a), len(b)))
print("  identical %d, replaced %d, only-in-shipped %d, only-in-mine %d" % (eq, rep, dele, ins))
