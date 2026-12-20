# READ-ONLY probe: replicate generate.py tier() verbatim (lines 81-127) against
# the CURRENT out/persons_joined.json + record/events.json. Writes nothing.
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

persons = json.load(open("out/persons_joined.json", encoding="utf-8"))
events = json.load(open("record/events.json", encoding="utf-8"))
UPGRADED = []


def events_for(p):
    return [e for e in events
            if not e.get("subject_is_not_a_person")
            and (e.get("person_id") == p["id"]
                 or (e.get("person_ahn") is not None and e.get("person_ahn") in p["ahn"]))]


def tier(p, trace=False):
    ORDER = {"u": 0, "p": 1, "c": 2}
    was = (p.get("page") or {}).get("t")
    if was in ("f", "l", "e"):
        if trace: print("   -> EARLY RETURN on page.t lock:", repr(was))
        return was
    if p.get("living"):
        return "l"
    g = {str(e.get("confidence") or "") for e in events_for(p)}
    if trace: print("   direct-event grades:", sorted(g), " (n events_for =", len(events_for(p)), ")")
    for e in events:
        if e.get("type") != "parentage":
            continue
        for nm in (e.get("parents") or []):
            toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]
            if toks and all(t in p["name"] for t in toks[:2]):
                if trace: print("   parentage MATCH on parent name", repr(nm), "toks[:2]=", toks[:2],
                                "conf=", repr(e.get("confidence")), "child ahn=", e.get("person_ahn"))
                g.add(str(e.get("confidence") or ""))
    if any(x.startswith("CONFIRMED") for x in g):
        found = "c"
    elif any(x.startswith("PROBABLE") for x in g):
        found = "p"
    else:
        found = "u"
    prior = was if was in ORDER else "u"
    if trace: print("   grades=", sorted(g), "found=", found, "prior=", prior, "(page.t was", repr(was), ")")
    if ORDER[found] > ORDER[prior]:
        UPGRADED.append((p["ahn"][0] if p["ahn"] else "-", p["name"], prior, found))
        return found
    return prior


want = {165, 330, 331, 662, 663, 166, 83}
for p in persons:
    a = p.get("ahn") or []
    if set(a) & want:
        print("ahn", a, p["id"], repr(p["name"]), "page.t=", repr((p.get("page") or {}).get("t")))
        t = tier(p, trace=True)
        print("   COMPUTED TIER =", repr(t))
        print()

print("UPGRADED (these two runs only):", UPGRADED)

# full-chart tier census
from collections import Counter
UPGRADED.clear()
cnt = Counter()
for p in persons:
    if p.get("ahn"):
        cnt[tier(p)] += 1
print("tier census over", sum(cnt.values()), "charted persons:", dict(cnt))
print("total upgrades this run:", len(UPGRADED))
for u in UPGRADED[:20]:
    print("   ", u)
