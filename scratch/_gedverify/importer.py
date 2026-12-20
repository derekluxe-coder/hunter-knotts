import json
from ged4py.date import DateValue

for s in ("/1776", "BEF 1776", "1776", "1776/77"):
    dv = DateValue.parse(s)
    try:
        key = dv.key()
    except Exception as e:
        key = f"<{type(e).__name__}: {e}>"
    print(f"{s!r:12} -> {type(dv).__name__:22} repr={dv!r}  sortkey={key}")

# what a consumer actually shows / sorts P0151 by
from ged4py.parser import GedcomReader
with GedcomReader("record/hunter-knotts.ged") as g:
    for rec in g.records0("INDI"):
        if rec.xref_id in ("@P0151@", "@P0152@"):
            d = rec.sub_tag("DEAT/DATE")
            print(rec.xref_id, rec.name.format(), "| DEAT DATE value =", repr(d.value if d else None))

# what events.json really keys on
E = json.load(open('record/events.json', encoding='utf-8'))
E = E if isinstance(E, list) else E.get('events', [])
print("events.json rows:", len(E), "| keys of row 0:", sorted(E[0].keys()) if E else None)
hits = [e for e in E if '1776' in json.dumps(e, ensure_ascii=False) and 'BRUENNER' in json.dumps(e, ensure_ascii=False).upper()]
for e in hits[:3]:
    print(json.dumps(e, ensure_ascii=False)[:700])
