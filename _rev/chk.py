import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'C:/Users/derek/hunter-knotts/scratch/_s0930c/preview_entries.json', encoding='utf-8'))
for k, v in d['sources'].items():
    for f in ('transcription', 'verified_against_image', 'caption_append'):
        t = v.get(f) or ''
        print(k[:10], f, 'has ...:', '...' in t, 'has U+2026:', '\u2026' in t, 'len', len(t))
print()
# conflict updates: '...' too
for cid, u in d['conflict_updates'].items():
    t = u['text']
    print(cid, 'has ...:', '...' in t, 'has U+2026:', '\u2026' in t)
print()
# existing keys collision check
c = json.load(open(r'C:/Users/derek/hunter-knotts/record/conflicts.json', encoding='utf-8'))
m = {x['conflict_id']: x for x in c}
for cid, u in d['conflict_updates'].items():
    print(cid, 'key', u['key'], 'exists already:', u['key'] in m[cid], 'status:', m[cid].get('status'))
# readings id collision
r = json.load(open(r'C:/Users/derek/hunter-knotts/record/readings.json', encoding='utf-8'))
ids = {x.get('reading_id') for x in r}
print('collisions:', [x['reading_id'] for x in d['readings'] if x['reading_id'] in ids])
# text_read '...'
for x in d['readings']:
    t = x['text_read']
    if '...' in t or '\u2026' in t:
        print('text_read ellipsis:', x['reading_id'])
# sources existing transcription_note fields
s = json.load(open(r'C:/Users/derek/hunter-knotts/record/sources.json', encoding='utf-8'))
for x in s:
    if x['id'] in d['sources']:
        print(x['id'][:10], 'existing keys:', list(x.keys()))
