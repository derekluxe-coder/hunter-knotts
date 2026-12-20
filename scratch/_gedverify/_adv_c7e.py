import json,re
GED='scratch/_gedverify/audited.ged'
L=open(GED,encoding='utf-8').read().split('\n')
S=json.load(open('record/sources.json',encoding='utf-8'))
by={s['id']:s for s in S}
files=[l[7:] for l in L if l.startswith('2 FILE ')]
ptr={f'@S{i+1}@':files[i] for i in range(len(files))}
cited=sorted({ptr[l[7:]] for l in L if l.startswith('2 SOUR ')})
print('2 SOUR pointer instances :',sum(1 for l in L if l.startswith('2 SOUR ')))
print('distinct documents cited :',len(cited))
for f in ('citation','repository','transcription'):
    print('  of those, non-empty %-14s: %d/%d'%(f,sum(1 for c in cited if (by[c].get(f) or '').strip()),len(cited)))
print()
print('emitted SOUR records total:',sum(1 for l in L if re.match(r'^0 @S\d+@ SOUR$',l)))
print('of ALL 299 emitted, non-empty citation:',sum(1 for f in files if (by[f].get('citation') or '').strip()))
