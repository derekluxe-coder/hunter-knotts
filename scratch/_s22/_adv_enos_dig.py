import json, io, os, re

def load(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except Exception as e:
        return {"__err": str(e)}

def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            for r in walk(v, path + "/" + str(k)):
                yield r
    elif isinstance(o, list):
        for i, v in enumerate(o):
            for r in walk(v, path + "[%d]" % i):
                yield r
    else:
        yield path, o

targets = ["Hutson", "HUTSON", "Jones Cemetery", "1906-03-16", "16 Mar 1906", "36th"]
for fn in ["events.json", "readings.json", "identities.json", "sources.json",
           "negatives.json", "queue_ledger.json", "review_queue.json",
           "conflicts.json", "verification_ledger.json", "prose.json"]:
    p = os.path.join("record", fn)
    if not os.path.exists(p):
        continue
    d = load(p)
    s = json.dumps(d, ensure_ascii=False)
    print("#" * 72)
    print(fn, "len", len(s))
    for t in targets:
        print("   %-16s count=%d" % (t, s.count(t)))
