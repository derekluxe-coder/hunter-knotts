import json, io, os
R = r"C:/users/derek/hunter-knotts/record"
def L(n):
    return json.load(io.open(os.path.join(R, n), encoding="utf-8"))

# 1. media/382 source row: is "Alexandria" anywhere in it?
src = L("sources.json")
row = [s for s in src if "382_1917" in str(s.get("image", ""))]
print("382 rows:", len(row))
if row:
    blob = json.dumps(row[0])
    print("  'lexandria' in the 382 row:", "lexandria" in blob)
    print("  people:", row[0].get("people"))

# 2. C067 keys + status
cf = L("conflicts.json")
c = [x for x in cf if x.get("conflict_id") == "C067"]
print("C067 keys:", sorted(c[0].keys()) if c else None)
if c:
    print("  ahn key:", {k: v for k, v in c[0].items() if "ahn" in k})
    print("  severity:", c[0].get("severity"))
_closed = ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED", "LEGACY")
op = [x for x in cf if str(x.get("conflict_id") or "").startswith("C")
      and not any(w in str(x.get("status") or "").upper() for w in _closed)]
print("  open by publish.py's filter:", len(op), "| C067 in it:",
      any(x.get("conflict_id") == "C067" for x in op))
print("  conflicts keyed person_ahn:", sum(1 for x in cf if "person_ahn" in x),
      "| subject_ahn:", sum(1 for x in cf if "subject_ahn" in x))

# 3. events whose reading_id does not resolve
rd = {str(r.get("reading_id")) for r in L("readings.json")}
ev = L("events.json")
bad = [(e.get("event_id"), e.get("reading_id")) for e in ev
       if e.get("reading_id") and str(e["reading_id"]) not in rd]
print("events:", len(ev), "| readings:", len(rd), "| dangling reading_id:", bad)

# 4. persons 98/99
pp = L("persons.json")
for p in pp:
    if p.get("ahn") in (48, 49, 98, 99):
        print("  ahn", p.get("ahn"), "|", str(p.get("name"))[:34], "| confidence:",
              p.get("confidence"))
