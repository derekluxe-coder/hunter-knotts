# -*- coding: utf-8 -*-
import io, sys
sys.stdout.reconfigure(encoding='utf-8')
ged = io.open('record/hunter-knotts.ged', encoding='utf-8-sig').read().split('\n')
sex={}; cur=None
for l in ged:
    if l.startswith('0 @') and l.endswith('INDI'): cur=l.split('@')[1]
    elif l.startswith('1 SEX ') and cur: sex[cur]=l[6:].strip()
bad=[]; curf=None
for i,l in enumerate(ged):
    if l.startswith('0 @') and l.endswith('FAM'): curf=l.split('@')[1]
    elif l.startswith('1 HUSB @') and sex.get(l.split('@')[1],'M')!='M': bad.append((i+1,curf,l,'HUSB not M'))
    elif l.startswith('1 WIFE @') and sex.get(l.split('@')[1],'F')!='F': bad.append((i+1,curf,l,'WIFE not F'))
print("FAM role vs SEX contradictions (the importer-breaking class):", len(bad))
for b in bad: print("  ", b)
print("P0130 in any FAM:", any('P0130' in l for l in ged if l.startswith('1 ')))
