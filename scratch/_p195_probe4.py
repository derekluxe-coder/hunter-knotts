import json, subprocess
raw = subprocess.run(['git', 'show', '5d738831^:record/idmap.json'],
                     capture_output=True, text=True, encoding='utf-8').stdout
m = json.loads(raw)
bl = m['by_label']; ba = m['by_ahn']
print('PRE-COMMIT next =', m['next'])
print('PRE-COMMIT max by_label =', max(bl.values()), ' n =', len(bl))
print('PRE-COMMIT max by_ahn   =', max(ba.values()), ' n =', len(ba))
print('PRE-COMMIT max overall  =', max(list(bl.values()) + list(ba.values())))
praw = subprocess.run(['git', 'show', '5d738831^:record/persons.json'],
                      capture_output=True, text=True, encoding='utf-8').stdout
P = json.loads(praw)
print('PRE-COMMIT persons n =', len(P))
for p in P:
    if 165 in (p.get('ahn') or []) or 330 in (p.get('ahn') or []) or 331 in (p.get('ahn') or []):
        print('  ', repr(p.get('id')), p.get('ahn'), repr(p.get('name')),
              'f=', p.get('father_id'), 'm=', p.get('mother_id'))
# what did the commit change in persons.json, structurally?
Q = json.load(open('record/persons.json', encoding='utf-8'))
pre = {(p.get('name'), tuple(p.get('ahn') or [])): p for p in P}
post = {(p.get('name'), tuple(p.get('ahn') or [])): p for p in Q}
print('added rows:', [k for k in post if k not in pre])
print('removed rows:', [k for k in pre if k not in post])
ch = 0
for k in post:
    if k in pre and json.dumps(pre[k], sort_keys=True, ensure_ascii=False) != json.dumps(post[k], sort_keys=True, ensure_ascii=False):
        ch += 1
        a = pre[k]; b = post[k]
        diffs = [f for f in set(a) | set(b) if a.get(f) != b.get(f)]
        print('changed:', k[0], k[1], 'fields', diffs)
print('rows changed:', ch)
