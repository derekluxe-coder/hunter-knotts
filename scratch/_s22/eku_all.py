import json, os, re, time, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
os.makedirs("scratch/_s22/eku", exist_ok=True)

# ---- 1. list every EKU collection, flag Madison / county-record ones
print("#### EKU COLLECTIONS ####")
page = 1; colls = []
while True:
    r = S.get("https://digitalcollections.eku.edu/api/collections", params={"per_page": 50, "page": page}, timeout=90)
    b = r.json()
    if not b: break
    colls += b
    page += 1
    if page > 20: break
def texts(o):
    d = {}
    for et in o.get("element_texts", []):
        d.setdefault(et["element"]["name"], []).append(et["text"])
    return d
madison = []
for c in colls:
    d = texts(c)
    t = (d.get("Title") or [""])[0]
    n = c.get("items", {}).get("count")
    flag = ""
    if re.search(r"(?i)madison|court|county|marriage|will|probate|guardian|deed", t):
        flag = "  <== "
        madison.append((c["id"], t, n))
    print("  id=%-5s items=%-6s %s%s" % (c["id"], n, t[:85], flag))
print("\nTOTAL COLLECTIONS:", len(colls))

# ---- 2. site-wide item search for Hunter / Rentfro via Omeka search param
print("\n#### SITE-WIDE ITEM SEARCH ####")
for term in ["Hunter", "Rentfro", "Renfro", "Rentfroe"]:
    got = []
    page = 1
    while page <= 6:
        r = S.get("https://digitalcollections.eku.edu/api/items",
                  params={"search": term, "per_page": 50, "page": page}, timeout=120)
        try:
            b = r.json()
        except Exception:
            print("  ", term, "HTTP", r.status_code, r.text[:200]); break
        if not isinstance(b, list) or not b: break
        got += b
        page += 1
        time.sleep(0.3)
    print("=" * 74)
    print("TERM:", term, "-> items:", len(got))
    for it in got:
        d = texts(it)
        ttl = (d.get("Title") or [""])[0]
        if re.search(r"(?i)" + term[:6], ttl + " " + " ".join(d.get("Description") or [])):
            print("   %-10s | %-58s | %s | coll %s" % (
                (d.get("Date") or [""])[0][:10], ttl[:58],
                "https://digitalcollections.eku.edu/items/show/%d" % it["id"],
                it.get("collection", {}).get("id")))
            desc = " ".join(d.get("Description") or [])
            if desc:
                print("        DESC:", desc[:400])
