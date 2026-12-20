import json, collections
J = json.load(open('record/persons_joined.json', encoding='utf-8'))
P = json.load(open('record/persons.json', encoding='utf-8'))
S = json.load(open('record/sources.json', encoding='utf-8'))
def lst(x):
    if isinstance(x,dict):
        return x.get('persons') or x.get('people') or list(x.values())
    return x
J = lst(J); P = lst(P); S = lst(S)
print("persons_joined:",len(J),"persons:",len(P),"sources:",len(S))
print("joined[0] keys:", sorted(J[0].keys()))
print("sources[0] keys:", sorted(S[0].keys()))

links = set()
for p in J:
    pid = p.get('id') or p.get('person_id')
    for s in (p.get('source_ids') or []):
        links.add((pid, s))
print("links from persons_joined.source_ids:", len(links))

links2 = set()
for s in S:
    sid = s.get('id') or s.get('source_id')
    for pid in (s.get('people') or s.get('persons') or []):
        links2.add((pid, sid))
print("links from sources.people:", len(links2))
print("union:", len(links|links2))

sourced_true = [p for p in J if p.get('sourced') is True]
print("persons_joined sourced=true:", len(sourced_true))
print("sourced=true WITH source_ids:", len([p for p in sourced_true if p.get('source_ids')]))
