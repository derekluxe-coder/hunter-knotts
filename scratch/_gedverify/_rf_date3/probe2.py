import collections, io, re
from ged4py.date import DateValue
path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
cnt=collections.Counter(); bad=[]
cur=None
for i, raw in enumerate(io.open(path, encoding="utf-8-sig"), 1):
    line = raw.rstrip("\r\n")
    m = re.match(r"^0 @(\w+)@ ", line)
    if m: cur = m.group(1)
    if line.startswith("2 DATE ") or line.startswith("1 DATE "):
        val = line.split(" ", 2)[2]
        dv = DateValue.parse(val)
        k = type(dv).__name__
        cnt[k]+=1
        if k == "DateValuePhrase":
            bad.append((i, cur, val, str(dv)))
print("total DATE lines:", sum(cnt.values()))
print("DATE value classes:", dict(cnt))
print("unparseable (DateValuePhrase):", len(bad))
for b in bad: print("   line",b[0],"@%s@"%b[1],"raw=%r"%b[2],"-> repr",b[3])
