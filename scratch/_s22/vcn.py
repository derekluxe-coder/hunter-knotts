import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

for naid in sys.argv[1:]:
    d, url = fetch({"naId": naid, "limit": 10})
    if "__error__" in d:
        print(naid, "ERR", d["__error__"]); continue
    hits = d["body"]["hits"]["hits"]
    if not hits:
        print(naid, "no hits"); continue
    rec = hits[0]["_source"]["record"]
    print("=" * 76)
    print("NAID", naid, "|", rec.get("title"))
    print("  variantControlNumbers:", json.dumps(rec.get("variantControlNumbers"), indent=1))
    print("  onlineResources:", json.dumps(rec.get("onlineResources"))[:400])
    po = rec.get("physicalOccurrences")
    print("  physicalOccurrences:", json.dumps(po)[:700])
    print("  subjects:", json.dumps(rec.get("subjects"))[:300])
