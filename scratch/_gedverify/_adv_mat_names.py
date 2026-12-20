# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from ged4py.parser import GedcomReader
P = sys.argv[1]
from collections import Counter
buckets = Counter(); odd = []
with GedcomReader(P) as g:
    for rec in g.records0("INDI"):
        n = rec.sub_tag("NAME")
        sur = n.value[1] if n else None
        giv = n.value[0] if n else None
        buckets[sur] += 1
        if sur in ("Humprechtshausen", "elder", "shepherd"):
            odd.append((rec.xref_id, giv, sur))
print("PARSER: ged4py (third-party, independent of build.py)")
for x, g_, s in odd:
    print("   %-8s GIVN=%-46r SURN=%r" % (x, g_, s))
print()
print("   surname index buckets: Bruenner=%d  Humprechtshausen=%d  Werb=%d  elder=%d  shepherd=%d"
      % (buckets["Brünner"], buckets["Humprechtshausen"], buckets["Werb"],
         buckets["elder"], buckets["shepherd"]))
print("   a user searching SURN='Brünner' retrieves %d of the %d B-r-u-e-n-n-e-r people"
      % (buckets["Brünner"], buckets["Brünner"] + buckets["Humprechtshausen"] + buckets["shepherd"]))
