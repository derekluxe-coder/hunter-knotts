import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = r"C:\users\derek\hunter-knotts\record"
pj = json.load(open(R+r"\persons_joined.json", encoding="utf-8"))
allev = json.load(open(R+r"\events.json", encoding="utf-8"))
byid = {p.get("id"): p for p in pj}

print("DECISIVE TEST: force each of the 7 into tier 4 and run build.py lines 327-337 VERBATIM,")
print("against ALL 340 event quotes (a superset of what any one person would ever see).")
print()
for pid in ("P0010","P0044","P0045","P0175","P0176","P0193","P0196"):
    p = byid[pid]; events = allev; _sex = None
    try:
        # ---- verbatim build.py 327-337 ----
        _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
        for _e in events:
            _q = _e.get("quote") or ""
            if _given and _given not in _q:
                continue
            _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I):
                _sex = "M"; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) \
               or re.search(_given + r"in\b", _q):
                _sex = "F"; break
        # -----------------------------------
        print("   %-6s %-32r -> tier4 completed, _sex=%s   NO EXCEPTION"%(pid,p["name"],_sex))
    except re.error as x:
        print("   %-6s %-32r -> *** re.error: %s ***"%(pid,p["name"],x))
