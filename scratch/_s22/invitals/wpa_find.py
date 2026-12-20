import re, sys

P = "scratch/_s22/invitals/FloydWPA_djvu.txt"
t = open(P, encoding="utf-8", errors="replace").read()
lines = t.split("\n")

pats = sys.argv[1:] or ["Steph", "Steven", "Stev", "Felind", "Melind", "linda", "CH-15", "CH 15", "CH-I5"]
for p in pats:
    rx = re.compile(re.escape(p), re.I)
    hits = [(i, l) for i, l in enumerate(lines) if rx.search(l)]
    print("### pattern %-12r  -> %d lines" % (p, len(hits)))
    for i, l in hits[:60]:
        print("   L%-6d %s" % (i, l.strip()[:190]))
    print()
