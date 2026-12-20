# -*- coding: utf-8 -*-
import json
ev = json.load(open('record/events.json', encoding='utf-8'))
rows = ev if isinstance(ev,list) else ev.get('events', ev)
for e in rows:
    if e.get('id') in ('E0041','E0044'):
        print(json.dumps(e, ensure_ascii=False, indent=1))
print("=== events mentioning P0128/P0129/P0105/P0130/P0132 ===")
for e in rows:
    s = json.dumps(e, ensure_ascii=False)
    for t in ('P0128','P0129','P0105','P0130','P0132'):
        if t in s:
            print(t, e.get('id'), e.get('type'), e.get('date'), '|', (e.get('place') or '')[:60])
            break
