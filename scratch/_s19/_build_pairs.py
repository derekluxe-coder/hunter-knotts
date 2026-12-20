"""Build the cross-family round-pair skeleton from runs.json (read-only source).

A ROUND is a cluster of runs on the same target_id with the same target_spec
region+scale whose timestamps fall within 300 s of each other. Measured: every
multi-run target in runs.json is exactly this shape (one opus run + one fable
run issued 0-2 s apart), so the round is the unit the human actually compares.
"""
import json, collections, datetime, sys

SRC = 'scratch/vision_test/engine/runs.json'
FAM = {'cowork-opus': 'opus', 'claude-opus': 'opus', 'cowork-fable': 'fable'}


def ts_secs(ts):
    return datetime.datetime.strptime(ts, '%Y%m%d_%H%M%S').timestamp()


def spec_key(r):
    s = r.get('target_spec') or {}
    return (tuple(s.get('region') or ()), s.get('scale'), s.get('padded'))


def build():
    d = json.load(open(SRC, encoding='utf-8'))
    ok = [r for r in d if r.get('status') == 'OK' and r['reader'] in FAM]
    byt = collections.defaultdict(list)
    for r in ok:
        byt[r['target_id']].append(r)

    entries = []
    for t in sorted(byt):
        rs = sorted(byt[t], key=lambda x: x['ts'])
        rounds = []
        for r in rs:
            placed = False
            for grp in rounds:
                if spec_key(grp[0]) == spec_key(r) and \
                   abs(ts_secs(r['ts']) - ts_secs(grp[0]['ts'])) <= 300:
                    grp.append(r)
                    placed = True
                    break
            if not placed:
                rounds.append([r])
        for i, grp in enumerate(rounds, 1):
            fams = {FAM[r['reader']] for r in grp}
            if len(fams) < 2:
                continue          # not a two-family band; not ground truth here
            spec = grp[0].get('target_spec')
            entries.append({
                'pair_id': '%s#r%d' % (t, i),
                'target_id': t,
                'round': i,
                'rounds_on_target': len(rounds),
                'target_spec': spec,
                'question_declares_fields': None,   # filled by hand
                'answers': [{
                    'reader': r['reader'],
                    'family': FAM[r['reader']],
                    'answer': r['answer'],
                    'confidence': r.get('confidence'),
                    'run_id': r['run_id'],
                    'ts': r['ts'],
                    'uncontrolled': bool(r.get('uncontrolled')),
                } for r in grp],
                'hand_verdict': None,
                'hand_reason': None,
            })
    return entries


if __name__ == '__main__':
    e = build()
    if len(sys.argv) > 1 and sys.argv[1] == 'dump':
        for n, x in enumerate(e, 1):
            print('=' * 96)
            print('#%d %s  (round %d of %d)  spec=%s' % (
                n, x['pair_id'], x['round'], x['rounds_on_target'],
                (x['target_spec'] or {}).get('region')))
            for a in x['answers']:
                print('  [%s] conf=%s unc=%s' % (a['family'], a['confidence'], a['uncontrolled']))
                print('      %r' % (a['answer'],))
    else:
        json.dump(e, open('scratch/_s19/_pairs_skeleton.json', 'w', encoding='utf-8'),
                  indent=1, ensure_ascii=False)
        print('pairs:', len(e))
        print('targets:', len({x['target_id'] for x in e}))
