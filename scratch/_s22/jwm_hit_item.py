import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__))

j = json.load(open(os.path.join(OUT, "jwm_hit_d_w_iso.json"), encoding="utf-8"))
for r in j.get("results", []):
    md = r.get("metadata")
    if isinstance(md, str):
        md = json.loads(md)
    uid = None
    for g, es in (md or {}).items():
        if isinstance(es, list):
            for e in es:
                if (e.get("fieldName") or "").lower().startswith("unique"):
                    uid = e.get("value")
    if str(uid) == "70249" or "Moore, James" in json.dumps(md):
        print("#### FULL RAW RECORD ####")
        print(json.dumps(r, indent=2)[:7000])
        print()
        print("#### assets ####")
        print(json.dumps(r.get("assets"), indent=2)[:3000])
        print("#### children ####")
        print(json.dumps(r.get("children"), indent=2)[:1500])
        break
