import re,sys
MON=r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)"
YEAR=r"(?:\d{1,4}(?:/\d{2})?)"
D=r"(?:(?:@#D[A-Z_ ]+@ )?(?:(?:\d{1,2} )?"+MON+r" )?"+YEAR+r"(?: B\.C\.)?)"
alts=[D, "FROM "+D+"(?: TO "+D+")?", "TO "+D, "BEF "+D, "AFT "+D,
      "BET "+D+" AND "+D, "ABT "+D, "CAL "+D, "EST "+D,
      "INT "+D+r" \(.*\)", r"\(.*\)"]
DV=re.compile("^(?:"+"|".join(alts)+")$")
lines=open(sys.argv[1],encoding='utf-8-sig').read().splitlines()
n=0;bad=[]
for i,l in enumerate(lines,1):
    m=re.match(r"^\d+ DATE (.*)$",l)
    if m:
        n+=1
        if not DV.match(m.group(1)): bad.append((i,l))
print("DATE lines checked:",n)
print("INVALID DATE_VALUE:",len(bad))
for i,l in bad: print("  %d: %r"%(i,l))
