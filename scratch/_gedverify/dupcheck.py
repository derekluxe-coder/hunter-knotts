import re, json, collections
lines = open('record/hunter-knotts.ged', encoding='utf-8-sig').read().split('\n')
recs = {}
cur = None
for i, ln in enumerate(lines, 1):
    m = re.match(r'^0 @(\w+)@ (\w+)', ln)
    if m:
        cur = m.group(1); recs[cur] = {'type': m.group(2), 'start': i, 'lines': []}
        continue
    if cur: recs[cur]['lines'].append((i, ln))
indi = {k: v for k, v in recs.items() if v['type'] == 'INDI'}
fam  = {k: v for k, v in recs.items() if v['type'] == 'FAM'}
print('INDI', len(indi), 'FAM', len(fam))
byname = collections.defaultdict(list)
for k, v in indi.items():
    nm = [l for (i, l) in v['lines'] if l.startswith('1 NAME ')]
    byname[nm[0] if nm else '<none>'].append(k)
dups = {n: ks for n, ks in byname.items() if len(ks) > 1}
print('EXACT duplicate NAME lines:', len(dups))
for n, ks in dups.items():
    print(' ', repr(n), ks)
# surname-only duplicates ignoring role text
def parts(l):
    return l[len('1 NAME '):]
print()
print('-- INDI with NO FAMC and NO FAMS (isolated) --')
iso = [k for k, v in indi.items() if not any(l.startswith(('1 FAMC','1 FAMS')) for (i,l) in v['lines'])]
print(len(iso), 'isolated of', len(indi))
print(sorted(iso))
