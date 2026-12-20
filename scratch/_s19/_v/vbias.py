# -*- coding: utf-8 -*-
"""Unflagged selection effect: the set requires BOTH readers to have passed
controls. How much of the real cross-family workload does that discard?"""
import json, collections, datetime
runs = json.load(open('scratch/vision_test/engine/runs.json', encoding='utf-8'))
FAM = {'cowork-opus': 'opus', 'claude-opus': 'opus', 'cowork-fable': 'fable'}
inf = [r for r in runs if r['reader'] in FAM]
print('in-family runs total %d  OK %d  VOID %d' % (
    len(inf), sum(1 for r in inf if r['status'] == 'OK'),
    sum(1 for r in inf if r['status'] != 'OK')))


def ts(s):
    return datetime.datetime.strptime(s, '%Y%m%d_%H%M%S').timestamp()


def sk(r):
    s = r.get('target_spec') or {}
    return (tuple(s.get('region') or ()), s.get('scale'), s.get('padded'))


def rounds_of(pool):
    byt = collections.defaultdict(list)
    for r in pool:
        byt[r['target_id']].append(r)
    out = []
    for t in sorted(byt):
        rs = sorted(byt[t], key=lambda x: x['ts'])
        gs = []
        for r in rs:
            for g in gs:
                if sk(g[0]) == sk(r) and abs(ts(r['ts']) - ts(g[0]['ts'])) <= 300:
                    g.append(r)
                    break
            else:
                gs.append([r])
        for i, g in enumerate(gs, 1):
            if len({FAM[r['reader']] for r in g}) >= 2:
                out.append((t, i, g))
    return out


ok_only = rounds_of([r for r in inf if r['status'] == 'OK'])
all_runs = rounds_of(inf)
print()
print('cross-family rounds using OK runs only  : %d pairs / %d targets' % (
    len(ok_only), len({x[0] for x in ok_only})))
print('cross-family rounds ignoring status     : %d pairs / %d targets' % (
    len(all_runs), len({x[0] for x in all_runs})))
lost = len(all_runs) - len(ok_only)
print('rounds DISCARDED because >=1 side VOIDed:', lost,
      '(%.0f%% of the real cross-family workload)' % (100.0 * lost / len(all_runs)))
print()
print('--- the discarded rounds, and why ---')
okset = {(t, i) for t, i, g in ok_only}
n = 0
for t, i, g in all_runs:
    if (t, i) in okset and all(r['status'] == 'OK' for r in g):
        continue
    n += 1
    print('  %-34s round %d' % (t, i))
    for r in g:
        print('      %-14s %-6s %s' % (r['reader'], r['status'],
                                       (r.get('reason') or '')[:70]))
print('discarded-or-degraded rounds listed:', n)
print()
print('--- VOID reasons, in-family ---')
print(collections.Counter((r.get('reason') or 'none').split(':')[0]
                          for r in inf if r['status'] != 'OK'))
