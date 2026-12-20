import json, sys, time, urllib.parse, requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/1.0"}
S = requests.Session()
S.headers.update(UA)

def meta(item):
    return S.get("https://archive.org/metadata/" + item, timeout=60).json()

def inside(item, term):
    m = meta(item)
    server = m.get("server")
    d = m.get("dir")
    if not server or not d:
        return {"error": "no server/dir", "raw": {k: m.get(k) for k in ("server", "dir", "is_dark")}}
    u = ("https://" + server + "/fulltext/inside.php?item_id=" + item +
         "&doc=" + item + "&path=" + urllib.parse.quote(d) +
         "&q=" + urllib.parse.quote(term))
    r = S.get(u, timeout=120)
    try:
        return r.json()
    except Exception:
        return {"error": "nonjson", "status": r.status_code, "body": r.text[:300], "url": u}

ITEMS = [
    "kentuckygenealog0000glen",
    "kentuckyrecordse0001arde",
    "kentuckypioneerc0000mrsh",
    "kentuckypioneerc0000harr_e5v7",
    "scottspaperskent0000unse",
    "glimpsesofhistor00dorr",
]
TERMS = ['"Madison County" Hunter', 'Hunter guardian', 'Rentfroe', 'Renfro Madison']

out = {}
for it in ITEMS:
    out[it] = {}
    for t in TERMS:
        res = inside(it, t)
        n = len(res.get("matches", [])) if isinstance(res, dict) else 0
        print("=" * 78)
        print(it, "|", t, "| indexed=", res.get("indexed"), "| matches=", n, "|", res.get("error", ""))
        for mm in (res.get("matches") or [])[:12]:
            txt = mm.get("text", "").replace("\n", " ")
            pg = (mm.get("par") or [{}])[0].get("page")
            print("   [p%s] %s" % (pg, txt[:400]))
        out[it][t] = res
        time.sleep(1.5)

with open("scratch/_s22/ia_inside_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nwrote scratch/_s22/ia_inside_results.json")
