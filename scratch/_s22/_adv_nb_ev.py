import json
ev = json.load(open("record/events.json", encoding="utf-8"))
rows = ev if isinstance(ev, list) else ev.get("events", [])
print("total events:", len(rows))
for e in rows:
    s = json.dumps(e)
    if '"person_ahn": 42' in s or "P0042" in s or ("Moore" in s and "1875" in s):
        print("--", e.get("event_id"), e.get("type"), e.get("person_ahn"),
              e.get("person_name"), "|date:", e.get("date"),
              "|conf:", e.get("confidence"))
        print("   quote:", str(e.get("quote"))[:300])
print()
print("=== any event dated 1875 anywhere ===")
for e in rows:
    d = str(e.get("date") or "")
    if d.startswith("1875"):
        print("  ", e.get("event_id"), e.get("type"), e.get("person_name"), d)
