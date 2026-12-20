import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
g = open('scratch/_gedverify/_audited_59bd9eb.ged', encoding='utf-8').read()
print('HEAD block:'); print('\n'.join(g.split('\n')[:12]))
ids=[177,312,424,468,579,598,608,749,875,885,936]
lines=g.split('\n')
print('\n-- slash count in each of the 11 NAME payloads (must be exactly 2 = legal) --')
for i in ids:
    p=lines[i-1][7:]
    print(f'  L{i}: slashes={p.count("/")}  len={len(lines[i-1])}  payload={p!r}')
print('\n-- do any contain @ (needs escaping in 5.5.1) or control chars? --')
for i in ids:
    p=lines[i-1][7:]
    bad=[c for c in p if ord(c)<32 or c=='@']
    if bad: print('  L%d BAD %r'%(i,bad))
print('  (no output above = none)')
