import json, re, collections
P=json.load(open('record/persons.json',encoding='utf-8'))
PJ=json.load(open('record/persons_joined.json',encoding='utf-8'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')

# --- GED tag facts
print("QUAY lines:", sum(1 for l in G if re.match(r'^\d+ QUAY\b', l)))
print("NOTE tag lines:", sum(1 for l in G if re.match(r'^\d+ NOTE\b', l)))
print("lines containing string 'NOTE':", sum(1 for l in G if 'NOTE' in l))
print("INDI:", sum(1 for l in G if re.match(r'^0 @\w+@ INDI$', l)))

# --- person-level grades in persons.json
c=collections.Counter(p.get('confidence') for p in P)
print("\npersons.json confidence tally:", dict(c))
print("graded (non-None):", sum(v for k,v in c.items() if k is not None))
nonconf={k:v for k,v in c.items() if k not in (None,'CONFIRMED')}
print("non-CONFIRMED grades:", nonconf, "sum=", sum(nonconf.values()))

# ids present as INDI in the ged
indi_ids=set(re.findall(r'^0 @(\w+)@ INDI$', "\n".join(G), re.M))
print("\nINDI xrefs:", len(indi_ids))
# map persons.json id -> emitted id?  persons.json ids look like I....; ged uses P00xx
print("sample ged indi ids:", sorted(indi_ids)[:5])
print("sample persons.json ids:", [p['id'] for p in P[:5]])
print("sample persons_joined ids:", [p['id'] for p in PJ[:5]])
