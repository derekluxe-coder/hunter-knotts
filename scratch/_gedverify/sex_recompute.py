#!/usr/bin/env python3
"""Independent recomputation of the SEX cascade, diffed against the .ged bytes."""
import json, re, sys, io, collections

ROOT = r"C:\users\derek\hunter-knotts"
GED = ROOT + r"\record\hunter-knotts.ged"
persons = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
events  = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))

# ---------------------------------------------------------------- parse .ged
lines = open(GED, encoding="utf-8").read().split("\n")
if lines and lines[-1] == "": lines.pop()
ged = {}            # xref -> {"sex":..., "sexline":n, "name":..., "line":n}
cur = None
for i, l in enumerate(lines, 1):
    m = re.fullmatch(r"0 @(P\d{4})@ INDI", l)
    if m:
        cur = m.group(1); ged[cur] = {"sex": None, "sexline": None, "name": None, "line": i}
        continue
    if l.startswith("0 "):
        cur = None; continue
    if cur:
        if l.startswith("1 SEX "):
            ged[cur]["sex"] = l[6:]; ged[cur]["sexline"] = i
        elif l.startswith("1 NAME "):
            ged[cur]["name"] = l[7:]

# ---------------------------------------------- reimplement build.py:306-339
def derive(p, trace):
    _sex = None
    if p.get("living"):
        trace["tier"] = "living"; return "U"
    if p["ahn"] and p["ahn"][0] > 1:
        _sex = "M" if p["ahn"][0] % 2 == 0 else "F"
        trace["tier"] = "1-parity"; trace["why"] = "ahn=%d" % p["ahn"][0]
    elif p["ahn"] == [1]:
        _sex = "M"; trace["tier"] = "1-parity"; trace["why"] = "ahn=1"
    if _sex is None:
        for _e in events:
            if _e.get("type") != "parentage": continue
            _pr = _e.get("parents") or []
            if len(_pr) == 2:
                if _pr[0] == p["name"]:
                    _sex = "M"; trace["tier"] = "2-parentage"
                    trace["why"] = "parents[0]==name in %s" % _e.get("event_id"); break
                if _pr[1] == p["name"]:
                    _sex = "F"; trace["tier"] = "2-parentage"
                    trace["why"] = "parents[1]==name in %s" % _e.get("event_id"); break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex = "F"; trace["tier"] = "3-nee"; trace["why"] = p["name"]
    if _sex is None:
        _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
        trace["given_token"] = _given
        for _e in events:
            _q = _e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
            m1 = re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I)
            if m1:
                _sex = "M"; trace["tier"] = "4-register"
                trace["why"] = "M-word %r in %s" % (m1.group(0), _e.get("event_id"))
                trace["seg"] = _seg; trace["ev"] = _e; break
            m2 = re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I)
            m3 = re.search(_given + r"in\b", _q)
            if m2 or m3:
                _sex = "F"; trace["tier"] = "4-register"
                trace["why"] = ("F-word %r in %s" % (m2.group(0), _e.get("event_id"))
                                if m2 else "regex %r matched %r in %s"
                                % (_given + "in\\b", m3.group(0), _e.get("event_id")))
                trace["seg"] = _seg if m2 else _q[max(0, m3.start()-70):m3.end()+40]
                trace["ev"] = _e; break
    if _sex is None: trace["tier"] = "none"
    return _sex

rows = []
for p in persons:
    t = {"id": p["id"], "name": p["name"], "ahn": p["ahn"], "tier": None, "why": None}
    t["mine"] = derive(p, t)
    t["ged"] = ged.get(p["id"], {}).get("sex")
    t["gedline"] = ged.get(p["id"], {}).get("sexline")
    t["gedname"] = ged.get(p["id"], {}).get("name")
    rows.append(t)

json.dump([{k: v for k, v in r.items() if k != "ev"} for r in rows],
          open(ROOT + r"\scratch\_gedverify\sex_rows.json", "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)

mismatch = [r for r in rows if r["mine"] != r["ged"]]
print("persons:", len(persons), " INDI in ged:", len(ged))
print("MISMATCHES recompute-vs-ged:", len(mismatch))
for r in mismatch:
    print("  ", r["id"], repr(r["name"]), "mine=", r["mine"], "ged=", r["ged"])
print()
c = collections.Counter(r["tier"] for r in rows)
for k, v in sorted(c.items()): print("tier %-12s %3d" % (k, v))
print()
print("SEX value tally in ged:", collections.Counter(v["sex"] for v in ged.values()))
print("no SEX line at all:", sum(1 for v in ged.values() if v["sex"] is None))
