import json, re, collections
J = json.load(open('record/persons_joined.json', encoding='utf-8'))
S = json.load(open('record/sources.json', encoding='utf-8'))
IDMAP = json.load(open('record/idmap.json', encoding='utf-8'))
srcids = set(s['id'] for s in S)

links = set()
for p in J:
    for s in p.get('source_ids') or []:
        links.add((p['id'], s))
print("total (person,source_id) links in persons_joined:", len(links))

resolvable = set((a,b) for (a,b) in links if b in srcids)
unresolvable = links - resolvable
print("links whose source_id IS in sources.json:", len(resolvable))
print("links whose source_id is NOT in sources.json:", len(unresolvable))
pref = collections.Counter(b.split(':')[0] if ':' in b else '<no-prefix>' for (a,b) in unresolvable)
print("unresolvable source_id prefixes:", dict(pref))
print("sample unresolvable:", sorted(unresolvable)[:12])

# links from sources.json .people
links2 = set()
basis = collections.Counter()
for s in S:
    for pe in s.get('people') or []:
        pid = pe['id'] if isinstance(pe,dict) else pe
        links2.add((pid, s['id']))
        if isinstance(pe,dict): basis[pe.get('basis')] += 1
print()
print("links from sources.json .people:", len(links2), " basis:", dict(basis))
print("union of both directions:", len(links|links2))
print("intersection:", len(links & links2))
