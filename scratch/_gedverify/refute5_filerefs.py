import os, json, hashlib

G = 'record/hunter-knotts.ged'
raw = open(G, 'rb').read()
print('md5 %s  bytes %d  lines %d' % (hashlib.md5(raw).hexdigest(), len(raw), raw.count(b'\n')))

L = raw.decode('utf-8').split('\n')
pairs = [(i + 1, l[7:]) for i, l in enumerate(L) if l.startswith('2 FILE ')]
print('2 FILE lines: %d   1 OBJE lines: %d' % (len(pairs), sum(1 for l in L if l == '1 OBJE')))

print('\n-- A. resolution by base directory --')
for b in ['record', 'out', 'deploy/main/record', 'deploy/share/record',
          'deploy/main', 'deploy/share']:
    ok = sum(1 for _, v in pairs if os.path.exists(os.path.join(b, v)))
    print('   %-20s %3d/%d' % (b, ok, len(pairs)))

bases = ['record', 'out', 'deploy/main/record', 'deploy/share/record', 'deploy/main', 'deploy/share', '.']
bad = [(n, v) for n, v in pairs if not any(os.path.exists(os.path.join(b, v)) for b in bases)]
print('\n-- B. resolve from NO base: %d --' % len(bad))
print('   of which media/-prefixed but file absent: %d'
      % sum(1 for _, v in bad if v.startswith('media/')))
for n, v in bad:
    if v.startswith('media/'):
        print('      line %d  %s' % (n, v))
print('   of which non-path pseudo-URIs: %d'
      % sum(1 for _, v in bad if not v.startswith('media/')))

print('\n-- C. cross-check against record/sources.json --')
S = json.load(open('record/sources.json', encoding='utf-8'))
print('   sources: %d' % len(S))
print('   with image==None (DB says NO image): %d' % sum(1 for s in S if not s.get('image')))
print('   with on_server truthy:              %d' % sum(1 for s in S if s.get('on_server')))
lost = [s for s in S if s.get('image') and s['image'] != s['id']]
print('   image field != id  ->  .ged emits id, real image LOST: %d' % len(lost))
for s in lost:
    print('      id    %s' % s['id'])
    print('      image %s   on_server=%s   present in deploy/main: %s'
          % (s['image'], s.get('on_server'), os.path.exists('deploy/main/' + s['image'])))

print('\n-- D. MULTIMEDIA_FORMAT --')
print('   FORM lines in whole file: %s'
      % [(i + 1, l) for i, l in enumerate(L) if ' FORM' in l])
