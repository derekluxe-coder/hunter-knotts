#!/usr/bin/env python3
"""Adversarial replication of build.py lines 306-339 (the SEX ladder).
READ-ONLY. Replays the exact tier logic and records WHICH tier fired and
which event supplied the quote."""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

R = r"C:\users\derek\hunter-knotts\record"
persons = json.load(open(R + r"\persons_joined.json", encoding="utf-8"))
events  = json.load(open(R + r"\events.json", encoding="utf-8"))

rows = []
for p in persons:
    if p.get("living"):
        rows.append((p["id"], p["name"], "LIVING", "U", None, None)); continue
    _sex, tier, ev, seg = None, None, None, None
    if p["ahn"] and p["ahn"][0] > 1:
        _sex = "M" if p["ahn"][0] % 2 == 0 else "F"; tier = "1-parity"
    elif p["ahn"] == [1]:
        _sex = "M"; tier = "1-parity"
    if _sex is None:
        for _e in events:
            if _e.get("type") != "parentage": continue
            _pr = _e.get("parents") or []
            if len(_pr) == 2:
                if _pr[0] == p["name"]: _sex = "M"; tier = "2-parentage"; ev = _e["event_id"]; break
                if _pr[1] == p["name"]: _sex = "F"; tier = "2-parentage"; ev = _e["event_id"]; break
    if _sex is None and ("n\u00e9e" in p["name"] or "nee " in p["name"]):
        _sex = "F"; tier = "3-nee"
    if _sex is None:
        _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
        reached = True
        for _e in events:
            _q = _e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I):
                _sex = "M"; tier = "4-latin"; ev = _e["event_id"]; seg = _seg; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) \
               or re.search(_given + r"in\b", _q):
                _sex = "F"; tier = "4-latin"; ev = _e["event_id"]; seg = _seg; break
        if _sex is None: tier = "4-reached-abstained"
    rows.append((p["id"], p["name"], tier, _sex, ev, seg))

json.dump([{"id": r[0], "name": r[1], "tier": r[2], "sex": r[3], "event": r[4], "seg": r[5]}
           for r in rows], open(r"C:\users\derek\hunter-knotts\scratch\_gedverify\tiers.json", "w",
           encoding="utf-8"), ensure_ascii=False, indent=1)

from collections import Counter
print("tier tally:", Counter(r[2] for r in rows))
t4 = [r for r in rows if r[2] == "4-latin"]
print("\nTIER-4 SEX LINES EMITTED:", len(t4))

# claim A: is _given always the surname (== the token ged_name wraps in slashes)?
surname_hits = 0; multi = 0
for p in persons:
    n = p["name"]
    g = n.split(",")[0].split()[-1] if n else ""
    surn = n.split()[-1] if len(n.split()) > 1 else n
    if len(n.split(",")[0].split()) > 1: multi += 1
    if g == surn: surname_hits += 1
print("persons whose _given == GEDCOM SURN token:", surname_hits, "/", len(persons),
      " (multi-token before comma:", multi, ")")

# event ownership
ev_by_id = {e["event_id"]: e for e in events}
print("\n%-6s %-34s %-3s %-7s %s" % ("PID", "NAME", "SEX", "EVENT", "EVENT person_name / own?"))
for r in t4:
    e = ev_by_id.get(r[4], {})
    own = [x["event_id"] for x in events
           if x.get("person_name") == r[1] or x.get("person_ahn") in (r[0],)]
    print("%-6s %-34s %-3s %-7s %-38s OWN=%s" %
          (r[0], r[1][:34], r[3], r[4], str(e.get("person_name"))[:38],
           "YES" if e.get("person_name") == r[1] else "no"))
