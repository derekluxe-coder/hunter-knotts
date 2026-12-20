# -*- coding: utf-8 -*-
"""Scan every committed revision of tools/dna_crosscheck.py for a sensitive surname in its
own source text (the 'leak in prose' the claim describes). Prints hashes + booleans only."""
import importlib.util, json, sys, os, re, subprocess
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
spec = importlib.util.spec_from_file_location("dc", os.path.join(ROOT, "tools", "dna_crosscheck.py"))
dc = importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)
cap = {}
real = dc.assert_privacy
dc.assert_privacy = lambda b, must_not_appear=(): (cap.update(n=set(must_not_appear)), real(b, must_not_appear))[1]
dc.build()
names = {str(n).strip() for n in cap["n"] if len(str(n).strip()) >= 3 and str(n).strip() not in dc.PUBLISHED_NAMES}
print("guarded surnames NOT covered by PUBLISHED_NAMES:", len(names))
print("guarded surnames that ARE in PUBLISHED_NAMES (exempt):",
      len({str(n).strip() for n in cap["n"]}) - len(names))

revs = subprocess.run(["git","log","--format=%H %ad","--date=short","--","tools/dna_crosscheck.py"],
                      cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
revs = [r for r in revs if r.strip()]
print("committed revisions of the tool:", len(revs))
leaky = []
for r in revs:
    h, d = r.split()[0], r.split()[1]
    src = subprocess.run(["git","show",f"{h}:tools/dna_crosscheck.py"], cwd=ROOT,
                         capture_output=True).stdout.decode("utf-8","replace")
    n = sum(1 for nm in names if re.search(r"\b"+re.escape(nm)+r"\b", src))
    nci = sum(1 for nm in names if re.search(r"\b"+re.escape(nm)+r"\b", src, re.I))
    if n or nci:
        leaky.append((h[:8], d, n, nci))
print("revisions whose SOURCE contains a guarded surname (exact / any case):")
for h,d,n,nci in leaky: print("  ", h, d, n, nci)
if not leaky: print("   NONE")
