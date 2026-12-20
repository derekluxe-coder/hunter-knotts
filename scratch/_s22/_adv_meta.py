import json
d = json.load(open('scratch/_s22/_adv_naid2.json'))
h = d['body']['hits']['hits'][0]['_source']['record']
for k in ('naId', 'title', 'levelOfDescription', 'recordType', 'scopeAndContentNote',
          'inclusiveStartDate', 'inclusiveEndDate', 'coverageStartDate', 'coverageEndDate',
          'generalNotes', 'variantControlNumbers', 'digitalObjects'):
    v = h.get(k)
    if k == 'digitalObjects' and v:
        print('digitalObjects count:', len(v))
        for o in v[:3]:
            print('   ', o.get('objectId'), o.get('objectFileSize'), (o.get('objectUrl') or '')[:110])
        continue
    if v:
        print(k, '=', json.dumps(v)[:900])
print()
print('--- ancestors ---')
for a in h.get('ancestors', []):
    print(' ', a.get('levelOfDescription'), '|', a.get('title'))
print()
print('--- all top keys ---')
print(sorted(h.keys()))
