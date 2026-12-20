import json, os, re
G = 'scratch/_gedverify/_audited_59bd9eb.ged'   # md5 59bd9ebfb89e7b91d13b134158836534
lines = open(G, encoding='utf-8').read().split('\n')
files = [l[len('2 FILE '):] for l in lines if l.startswith('2 FILE ')]
print('FILE lines in audited artifact:', len(files))
for b in ('record','out','deploy/main/record','deploy/share/record','deploy/main','deploy/share','.','snap/main'):
    print('%5d/%d  base=%s' % (sum(1 for f in files if os.path.exists(os.path.join(b,f))), len(files), b))

S = json.load(open('record/sources.json', encoding='utf-8')); by = {s['id']: s for s in S}
dead = [f for f in files if not os.path.exists(os.path.join('deploy/main', f))]
opaque = [f for f in dead if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', f)]
paths  = [f for f in dead if f not in opaque]
print('\ndead under deploy/main: %d  (opaque-URI %d, path-like %d)' % (len(dead), len(opaque), len(paths)))
print('opaque that sources.json marks image_pending or superseded: %d/%d'
      % (sum(1 for f in opaque if by[f].get('image_pending') or by[f].get('superseded_by')), len(opaque)))
print('\nCLAIM "6 media/ paths exist NOWHERE on disk" -- checking snap/main:')
for f in paths:
    print('   %-70s snap/main=%s  json image_pending=%s' %
          (f, os.path.exists(os.path.join('snap/main', f)), by[f].get('image_pending')))

txt = '\n'.join(lines); x2f = {}
for i, l in enumerate(lines):
    m = re.fullmatch(r'0 @(S\d+)@ SOUR', l)
    if m:
        for j in range(i+1, i+5):
            if lines[j].startswith('2 FILE '): x2f[m.group(1)] = lines[j][7:]; break
cit = re.findall(r'^2 SOUR @(S\d+)@', txt, re.M)
bad = [c for c in cit if not os.path.exists(os.path.join('deploy/main', x2f[c]))]
print('\ncitations on a dead FILE: %d of %d   sources: %s' % (len(bad), len(cit), sorted(set(bad))))
print('do those SOUR records disclose the missing image in their TITL?')
for c in sorted(set(bad)):
    t = lines[lines.index('0 @%s@ SOUR' % c)+1]
    print('   %s: %s' % (c, t[:105]))
