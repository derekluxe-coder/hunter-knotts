import json, collections
d = json.load(open('scratch/vision_test/engine/runs.json'))
FAM = {'cowork-opus': 'opus', 'claude-opus': 'opus', 'cowork-fable': 'fable'}
ok = [r for r in d if r.get('status') == 'OK']
byt = collections.defaultdict(list)
for r in ok:
    byt[r['target_id']].append(r)
for t in sorted(byt):
    rs = [r for r in byt[t] if r['reader'] in FAM]
    if len({FAM[r['reader']] for r in rs}) >= 2 and len(rs) > 2:
        print(t)
        for r in sorted(rs, key=lambda x: x['ts']):
            spec = r.get('target_spec') or {}
            print('   ', r['ts'], r['reader'], 'unc=', r.get('uncontrolled'),
                  'region=', spec.get('region'), 'scale=', spec.get('scale'),
                  '| run_id', r['run_id'])
