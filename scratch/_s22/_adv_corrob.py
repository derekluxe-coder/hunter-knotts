import re, os, html

root = r"C:\users\derek\hunter-knotts"
d = os.path.join(root, "scratch", "_s22", "inobits")

files = [
    "hutson_palladium_LOC_19060416_p8.txt",
    "RPD19060416_p8_text.plain.txt",
    "INN18981222_p1_text.plain.txt",
    "IJ18860406_p7_text.plain.txt",
    "INR19330429_p6_text.plain.txt",
    "enos_hutson_sentinel_18871026_p1.txt",
]

for f in files:
    p = os.path.join(d, f)
    if not os.path.exists(p):
        print("MISSING", f)
        continue
    t = open(p, encoding="utf-8", errors="replace").read()
    t2 = re.sub(r"[ \t]+", " ", t)
    hits = {}
    for kw in ["Gilman", "Gilrnan", "Oilman", "Muncie", "Delaware", "Hutson", "Hudson", "Enos", "Melvina", "L. E. & W", "Selma", "Albany"]:
        c = len(re.findall(re.escape(kw), t2, re.I))
        if c:
            hits[kw] = c
    print("=" * 66)
    print(f, "bytes", len(t), hits)
    for kw in ["Gilman", "Oilman", "Gilrnan", "Muncie"]:
        for mm in re.finditer(re.escape(kw), t2, re.I):
            s = max(0, mm.start() - 350)
            e = min(len(t2), mm.end() + 350)
            print("  ---- %s ----" % kw)
            print("  " + t2[s:e].replace("\n", " "))
