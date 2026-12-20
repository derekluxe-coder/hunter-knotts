import json,re
P=json.load(open('record/persons.json',encoding='utf-8'))
# Is the person-level grade credible? Test build.py's claim: regex grabbed first grade word from prose.
for p in P:
    g=p.get('confidence')
    if g is None: continue
    blob=" ".join(p.get('notes') or []) + " " + (p.get('life_string') or "")
    m=re.search(r'\b(CONFIRMED|PROBABLE|CANDIDATE|UNVERIFIED|HYPOTHESIS|LEAD)\b', blob)
    first = m.group(1) if m else None
    p['_first']=first
match=sum(1 for p in P if p.get('confidence') and p['_first']==p['confidence'])
graded=sum(1 for p in P if p.get('confidence'))
print("graded persons:", graded, " whose grade == first grade-word in their prose:", match)
# spot the self-evidently wrong ones
for p in P:
    if (p.get('ahn') or [])[:1] in ([1],[2],[3]):
        print(" ahn",p['ahn'],repr(p['name'])[:40],"grade=",p.get('confidence'),"firstword=",p.get('_first'))
