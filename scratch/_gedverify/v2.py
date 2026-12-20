import json,re
R='record/'
cf=json.load(open(R+'conflicts.json',encoding='utf-8'))
def cls(s):
    s=(s or '').upper()
    return ('OPEN' in s) or ('UNTRIAGED' in s) or ('NARROWED' in s)
naive=[c for c in cf if cls(c.get('status'))]
print('naive substring OPEN|UNTRIAGED|NARROWED :',len(naive))
strict=[c for c in naive if 'RE-RESOLVED' not in (c.get('status') or '').upper() and not (c.get('status') or '').upper().startswith('REOPENED')]
print('excluding REOPENED AND RE-RESOLVED   :',len(strict))
for c in naive:
    if c not in strict: print('   excluded ->',c.get('conflict_id'),repr(c.get('status')))

pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
by={p['id']:p for p in pj}
for pid in ('P0001','P0196'):
    p=by.get(pid)
    print('\n=== ',pid,p.get('name'),'ahn',p.get('ahn'))
    print('   keys:',[k for k in p.keys()])
    for k,v in p.items():
        if isinstance(v,str) and ('M167' in v or 'Sherry' in v or 'haplogroup' in v.lower()):
            print('   FIELD',k,'len',len(v),'::',v[:400].replace('\n',' | '))
    for i,n in enumerate(p.get('notes') or []):
        s=n if isinstance(n,str) else json.dumps(n)
        print(f'   note[{i}] len={len(s)} :: '+s[:500].replace('\n',' | '))
print('\nconclusions.json exists:', __import__('os').path.exists(R+'conclusions.json'))
