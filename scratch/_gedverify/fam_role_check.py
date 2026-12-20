#!/usr/bin/env python3
"""Cross-check 1 SEX against the HUSB/WIFE role the same file gives the person."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
L = open(ROOT + r"\record\hunter-knotts.ged", encoding="utf-8").read().split("\n")

sex, name, sexline = {}, {}, {}
cur = None
for i, l in enumerate(L, 1):
    m = re.fullmatch(r"0 @(P\d{4})@ INDI", l)
    if m: cur = m.group(1); continue
    if l.startswith("0 "): cur = None; continue
    if cur and l.startswith("1 SEX "): sex[cur] = l[6:]; sexline[cur] = i
    if cur and l.startswith("1 NAME "): name[cur] = l[7:]

role, famline = {}, {}
curf = None
for i, l in enumerate(L, 1):
    m = re.fullmatch(r"0 @(F\d{4})@ FAM", l)
    if m: curf = m.group(1); continue
    if l.startswith("0 "): curf = None; continue
    if curf:
        m = re.fullmatch(r"1 (HUSB|WIFE) @(P\d{4})@", l)
        if m:
            role.setdefault(m.group(2), []).append((m.group(1), curf, i))

print("=== SEX vs FAM role contradictions (HUSB must be M, WIFE must be F) ===")
bad = 0
for pid, rs in sorted(role.items()):
    s = sex.get(pid)
    for (r, f, i) in rs:
        want = "M" if r == "HUSB" else "F"
        if s is not None and s != want and s != "U":
            bad += 1
            print("  CONTRADICTION %s %r : 1 SEX %s (line %s) but %s of %s (line %d)"
                  % (pid, name.get(pid), s, sexline.get(pid), r, f, i))
print("  contradictions:", bad)

print()
print("=== people with a FAM role but NO SEX line (sex recoverable from structure, omitted) ===")
n = 0
for pid, rs in sorted(role.items()):
    if sex.get(pid) is None:
        n += 1
        print("  %s %r  role(s)=%s" % (pid, name.get(pid), [(r, f, i) for r, f, i in rs]))
print("  count:", n)

print()
print("=== people with NO SEX line at all (%d) and whether they have any FAM role ===" % sum(1 for p in name if p not in sex))
for pid in sorted(name):
    if pid not in sex:
        print("  %-6s %-60r famrole=%s" % (pid, name[pid], role.get(pid, "-")))
