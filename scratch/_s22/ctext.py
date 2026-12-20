"""Full-text search of NARA crowd-sourced contributions (transcriptions/tags/
comments). This index is searchable even where the catalog description is not."""
import json, os, sys, urllib.parse, subprocess, time

BASE = "https://catalog.archives.gov/proxy/contributions/search"
P = os.path.dirname(os.path.abspath(__file__))


def get(params, tries=15):
    url = BASE + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        p = subprocess.run(["curl", "-s", "--max-time", "90", url], capture_output=True)
        if p.stdout[:1] == b"{":
            return json.loads(p.stdout.decode("utf-8", "replace")), url
        time.sleep(min(1.0 * (i + 1), 6.0))
    return {"__error__": "non-JSON"}, url


PLAN = [
    ("reynolds_jessamine", '"Thomas Reynolds" Jessamine'),
    ("jessamine_reynolds2", 'Jessamine Reynolds'),
    ("hunter_madison_ky", 'Hunter "Madison County" Kentucky'),
    ("crumpler_jones", 'Crumpler Jones'),
    ("crumpler", 'Crumpler'),
    ("normanda", 'Normanda'),
    ("tipton_indiana", '"Tipton County" Indiana'),
    ("enoch_garner", '"Enoch Garner"'),
    ("garner_elizabeth", '"Enoch Garner" Elizabeth'),
    ("archibald_montgomery", '"Archibald Montgomery"'),
    ("adam_bouse", '"Adam Bouse"'),
    ("annis_bouse", 'Bouse Annis'),
    ("matthew_jones_indiana", '"Matthew Jones" Indiana'),
    ("molly_crumpler", 'Molly Crumpler'),
    ("catherine_willis", '"Catherine Willis" Reynolds'),
]

out = []
for label, q in PLAN:
    d, url = get({"q": q, "limit": 20})
    if "__error__" in d:
        print("!! %-24s ERROR" % label)
        out.append({"label": label, "query": q, "url": url, "total": None, "rows": [], "error": "non-JSON"})
        continue
    hits = d["body"]["hits"]
    total = hits["total"]["value"]
    rows = []
    for h in hits["hits"]:
        r = h["_source"]["record"]
        rows.append({
            "type": r.get("contributionType"),
            "naId": (r.get("target") or {}).get("naId"),
            "objectId": (r.get("target") or {}).get("objectId"),
            "text": r.get("contribution") or "",
        })
    out.append({"label": label, "query": q, "url": url, "total": total, "rows": rows, "error": None})
    print("=" * 84)
    print("%s :: q=%s :: TOTAL=%s" % (label, q, total))
    for row in rows[:8]:
        print("  [%s] naId=%s obj=%s" % (row["type"], row["naId"], row["objectId"]))
        print("      %s" % row["text"][:300].replace("\n", " / "))
    sys.stdout.flush()
    time.sleep(0.8)

with open(os.path.join(P, "ctext.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nSAVED ctext.json")
