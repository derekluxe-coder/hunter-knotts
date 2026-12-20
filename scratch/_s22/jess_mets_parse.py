import re, json
p = "scratch/_s22/jess/xt74xg9f598g_mets.txt"
x = open(p, encoding="utf-8", errors="replace").read()
print("len", len(x))
# file groups
for m in re.finditer(r'<mets:fileGrp[^>]*>', x):
    print("FILEGRP:", m.group(0))
print("-" * 70)
# sample a few mets:file entries
fs = re.findall(r'<mets:file\b[^>]*>.*?</mets:file>', x, re.S)
print("n files", len(fs))
for f in fs[:6]:
    print(" ".join(f.split())[:300])
print("-" * 70)
# div structure labels
divs = re.findall(r'<mets:div\b[^>]*>', x)
print("n divs", len(divs))
for d in divs[:25]:
    print(d[:220])
