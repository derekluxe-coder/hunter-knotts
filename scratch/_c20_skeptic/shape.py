import json, re, collections
p=r'C:\users\derek\hunter-knotts\dna\ftdna\matches_20260904.json'
d=json.load(open(p,encoding='utf-8'))
def mask(s):
    return re.sub(r'[a-z]','a',re.sub(r'[A-Z]','A',re.sub(r'\d','#',str(s))))
print("top-level 'kit' value SHAPE (masked, not the value):", mask(d.get('kit')))
rows=d['matches']
print("rows:",len(rows))
keys=collections.Counter()
for r in rows: keys.update(r.keys())
print("row keys:", sorted(keys))
for f in ('eKit','email','profileUrl','matchResultId','ownerResultId','kitNumber','testId'):
    vals=[r.get(f) for r in rows if r.get(f)]
    print(f, "-> nonempty on", len(vals), "rows; top masked shapes:", collections.Counter(mask(v)[:48] for v in vals[:500]).most_common(2))
