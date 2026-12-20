import json, sys
d = json.load(open(r'scratch/_s22/_adv_proxy.json', encoding='utf-8'))
hits = d['body']['hits']['hits']
print('total hits:', d['body']['hits']['total'])
src = hits[0]['_source']
rec = src.get('record', {})
print('KEYS:', list(src.keys()))
print('naId:', rec.get('naId'))
print('title:', rec.get('title'))
print('levelOfDescription:', rec.get('levelOfDescription'))
print('recordType:', rec.get('recordType'))
print('scopeAndContentNote:', rec.get('scopeAndContentNote'))
print('inclusiveStartDate:', rec.get('inclusiveStartDate'))
print('inclusiveEndDate:', rec.get('inclusiveEndDate'))
print('ancestors:', json.dumps(rec.get('ancestors'), indent=1)[:2500])
print('variantControlNumbers:', json.dumps(rec.get('variantControlNumbers'), indent=1)[:1500])
print('---- digitalObjects count:', len(rec.get('digitalObjects') or []))
for o in (rec.get('digitalObjects') or []):
    print(' ', o.get('objectId'), o.get('objectFileSize'), (o.get('objectUrl') or '')[-60:])
print('---- other keys in rec:', list(rec.keys()))
