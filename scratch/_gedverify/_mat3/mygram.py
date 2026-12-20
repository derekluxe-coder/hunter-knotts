import re,sys
M=r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)"
YEAR=r"(?:\d{3,4}(?:/\d{2})?)"          # YEAR_GREG: NUMBER | NUMBER/DD
DATE=r"(?:(?:@#D[A-Z ]+@ )?(?:(?:\d{1,2} )?"+M+r" )?"+YEAR+r"(?: ?B\.C\.)?)"
DV="|".join([
 r"^"+DATE+r"$",
 r"^FROM "+DATE+r"(?: TO "+DATE+r")?$", r"^TO "+DATE+r"$",
 r"^BEF "+DATE+r"$", r"^AFT "+DATE+r"$", r"^BET "+DATE+r" AND "+DATE+r"$",
 r"^(?:ABT|CAL|EST) "+DATE+r"$",
 r"^INT "+DATE+r" \(.*\)$", r"^\(.*\)$",
])
rx=re.compile(DV)
bad=[]; n=0
for i,l in enumerate(open(r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged",encoding="utf-8-sig"),1):
    l=l.rstrip("\n").rstrip("\r")
    m=re.match(r"^(\d+) DATE (.*)$",l)
    if not m: continue
    n+=1; v=m.group(2)
    if not rx.match(v): bad.append((i,v))
print("DATE lines:",n,"non-conforming:",len(bad))
for b in bad: print("  line %d: %r"%b)
