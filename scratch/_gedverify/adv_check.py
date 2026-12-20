import json, re, collections, sys
G = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
if G and G[-1]=='': G=G[:-1]
print("ged lines:", len(G))

# tag tally by level
tal = collections.Counter()
for ln in G:
    m = re.match(r'^(\d+) (?:@[^@]+@ )?(\w+)', ln)
    if m: tal[(int(m.group(1)), m.group(2))] += 1
for t in ['CONC','CONT','REPO','PAGE','TEXT','AUTH','PUBL','NOTE','ABBR','TITL','SOUR','OBJE','FILE']:
    tot = sum(v for (l,tg),v in tal.items() if tg==t)
    detail = {l:v for (l,tg),v in sorted(tal.items()) if tg==t}
    print(f"  {t:6s} {tot:5d}   {detail}")

# lines literally containing CONC/CONT anywhere
for pat in ['CONC','CONT']:
    hits=[(i+1,ln) for i,ln in enumerate(G) if pat in ln]
    print(f"substring '{pat}' appears on {len(hits)} lines:", [h[0] for h in hits][:10])
    for i,ln in hits[:5]: print(f"    L{i}: {ln[:150]}")
