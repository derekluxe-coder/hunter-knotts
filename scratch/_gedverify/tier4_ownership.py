#!/usr/bin/env python3
"""For each tier-4 SEX, is the deciding quote an event ABOUT that person?"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
persons = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
events  = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))
rows    = {r["id"]: r for r in json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))}
P = {p["id"]: p for p in persons}
EV = {e.get("event_id"): e for e in events}

t4 = [pid for pid, r in rows.items() if r["tier"] == "4-register"]
for pid in sorted(t4, key=lambda x: rows[x]["gedline"]):
    r = rows[pid]
    dec = re.search(r"(E\d{4})", r["why"] or "").group(1)
    own = [e.get("event_id") for e in P[pid].get("events", [])]
    print("=" * 100)
    print("%s  line %s  1 SEX %s   %r" % (pid, r["gedline"], r["ged"], r["name"]))
    print("   deciding event : %s   (person_name=%r, person_id=%r, type=%s)"
          % (dec, EV[dec].get("person_name"), EV[dec].get("person_id"), EV[dec].get("type")))
    print("   OWNED by %s?   %s      (this person's own events: %s)"
          % (pid, "YES" if dec in own else ">>> NO — quote belongs to someone else <<<", own or "NONE"))
    print("   matched token  : %r  (surname)" % r.get("given_token"))
    print("   trigger        : %s" % r["why"])
