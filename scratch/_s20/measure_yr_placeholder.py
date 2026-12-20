"""How many cards would a digit-free page.yr hide a real date behind?

generate.py life_span() opens with:

    was = (p.get("page") or {}).get("yr")
    if was and (any(c.isdigit() for c in was) or was.strip()):
        return was

The second test is `or was.strip()`, so ANY non-empty string wins - including
the placeholder "? - ?". That placeholder therefore beats a birth or death year
derived from a registered event, which is rule 15(a)'s exact failure: a card
saying nothing is known with a document sitting beneath it.

This measures, before anything is changed: how many people carry a page.yr with
no digit in it, and how many of those now have a dated birth or death event.
"""
import json
import re
import subprocess
import sys

persons = json.loads(open("record/persons.json", encoding="utf-8").read())
events = json.loads(open("record/events.json", encoding="utf-8").read())

dated = {}
for e in events:
    ahn = e.get("person_ahn")
    if ahn is None:
        continue
    kind = e.get("type")
    if kind not in ("birth", "death"):
        continue
    m = re.match(r"(\d{4})", str(e.get("date") or ""))
    if m:
        dated.setdefault(ahn, {}).setdefault(kind, m.group(1))

no_digit = []
for p in persons:
    yr = ((p.get("page") or {}).get("yr") or "")
    if yr.strip() and not any(c.isdigit() for c in yr):
        ahn = p.get("ahn")
        key = ahn[0] if isinstance(ahn, list) and ahn else ahn
        no_digit.append((key, p.get("name"), yr, dated.get(key)))

print("people whose page.yr has NO digit in it: %d" % len(no_digit))
hidden = [r for r in no_digit if r[3]]
print("of those, people who NOW have a dated birth or death event: %d" % len(hidden))
print()
for ahn, name, yr, d in no_digit:
    flag = "  <-- WOULD HIDE %s" % d if d else ""
    print("   ahn %-6s %-34s page.yr=%r%s" % (ahn, str(name)[:34], yr, flag))
