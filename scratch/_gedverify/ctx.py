import json, re
E = json.load(open('record/events.json', encoding='utf-8'))
E = E if isinstance(E, list) else E.get('events', [])
for e in E:
    if e.get('id') in ('E0105', 'E0106'):
        print(json.dumps(e, ensure_ascii=False, indent=1))
print("=== NOTE lines in the ged:",
      sum(1 for l in open('record/hunter-knotts.ged', encoding='utf-8') if re.match(r'^\d+ NOTE', l)))
txt = open('record/hunter-knotts.ged', encoding='utf-8').read()
print("=== any BEF/AFT token anywhere:", re.findall(r'\b(?:BEF|AFT)\b', txt)[:5])
