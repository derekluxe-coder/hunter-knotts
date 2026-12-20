import json, collections, unicodedata, hashlib

path = 'record/persons.json'
raw = open(path, encoding='utf-8').read()
print('file sha256:', hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16])
p = json.loads(raw)
print('total top-level person records:', len(p))
print('all dicts:', all(isinstance(x, dict) for x in p))
print('all have name key:', all('name' in x for x in p))
print('all names are str:', all(isinstance(x.get('name'), str) for x in p))

rows = [x for x in p if 'Brünner' in (x.get('name') or '')]
print('exact-substring matches:', len(rows))
c = collections.Counter(x['name'] for x in rows)
print('distinct names:', len(c))
multi = dict((k, v) for k, v in c.items() if v != 1)
print('names appearing more than once:', multi)
print('field keys seen across matches:', sorted(set(k for x in rows for k in x)))

target = 'Joannes Brünner, shepherd of Humprechtshausen'
dups = [x for x in rows if x['name'] == target]
print()
print('records with the claimed duplicate name:', len(dups))
for i, x in enumerate(dups):
    print('--- record', i, '---')
    print(json.dumps(x, ensure_ascii=False, indent=2))
if len(dups) == 2:
    print('name strings byte-identical:',
          dups[0]['name'].encode('utf-8') == dups[1]['name'].encode('utf-8'))
    print('whole records identical:', dups[0] == dups[1])

# Would a different-but-plausible denominator change the answer?
print()
print('case-insensitive substring matches:',
      len([x for x in p if 'brünner' in (x.get('name') or '').lower()]))
def fold(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
print('ascii-folded "brunner" matches:', len([x for x in p if 'brunner' in fold(x.get('name'))]))
print('raw-text occurrences of "Brunner" without umlaut in whole file:',
      raw.count('Brunner'))
print('raw-text occurrences of "Brünner" in whole file:', raw.count('Brünner'))

# Does any non-name field carry Brunner surnames that a reader might expect counted?
other = []
for x in p:
    for k, v in x.items():
        if k == 'name':
            continue
        if isinstance(v, str) and 'Brünner' in v:
            other.append((x.get('name'), k))
print('non-name string fields containing Brunner-umlaut:', len(other))
for o in other[:25]:
    print('   ', o)
