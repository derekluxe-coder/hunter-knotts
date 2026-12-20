# -*- coding: utf-8 -*-
import json, re, sys
P = json.load(open('record/persons_joined.json', encoding='utf-8'))
E = json.load(open('record/events.json', encoding='utf-8'))
print("persons(joined)=%d events=%d" % (len(P), len(E)))

META = set(".^$*+?{}[]()|" + chr(92))
tier_of = {}
t4_meta = []
for p in P:
    _sex = None; tier = None
    if p.get("living"):
        tier_of[p["id"]] = ("living", None); continue
    if p["ahn"] and p["ahn"][0] > 1:
        _sex = "M" if p["ahn"][0] % 2 == 0 else "F"; tier = "1-parity"
    elif p["ahn"] == [1]:
        _sex = "M"; tier = "1-parity"
    if _sex is None:
        for _e in E:
            if _e.get("type") != "parentage": continue
            _pr = _e.get("parents") or []
            if len(_pr) == 2:
                if _pr[0] == p["name"]: _sex = "M"; tier = "2-parentage"; break
                if _pr[1] == p["name"]: _sex = "F"; tier = "2-parentage"; break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex = "F"; tier = "3-nee"
    if _sex is None:
        tier = "4-latin"
        _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
        guard_passed = []
        for _e in E:
            _q = _e.get("quote") or ""
            if _given and _given not in _q:
                continue
            guard_passed.append(_e.get("id"))
            _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I):
                _sex = "M"; break
            first_f = re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I)
            if first_f:
                _sex = "F"; break
            try:
                if re.search(_given + r"in\b", _q):
                    _sex = "F"; break
            except re.error as ex:
                print("  !! re.error  %s %r  pattern=%r  quote=%s : %s" %
                      (p["id"], p["name"], _given + r"in\b", _e.get("id"), ex))
                raise SystemExit("CRASH REPRODUCED IN REAL DATA")
        if any(c in _given for c in META):
            t4_meta.append((p["id"], p["name"], _given, guard_passed))
    tier_of[p["id"]] = (tier, _sex)

print("\n-- tier-4 people whose _given holds a regex metachar (guard-aware) --")
for r in t4_meta:
    print("   ", r)
if not t4_meta:
    print("    NONE -- no metachar pattern is ever constructed from the real data")

print("\n-- the 7 names the finding names --")
for pid in ("P0175", "P0176", "P0044", "P0045", "P0193", "P0196", "P0010"):
    p = next((x for x in P if x["id"] == pid), None)
    if p is None:
        print("   %s NOT PRESENT in persons_joined.json" % pid); continue
    g = p["name"].split(",")[0].split()[-1] if p["name"] else ""
    print("   %s %-32r ahn=%-9s tier=%-11s sex=%-4s _given=%r meta=%s" %
          (pid, p["name"], p["ahn"], tier_of[pid][0], tier_of[pid][1], g,
           any(c in g for c in META)))

print("\n-- how many of the 167 reach tier 4 at all --")
from collections import Counter
print(Counter(t for t, s in tier_of.values()))
