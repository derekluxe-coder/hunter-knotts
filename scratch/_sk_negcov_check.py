import json
d = json.load(open('record/negatives.json', encoding='utf-8'))
withid = [x for x in d if x.get('negative_id')]
withahn = [x for x in d if isinstance(x.get('ahn'), int)]
both = [x for x in d if x.get('negative_id') and isinstance(x.get('ahn'), int)]
print('total', len(d))
print('with negative_id:', len(withid))
print('with int ahn:', len(withahn), 'ahns present:', sorted(set(x['ahn'] for x in withahn)))
print('with BOTH id and int ahn:', len(both))
print('')
print('negatives_logged (growth_queue.py:88) needs BOTH ahn-linkage and an id. Count =', len(both))
print('')
# which negatives bear on ahn 64 / slot 128-129
print('=== ahn-64 linked entries (would reach negs list for slots 128/129) ===')
for i, x in enumerate(d):
    if x.get('ahn') == 64:
        print(' idx', i, 'negative_id=', repr(x.get('negative_id')), 'ahn=', x.get('ahn'))
print('')
print('=== id-carrying negatives naming Thomas Hunter ahn 64 in searched_for ===')
for x in d:
    sf = str(x.get('searched_for') or '')
    if 'ahn 64' in sf.lower() or 'thomas hunter' in sf.lower():
        print(' ', x.get('negative_id'), '| ahn field =', repr(x.get('ahn')), '| result =', str(x.get('result'))[:90])
        cov = x.get('coverage')
        if isinstance(cov, dict):
            print('      coverage unit:', repr(cov.get('unit'))[:80], 'range:', cov.get('range_declared'))
            u = cov.get('units')
            if isinstance(u, dict):
                st = {}
                for k, v in u.items():
                    s = v.get('status') if isinstance(v, dict) else str(v)
                    st[s] = st.get(s, 0) + 1
                print('      units:', len(u), 'status tally:', st)
        else:
            print('      coverage:', repr(cov)[:120])
