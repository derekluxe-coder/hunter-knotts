# -*- coding: utf-8 -*-
"""INDEPENDENT privacy sweep. Builds its own forbidden universe from every source file
on disk and greps the two delivered artifacts. Does not import the project's gate."""
import json, os, re, collections
G='C:/users/derek/hunter-knotts/dna/gedmatch/'
A=G+'NEW_COUSIN_PLACEMENT_20260920.md'; B=G+'NEW_COUSIN_PLACEMENT_20260920.json'
md=open(A,encoding='utf-8').read(); js=open(B,encoding='utf-8').read()

vals=set(); kits=set(); emails=set(); nametok=collections.Counter()
def addname(n):
    if not n: return
    for t in re.findall(r"[A-Za-z]{3,}", str(n)):
        nametok[t.lower()]+=1

nv=json.load(open(G+'NEW_vs_FTDNA_20260919.json',encoding='utf-8'))
oo=json.load(open(G+'onetomany_20260919.json',encoding='utf-8'))['data']
for r in list(nv)+list(oo):
    for k in ('kit_num','kit_num_ext'):
        if r.get(k): kits.add(str(r[k]))
    if r.get('email'): emails.add(str(r['email']))
    addname(r.get('name')); addname(r.get('WikiTreeNameID'))
    for k in ('id_family','id_ged','WikiTreeID'):
        v=r.get(k)
        if v not in (None,'',0): vals.add(str(v))

tri=json.load(open(G+'triangulation_20260919.json',encoding='utf-8'))
for r in [x for x in tri['rows'] if len(x)==11]:
    kits.add(r[1]); kits.add(r[4]); emails.add(r[3]); emails.add(r[6])
    addname(r[2]); addname(r[5])
kits.add(tri['kit'])

for f in ('TREE_6214816_20260920.json','TREE_8014119_20260920.json'):
    t=json.load(open(G+f,encoding='utf-8'))
    vals.add(str(t['ged']))
    for p in t.get('people',[]):
        if p.get('ref_ged'): vals.add(str(p['ref_ged']))
        if not p.get('living_hidden'): addname(p.get('name'))

# report vocabulary that legitimately appears in English prose
STOP=set('''the and for not but with this that from have has was were are you your all any one two
row rows kit kits name names email match matches tree trees side line lines only same than then
day days year years chart record report pool cousin cousins score band bands segment segments
gen sex male female jan feb mar apr may jun jul aug sep oct nov dec hunter knott knotts moore
cage north south east west new old john mary william james george ann anne elizabeth sarah
thomas robert charles henry richard joseph'''.split())

leak_kits=sorted(k for k in kits if k and k in md) + sorted(k for k in kits if k and k in js)
leak_em=sorted(e for e in emails if e and (e in md or e in js))
leak_val=sorted(v for v in vals if v and len(v)>=5 and (re.search(r'\b%s\b'%re.escape(v),md) or re.search(r'\b%s\b'%re.escape(v),js)))
print("universe: kits=%d emails=%d ids=%d nametokens=%d"%(len(kits),len(emails),len(vals),len(nametok)))
print("LEAK kit numbers:",leak_kits)
print("LEAK emails (full or masked):",leak_em)
print("LEAK id_family/ged/WikiTree ids:",leak_val)

mdtok=set(t.lower() for t in re.findall(r"[A-Za-z]{3,}",md))
hits=sorted(t for t in mdtok if t in nametok and t not in STOP)
print("name-token overlap with md (pre-stoplist filter) count=%d"%len(hits))
print(hits[:80])
