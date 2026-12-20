import re
lines=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
cur=None;v=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(\w+)@ INDI',l)
    if m: cur=m.group(1)
    if l.startswith("1 NAME ") and cur:
        s=l[7:]
        txt=s.replace("/","")
        bad=[]
        if "," in txt: bad.append("comma")
        if re.search(r'\d',txt): bad.append("number")
        if re.search(r"[()'—\[\]]",txt): bad.append("special-char")
        if s.count("/")!=2: bad.append("slash-count=%d"%s.count("/"))
        if bad: v.append((i,cur,s,bad))
print("NAME lines violating NAME_TEXT (5.5.1 p.55: 'excluding commas, numbers,")
print("special characters not considered diacritics') or NAME_PERSONAL slash grammar:")
for i,c,s,b in v: print(f"  line {i:5} {c}  {'+'.join(b):22} | 1 NAME {s}")
print("TOTAL:",len(v),"of 167 INDI =",round(100*len(v)/167,1),"%")
