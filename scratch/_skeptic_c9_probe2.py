import json, collections, hashlib, os, glob

for path in sorted(glob.glob('record/persons.json') + glob.glob('deploy/*/record/persons.json')):
    raw = open(path, encoding='utf-8').read()
    p = json.loads(raw)
    rows = [x for x in p if 'Brünner' in (x.get('name') or '')]
    c = collections.Counter(x['name'] for x in rows)
    dup = dict((k, v) for k, v in c.items() if v != 1)
    print(path)
    print('   islink:', os.path.islink(path), 'bytes:', os.path.getsize(path),
          'sha256:', hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16])
    print('   total:', len(p), 'brunner-matches:', len(rows), 'distinct:', len(c))
    print('   duplicated:', dup)
