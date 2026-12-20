#!/usr/bin/env python3
"""Ownership map (how build.py itself joins events to persons), the E0077
straddle claim, and order-sensitivity of the M-before-F test."""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
R = r"C:\users\derek\hunter-knotts\record"
persons = json.load(open(R + r"\persons_joined.json", encoding="utf-8"))
events  = json.load(open(R + r"\events.json", encoding="utf-8"))

print("== how persons_joined links events (keys on a person record) ==")
p0 = [p for p in persons if p["id"] == "P0130"][0]
print(sorted(p0.keys()))
print("P0130 events field:", json.dumps(p0.get("events"), ensure_ascii=False)[:300])

def own(pid):
    p = [x for x in persons if x["id"] == pid][0]
    ids = []
    for e in p.get("events") or []:
        ids.append(e["event_id"] if isinstance(e, dict) else e)
    return ids

for pid in ("P0164","P0128","P0129","P0105","P0130","P0131","P0132","P0134","P0137","P0158"):
    print(f"  {pid} own events: {own(pid)}")

print("\n== E0077 straddle: does ANY emitted line come from E0077 with token 'Brunner'? ==")
order = [e["event_id"] for e in events]
q77 = [e for e in events if e["event_id"] == "E0077"][0]["quote"]
g = "Br\u00fcnner"
seg = q77[max(0, q77.find(g) - 70): q77.find(g) + 40]
print("  hypothetical window:", repr(seg))
print("  M-word present:", bool(re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", seg, re.I)),
      " F-word present:", bool(re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", seg, re.I)))
earlier = [e["event_id"] for e in events[:order.index("E0077")] if g in (e.get("quote") or "")]
print("  events containing 'Brunner' BEFORE E0077:", earlier)
print("  -> E0077 can only decide a 'Brunner' person if every earlier one abstains.")

print("\n== does 'Brunnerin' appear anywhere before E0070 (would have fired F for P0130)? ==")
inh = [(i, e["event_id"]) for i, e in enumerate(events) if "Br\u00fcnnerin" in (e.get("quote") or "")]
print("  events whose quote contains 'Brunnerin':", inh, " | index(E0070)=", order.index("E0070"))

print("\n== M-before-F: how many of the 10 emitted windows contain BOTH an M-word and an F-word? ==")
tiers = json.load(open(r"C:\users\derek\hunter-knotts\scratch\_gedverify\tiers.json", encoding="utf-8"))
both = 0
for t in tiers:
    if t["tier"] != "4-latin": continue
    s = t["seg"]
    m = bool(re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", s, re.I))
    f = bool(re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", s, re.I))
    if m and f: both += 1
    print(f"  {t['id']:6} emitted {t['sex']}  M-word={m} F-word={f}")
print("  windows holding both:", both)

print("\n== artifact-level provenance: does the .ged cite anything under a SEX line? ==")
ged = open(R + r"\hunter-knotts.ged", encoding="utf-8").read().split("\n")
sub = 0
for i, ln in enumerate(ged):
    if ln.startswith("1 SEX"):
        nxt = ged[i+1] if i + 1 < len(ged) else ""
        if nxt.startswith("2 "): sub += 1
print("  SEX lines with ANY level-2 subordinate (SOUR/NOTE/etc):", sub, "of",
      sum(1 for l in ged if l.startswith("1 SEX")))

print("\n== how many of the 10 emitted tier-4 values are WRONG? ==")
print("  P0130 'Anna Brunner' -> SEX M at .ged line",
      next(i for i, l in enumerate(ged, 1) if l == "1 SEX M" and ged[i-3] == "0 @P0130@ INDI"))
