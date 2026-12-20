import hashlib, json

for path in ['scratch/_gedverify/audited_59bd9ebf.ged', 'record/hunter-knotts.ged']:
    d = open(path, 'rb').read()
    L = d.decode('utf-8').split('\n')
    if L and L[-1] == '':
        L = L[:-1]
    print('===', path, 'md5', hashlib.md5(d).hexdigest(), 'lines', len(L))
    files = [(i + 1, l[7:]) for i, l in enumerate(L) if l.startswith('2 FILE ')]
    print('  n FILE', len(files))
    for ln in (1989, 2157):
        if ln <= len(L):
            print('  line %d: %s' % (ln, L[ln - 1]))
    for t in ['media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg',
              'media/305_Stephens_Harry_1957_Indiana_death_certificate.jpg',
              'fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index',
              'ancestry:60716-harry-stephens-1957-death']:
        hits = [n for n, v in files if v == t]
        print('  FILE %-70s -> ged line(s) %s' % (t[:70], hits))

# what changed between the audited sources.json snapshot and the live one
old = json.load(open('scratch/_gedverify/audited_sources.json', encoding='utf-8'))
new = json.load(open('record/sources.json', encoding='utf-8'))
print()
print('audited_sources.json n=', len(old), ' live sources.json n=', len(new))
oi = [x['id'] for x in old]; ni = [x['id'] for x in new]
print('ids added live:', [i for i in ni if i not in oi])
print('ids removed live:', [i for i in oi if i not in ni])
for x in old:
    if x.get('image') and x['image'] != x['id']:
        print('audited snapshot image!=id:', x['id'], '->', x['image'])
