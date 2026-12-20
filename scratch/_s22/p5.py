import re
h = open(r"C:\users\derek\hunter-knotts\scratch\_s22\hsc_titles.html", encoding="utf-8", errors="replace").read()
rows = []
for m in re.finditer(r'<a[^>]+href="([^"]*sp=([A-Z0-9]+)[^"]*)"[^>]*>(.*?)</a>', h, re.S):
    t = re.sub(r"<[^>]+>", "", m.group(3)).strip()
    t = re.sub(r"\s+", " ", t)
    if "(" in t:
        rows.append((m.group(2), t))
seen = set()
out = []
for code, t in rows:
    if code in seen:
        continue
    seen.add(code)
    out.append((code, t))
print("TOTAL TITLES:", len(out))
# which ones have a date range covering Jan 1888
yr = re.compile(r"(\d{4})")
for code, t in out:
    years = [int(y) for y in yr.findall(t)]
    if years and min(years) <= 1888 <= max(years):
        print("COVERS1888:", code, "|", t)
print("----- ALL -----")
for code, t in out:
    print(code, "|", t)
