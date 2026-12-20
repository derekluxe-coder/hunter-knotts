import re, os, html
OUT = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(OUT, "jwm_hsc_titles.html")
s = open(p, encoding="utf-8", errors="replace").read()
print("len", len(s))
# Veridian title list: links a=cl&cl=CL1&sp=CODE
rows = re.findall(r'<a[^>]+href="([^"]*a=cl[^"]*)"[^>]*>(.*?)</a>', s, re.S | re.I)
print("cl links:", len(rows))
seen = set()
for href, txt in rows:
    t = html.unescape(re.sub(r"<[^>]+>", " ", txt))
    t = re.sub(r"\s+", " ", t).strip()
    if not t or t in seen:
        continue
    seen.add(t)
    print(t, "||", html.unescape(href))
