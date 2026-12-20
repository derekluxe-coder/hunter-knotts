import re, html, urllib.parse, subprocess, time

BASE = "https://digital.statelib.lib.in.us/legacy/search.aspx"

def rows(raw):
    res = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)
        t = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in cells]
        if len(t) == 4 and t[0] != "Subject" and not t[0].isdigit():
            res.append(t)
    return res

def get(search, page, tag):
    p = {"index":4,"search":search,"results":1,"limit":100,"page":page}
    url = BASE + "?" + urllib.parse.urlencode(p)
    out = "scratch/_s22/_verif_%s_p%d.html" % (tag, page)
    subprocess.run(["curl","-s","-o",out,url], capture_output=True)
    raw = open(out, encoding="utf-8", errors="replace").read()
    return rows(raw)

allrows = []
for pg in range(1, 8):
    rr = get("Death 1875 New Albany", pg, "d1875")
    print("PAGE", pg, "rows", len(rr))
    if not rr:
        break
    allrows.extend(rr)
    if len(rr) < 100:
        break
    time.sleep(1)

print("TOTAL ROWS COLLECTED:", len(allrows))
print("\n=== every row whose text contains MOOR ===")
for t in allrows:
    j = " | ".join(t)
    if "MOOR" in j.upper():
        print("   ", j)

print("\n=== every row containing 'James' ===")
n = 0
for t in allrows:
    j = " | ".join(t)
    if re.search(r"\bJames\b", j):
        n += 1
        print("   ", j)
print("James-count:", n)

# count how many rows are genuinely dated 1875
y1875 = [t for t in allrows if "1875" in t[2]]
print("\nrows with 1875 in Sources:", len(y1875))
