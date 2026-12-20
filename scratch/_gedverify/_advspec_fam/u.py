import json
E=json.load(open('C:/users/derek/hunter-knotts/record/events.json',encoding='utf-8'))
p={s for e in E if e.get('type')=='parentage' for s in (e.get('source_ids') or [])}
m={s for e in E if e.get('type')=='marriage' for s in (e.get('source_ids') or [])}
print('parentage docs',len(p),'marriage docs',len(m),'UNION',len(p|m),'overlap',len(p&m))
print('finding says "86 distinct documents" ; true union =',len(p|m))
