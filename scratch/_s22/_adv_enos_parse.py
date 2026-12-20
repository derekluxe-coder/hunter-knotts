import json, io, sys
p = r"scratch/_s22/_adv_enos_solr.json"
d = json.load(io.open(p, encoding="utf-8"))
r = d.get("response", {})
print("numFound:", r.get("numFound"), "start:", r.get("start"))
print("responseHeader:", json.dumps(d.get("responseHeader"), ensure_ascii=False))
for i, doc in enumerate(r.get("docs", [])):
    print("=" * 70)
    print("DOC", i)
    for k in sorted(doc.keys()):
        print("   %-24s %s" % (k, json.dumps(doc[k], ensure_ascii=False)))
