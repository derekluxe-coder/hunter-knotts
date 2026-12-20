"""Enumerate NARA Catalog file/item TITLES for a surname, all pages."""
import json, sys, time, urllib.parse, urllib.request

B = "https://catalog.archives.gov/proxy/records/search"

def page(name, offset):
    url = B + "?" + urllib.parse.urlencode({"title": name, "limit": 20, "offset": offset})
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               "User-Agent": "Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "replace"))

def all_titles(name, cap=200):
    out, off = [], 0
    while off < cap:
        d = page(name, off)
        h = d["body"]["hits"]
        tot = h["total"]["value"]
        for x in h["hits"]:
            r = x["_source"].get("record", {})
            anc = r.get("ancestors") or []
            out.append((r.get("naId"), r.get("title"),
                        anc[-1].get("title") if anc else "",
                        r.get("totalDigitalObjects")))
        off += 20
        if off >= tot:
            break
        time.sleep(0.8)
    return tot, out

if __name__ == "__main__":
    for name in sys.argv[1:]:
        tot, rows = all_titles(name)
        print(f"===== TITLE={name}  total={tot}  retrieved={len(rows)}")
        for naid, title, parent, dob in rows:
            print(f"  {naid} | obj={dob} | {title}")
            print(f"       series: {parent}")
        print()
        time.sleep(1)
