from ged4py import GedcomReader
targets={'@P0010@','@P0060@','@P0077@','@P0035@','@P0020@','@P0040@'}
surnames={}
with GedcomReader('record/hunter-knotts.ged') as r:
    for rec in r.records0('INDI'):
        n=rec.name
        if rec.xref_id in targets:
            print(f'{rec.xref_id:9} surname={n.surname!r:12} given={n.given!r}  maiden={n.maiden!r} format={n.format!r}')
        surnames.setdefault(n.surname,[]).append(rec.xref_id)
print()
print('Murphy/Murphey-ish surname buckets as the importer sees them:')
for s,v in surnames.items():
    if s and ('Murph' in s or s.strip().rstrip('.') in ('Jr','Sr')):
        print(f'   surname={s!r:10} -> {v}')
print()
print('Mehling bucket:', surnames.get('Mehling'))
