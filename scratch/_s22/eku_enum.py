import json, time, re, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
B = "https://digitalcollections.eku.edu/api/items"

def texts(it):
    d = {}
    for et in it.get("element_texts", []):
        d.setdefault(et["element"]["name"], []).append(et["text"])
    return d

items = []
page = 1
while True:
    r = S.get(B, params={"collection": 152, "per_page": 50, "page": page}, timeout=120)
    if r.status_code != 200:
        print("stop: HTTP", r.status_code, "page", page); break
    batch = r.json()
    if not batch:
        break
    for it in batch:
        d = texts(it)
        items.append({
            "id": it["id"],
            "title": (d.get("Title") or [""])[0],
            "date": (d.get("Date") or [""])[0],
            "desc": " | ".join(d.get("Description") or []),
            "ident": " | ".join(d.get("Identifier") or []),
            "subject": " | ".join(d.get("Subject") or []),
            "page": "https://digitalcollections.eku.edu/items/show/%d" % it["id"],
        })
    print("page", page, "-> total so far", len(items))
    page += 1
    if page > 60:
        break
    time.sleep(0.4)

with open("scratch/_s22/eku_madison_items.json", "w", encoding="utf-8") as f:
    json.dump(items, f, indent=1)
print("TOTAL ITEMS PULLED:", len(items))

# date distribution
def yr(s):
    m = re.search(r"\b(1[789]\d\d)\b", s or "")
    return int(m.group(1)) if m else None

years = {}
for it in items:
    y = yr(it["date"]) or yr(it["title"])
    years[y] = years.get(y, 0) + 1
print("\n--- EARLIEST YEARS PRESENT (<=1840) ---")
for y in sorted([k for k in years if k and k <= 1840]):
    print("   %d : %d item(s)" % (y, years[y]))
print("\nyears None:", years.get(None, 0))
print("min year:", min([k for k in years if k]), "max year:", max([k for k in years if k]))

print("\n--- ITEMS DATED 1790-1840 ---")
for it in sorted(items, key=lambda x: x["date"]):
    y = yr(it["date"]) or yr(it["title"])
    if y and 1790 <= y <= 1840:
        print("  %s | %-70s | %s" % (it["date"], it["title"][:70], it["page"]))

print("\n--- ANY ITEM MENTIONING HUNTER / RENTFRO / RENFRO ---")
pat = re.compile(r"(?i)\b(hunter|rent?fro\w*|renfro\w*)\b")
for it in items:
    blob = " ".join([it["title"], it["desc"], it["subject"], it["ident"]])
    if pat.search(blob):
        print("  %s | %s | %s" % (it["date"], it["title"][:80], it["page"]))
