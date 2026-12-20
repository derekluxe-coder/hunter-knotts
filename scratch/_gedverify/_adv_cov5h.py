import json, collections
J = json.load(open('record/persons_joined.json', encoding='utf-8'))
# how many per-fact source lists exist vs person-level source_ids
tot_fact_src=0; facts=0
for p in J:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f:
            facts+=1
            tot_fact_src += len(f.get('sources') or [])
print("emitted-able facts (birth/death/burial present):", facts)
print("sum of fct['sources'] across them:", tot_fact_src)
print("sum of person-level source_ids:", sum(len(p.get('source_ids') or []) for p in J))
# sample a person where the two disagree
for p in J:
    b=p.get('birth') or {}
    if p.get('source_ids') and len(p['source_ids'])>3:
        print()
        print("example", p['id'], p['name'][:40])
        print("  person source_ids:", len(p['source_ids']))
        for k in ('birth','death','burial'):
            f=p.get(k)
            if f: print(f"  {k}.sources:", f.get('sources'))
        break
