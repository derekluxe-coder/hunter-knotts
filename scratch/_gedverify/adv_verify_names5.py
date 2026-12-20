# Adversarial re-verification of finding "names #5" -- run from repo root.
import json, io, re
from ged4py import GedcomReader
g = io.open('record/hunter-knotts.ged', encoding='utf-8').read()
print('[1] suffix-in-surname-slot NAME lines:')
for m in re.finditer(r'^1 NAME .*/(Jr\.?|Sr\.?|II|III|IV)/$', g, re.M):
    print('   ', repr(m.group(0)))
print('[2] NSFX tags in file:', len(re.findall(r'NSFX', g)))
print('[3] what a real importer (ged4py) stores:')
with GedcomReader('record/hunter-knotts.ged') as r:
    for rec in r.records0('INDI'):
        if rec.xref_id in {'@P0010@','@P0060@','@P0077@','@P0035@'}:
            print(f'    {rec.xref_id} surname={rec.name.surname!r} given={rec.name.given!r} display={rec.name.format()!r}')
print('[4] lineage pointers still traverse (the "lineage-breaking" claim):')
with GedcomReader('record/hunter-knotts.ged') as r:
    d={x.xref_id:x for x in r.records0('INDI')}
    c=d['@P0035@']
    while c is not None:
        print('    ', c.xref_id, c.name.format())
        c=c.father
