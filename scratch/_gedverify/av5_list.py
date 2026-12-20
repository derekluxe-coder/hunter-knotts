import re
lines=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
cur=None; recs=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(\w+)@ (INDI|SUBM)',l)
    if m: cur=(m.group(1),m.group(2))
    if l.startswith("1 NAME "): recs.append((i,cur,l[7:]))
def parts(s):
    m=re.match(r'^(.*?)\s*/(.*?)/\s*(.*)$',s)
    return (m.group(1),m.group(2),m.group(3)) if m else (s,None,"")
print("=== slash-count != 2 ===")
for i,c,s in recs:
    if s.count("/")!=2: print(f"{i:5} {c} |{s}|")
print("\n=== every NAME with comma / digit / paren in it ===")
n=0
for i,c,s in recs:
    g,su,sfx=parts(s)
    blob=" ".join(v for v in (g,su,sfx) if v)
    flags="".join(f for f,t in (("C",","in blob),("D",bool(re.search(r"\d",blob))),("P",bool(re.search(r"[()]",blob)))) if t)
    if flags:
        n+=1
        print(f"{i:5} {c[0]:6} [{flags}] given={g!r} SURN={su!r}")
print("count:",n)
