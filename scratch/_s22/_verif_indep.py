import re, html, glob

rows = []
for f in sorted(glob.glob("scratch/_s22/_verif_d1875_p*.html")):
    raw = open(f, encoding="utf-8", errors="replace").read()
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)
        t = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in cells]
        if len(t) == 4 and t[0] != "Subject" and not t[0].isdigit():
            rows.append(t)

print("ISL rows loaded:", len(rows))
print("\n=== ISL rows whose Sources mention 2-5-1875 or 2-6-1875 ===")
for t in rows:
    if re.search(r"\b2-[56]-1875\b", t[2]):
        print("   ", " | ".join(t))

print("\n=== ISL: any DODGE? ===")
for t in rows:
    if "DODGE" in " ".join(t).upper():
        print("   ", " | ".join(t))
else:
    pass
print("   (end)")

print("\n=== ISL: any HOWK / LLOYD ? ===")
for t in rows:
    u = " ".join(t).upper()
    if "HOWK" in u or "LLOYD" in u:
        print("   ", " | ".join(t))
