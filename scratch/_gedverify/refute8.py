import hashlib, json
from collections import Counter

d = open('record/hunter-knotts.ged', 'rb').read()
print('bytes', len(d), 'md5', hashlib.md5(d).hexdigest())
L = d.decode('utf-8').split('\n')
if L and L[-1] == '':
    L = L[:-1]
print('lines', len(L))

c = Counter()
for l in L:
    p = l.split(' ', 2)
    if p[0] == '0' and len(p) > 2:
        c['0 ' + p[2]] += 1
    elif p[0] in ('1', '2'):
        c[p[0] + ' ' + p[1]] += 1
for k in ['0 INDI', '0 FAM', '0 SOUR', '0 SUBM', '1 OBJE', '1 TITL', '2 FILE']:
    print(' tally', k, c.get(k))

files = [l[len('2 FILE '):] for l in L if l.startswith('2 FILE ')]
print('n FILE lines', len(files), 'unique', len(set(files)))

s = json.load(open('record/sources.json', encoding='utf-8'))
ids = [x['id'] for x in s]
print('sources.json n', len(s))
print('FILE values == sources.json ids in order?', files == ids)

# does the ged name the two "real captured" images anywhere?
for t in ['media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg',
          'media/305_Stephens_Harry_1957_Indiana_death_certificate.jpg']:
    hits = [i + 1 for i, l in enumerate(L) if l == '2 FILE ' + t]
    print('image', t.split('/')[-1], 'emitted as FILE at ged line(s)', hits)
