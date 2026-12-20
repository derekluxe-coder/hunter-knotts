import re, html, io, sys

p = "scratch/_s22/_verif_isl_raw.html"
raw = open(p, encoding="utf-8", errors="replace").read()

print("=== raw length:", len(raw))

# find every table row
rows = re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S | re.I)
print("=== tr count:", len(rows))

out = []
for r in rows:
    cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)
    txt = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in cells]
    txt = [re.sub(r"\s+", " ", t) for t in txt]
    if any(t for t in txt):
        out.append(txt)

for i, t in enumerate(out):
    joined = " | ".join(t)
    print(i, "||", joined[:400])
