import json
d = json.load(open('scratch/nara_w8184/records_search.json'))
src = d['body']['hits']['hits'][0]['_source']
print('top keys:', list(src.keys()))
rec = src.get('record', {})
print('record keys:', list(rec.keys()))
objs = rec.get('objects') or src.get('objects')
print('objects:', type(objs), len(objs) if objs else 0)
if objs:
    print(json.dumps(objs[0], indent=1)[:400])
    print('---')
    print(json.dumps(objs[18], indent=1)[:400])
