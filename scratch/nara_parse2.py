import json
d = json.load(open('scratch/nara_w8184/records_search.json'))
rec = d['body']['hits']['hits'][0]['_source']['record']
dobjs = rec['digitalObjects']
print('digitalObjects:', len(dobjs))
print(json.dumps(dobjs[0], indent=1)[:600])
# build mapping itemIndex -> filename
for o in dobj if False else []:
    pass
mapping = []
for o in dobjs:
    loc = o.get('fileLocation') or ''
    import re
    m = re.search(r'4154285_(\d{5})\.jpg', loc)
    mapping.append((o.get('itemIndex'), o.get('objectId'), m.group(1) if m else None))
for row in mapping[:5]: print(row)
print('...')
for row in mapping:
    if row[0] in (13,14,15,18,19,20,21,22,33,34,37,40,46,48,49):
        print(row)
json.dump({str(i): n for i, oid, n in mapping}, open('scratch/nara_w8184/objmap.json','w'), indent=1)
