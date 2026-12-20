# -*- coding: utf-8 -*-
import sys, json, io, collections
GED = sys.argv[1]
raw = open(GED, encoding='utf-8-sig').read().split('\n')

# independent parse
recs = {}  # xref -> list of (level, tag, val)
cur = None
for i, line in enumerate(raw, 1):
    if not line.strip(): continue
    p = line.split(' ')
    lvl = p[0]
    if lvl == '0' and len(p) >= 3 and p[1].startswith('@'):
        cur = p[1]
        recs[cur] = {'type': p[2], 'lines': [], 'start': i}
        continue
    if lvl == '0':
        cur = None
        continue
    if cur:
        tag = p[1]
        val = ' '.join(p[2:])
        recs[cur]['lines'].append((int(lvl), tag, val, i))

indi = {k: v for k, v in recs.items() if v['type'] == 'INDI'}
fam  = {k: v for k, v in recs.items() if v['type'] == 'FAM'}
print("INDI=%d FAM=%d" % (len(indi), len(fam)))

# build spouse/child graph from FAM records
spouse_of = collections.defaultdict(set)
child_of  = collections.defaultdict(set)
for f, v in fam.items():
    h = [x[2] for x in v['lines'] if x[0]==1 and x[1]=='HUSB']
    w = [x[2] for x in v['lines'] if x[0]==1 and x[1]=='WIFE']
    c = [x[2] for x in v['lines'] if x[0]==1 and x[1]=='CHIL']
    for a in h+w: spouse_of[a].add(f)
    for a in c: child_of[a].add(f)

TARGETS = ['@P0128@','@P0129@','@P0105@','@P0130@','@P0132@']
for t in TARGETS:
    if t not in indi:
        print(t, "NOT PRESENT IN FILE"); continue
    v = indi[t]
    nm  = [x[2] for x in v['lines'] if x[1]=='NAME']
    sx  = [x[2] for x in v['lines'] if x[1]=='SEX']
    fams= [x[2] for x in v['lines'] if x[1]=='FAMS']
    famc= [x[2] for x in v['lines'] if x[1]=='FAMC']
    tags= [x[1] for x in v['lines'] if x[0]==1]
    print("%s start_line=%d NAME=%r SEX=%r FAMS=%r FAMC=%r lvl1_tags=%r spouse_fams=%r child_fams=%r ISOLATED=%s"
          % (t, v['start'], nm, sx, fams, famc, tags,
             sorted(spouse_of[t]), sorted(child_of[t]),
             (not fams and not famc and not spouse_of[t] and not child_of[t])))
