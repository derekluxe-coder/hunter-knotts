import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

IDS = sys.argv[1:] or ["127528586", "187020724", "186445135", "198779899", "54133232"]

out = {}
for naid in IDS:
    d, url = fetch({"naId": naid, "limit": 10})
    rec = None
    if "__error__" not in d:
        for h in d.get("body", {}).get("hits", {}).get("hits", []):
            s = h.get("_source", {})
            r = s.get("record", {}) or {}
            if str(r.get("naId")) == str(naid) or str(h.get("_id")) == str(naid):
                rec = r
                break
    if rec is None:
        print("!! %s not resolved (err=%s)" % (naid, d.get("__error__")))
        continue
    out[naid] = rec
    print("=" * 78)
    print("NAID", naid, "->", rec.get("title"))
    print("  level:", rec.get("levelOfDescription"), "| recordType:", rec.get("recordType"))
    anc = rec.get("ancestors") or []
    for a in anc:
        print("  ANC [%s] %s :: %s" % (a.get("naId"), a.get("levelOfDescription"), (a.get("title") or "")[:90]))
    dobj = rec.get("digitalObjects") or []
    print("  digitalObjects:", len(dobj))
    for o in dobj[:3]:
        print("     ", o.get("objectId"), o.get("objectType"), (o.get("objectUrl") or "")[:110])
    for k in ("scopeAndContentNote", "generalNoteArray", "inclusiveStartDate", "inclusiveEndDate", "coverageDates", "variantControlNumberArray", "physicalOccurrenceArray"):
        v = rec.get(k)
        if v:
            print("  %s: %s" % (k, json.dumps(v)[:500]))

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "detail.json")
with open(p, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nSAVED", p)
