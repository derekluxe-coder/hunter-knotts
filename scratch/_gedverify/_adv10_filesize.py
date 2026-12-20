import collections
import hashlib

p = r"record/hunter-knotts.ged"
raw = open(p, "rb").read()
print("md5:", hashlib.md5(raw).hexdigest(), "bytes:", len(raw))
txt = raw.decode("utf-8")
lines = txt.split("\n")
if lines and lines[-1] == "":
    lines = lines[:-1]

vals = []
maxline = 0
maxlinen = 0
over254 = 0
for i, l in enumerate(lines, 1):
    l = l.rstrip("\r")
    n = len(l)
    if n > maxline:
        maxline = n
        maxlinen = i
    if n > 254:
        over254 += 1
    if l.startswith("2 FILE "):
        vals.append((i, l[len("2 FILE "):]))

over = [(i, v) for i, v in vals if len(v) > 30]
vs = sorted(vals, key=lambda x: -len(x[1]))
print("total '2 FILE ' lines :", len(vals))
print("values > 30 chars     :", len(over))
print("values <= 30 chars    :", len(vals) - len(over))
print("longest FILE value    :", len(vs[0][1]), "chars at line", vs[0][0])
print("longest value text    :", vs[0][1])
print("full line length there:", len("2 FILE " + vs[0][1]), "chars (spec line limit 255)")
print("longest line in file  :", maxline, "chars at line", maxlinen)
print("lines over 254 chars  :", over254)
print()
print("FILE values <= 30 chars:")
for i, v in vals:
    if len(v) <= 30:
        print("   line", i, repr(v), len(v))
print()
lvl = collections.Counter(l.split(" ")[0] for l in lines if " FILE " in l or l.endswith(" FILE"))
print("levels on which a FILE tag appears:", dict(lvl))
print("length buckets:", dict(sorted(collections.Counter(len(v) // 10 * 10 for _, v in vals).items())))
