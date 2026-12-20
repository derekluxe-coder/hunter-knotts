import json, time, urllib.parse, requests
UA = {"User-Agent": "Mozilla/5.0 research/1.0"}
S = requests.Session(); S.headers.update(UA)

def inside(item, term):
    m = S.get("https://archive.org/metadata/" + item, timeout=60).json()
    srv, d = m.get("server"), m.get("dir")
    restricted = (m.get("metadata") or {}).get("access-restricted-item")
    if not srv or not d:
        return {"err": "no server", "restricted": restricted}
    u = ("https://" + srv + "/fulltext/inside.php?item_id=" + item + "&doc=" + item +
         "&path=" + urllib.parse.quote(d) + "&q=" + urllib.parse.quote(term))
    r = S.get(u, timeout=120)
    try:
        j = r.json(); j["restricted"] = restricted; return j
    except Exception:
        return {"err": "HTTP %s (lending/restricted)" % r.status_code, "restricted": restricted}

ITEMS = [
    "glimpsesofhistor00dorr",
    "indextoregistero23kent",
    "historicfamilies00gree",
    "kentuckypioneers0000daug",
    "3015oldkentuckye0000will",
    "oldkentuckyentri0000jill",
    "kentuckymarriage0000kent",
    "parkofkentucky1700gumn",
    "the-register-of-the-kentucky-state-historical-society-vol.-11-no.-32-the-first-p",
]
TERMS = ["Rentfroe", "Rentfro", "Renfro", "Hunter"]

for it in ITEMS:
    print("#" * 78)
    for t in TERMS:
        res = inside(it, t)
        ms = res.get("matches") or []
        print("%-64s %-9s restricted=%-5s matches=%-4s %s"
              % (it[:64], t, res.get("restricted"), len(ms), res.get("err", "")))
        for mm in ms[:6]:
            pg = (mm.get("par") or [{}])[0].get("page")
            print("      [p%s] %s" % (pg, " ".join(mm.get("text", "").split())[:330]))
        time.sleep(1.0)
