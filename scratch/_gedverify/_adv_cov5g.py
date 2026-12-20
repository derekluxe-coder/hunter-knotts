import json, re, collections
J = json.load(open('record/persons_joined.json', encoding='utf-8'))
S = json.load(open('record/sources.json', encoding='utf-8'))
srcmap = {s['id']: f"@S{i+1}@" for i,s in enumerate(S)}

basis = {}
for s in S:
    for pe in s.get('people') or []:
        if isinstance(pe,dict): basis[(pe['id'], s['id'])] = (pe.get('basis') or '')

rec = set()
for p in J:
    for sid in p.get('source_ids') or []:
        rec.add((p['id'], sid))

G = open('record/hunter-knotts.ged', encoding='utf-8-sig').read().splitlines()
ged=set(); cur=None
for ln in G:
    m=re.match(r'^(\d+) (?:(@[^@]+@) )?(\w+)(?: (.*))?$', ln)
    lvl,xref,tag,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    if lvl==0: cur=(xref,tag)
    if tag=='SOUR' and val and val.startswith('@') and cur and cur[1]=='INDI':
        ged.add((cur[0].strip('@'), val))
inv = {v:k for k,v in srcmap.items()}
ged_pid = set((a, inv[b]) for a,b in ged)

def bucket(b):
    b=(b or '').strip()
    if b in ('event','named','context','subject','groom','bride'): return b
    return 'prose/other'
cnt_all = collections.Counter(bucket(basis.get(k,'')) for k in rec)
cnt_drop= collections.Counter(bucket(basis.get(k,'')) for k in (rec-ged_pid))
cnt_kept= collections.Counter(bucket(basis.get(k,'')) for k in (rec&ged_pid))
print(f"{'basis':14}{'record':>8}{'in .ged':>9}{'dropped':>9}")
for k in sorted(cnt_all, key=lambda x:-cnt_all[x]):
    print(f"{k:14}{cnt_all[k]:>8}{cnt_kept.get(k,0):>9}{cnt_drop.get(k,0):>9}")
print(f"{'TOTAL':14}{sum(cnt_all.values()):>8}{sum(cnt_kept.values()):>9}{sum(cnt_drop.values()):>9}")

# strict subset: exclude 'context'
strict = set(k for k in rec if bucket(basis.get(k,'')) != 'context')
print()
print("STRICT (excluding basis='context'):", len(strict), "links; dropped:", len(strict - ged_pid),
      "= %.1f%%" % (100*len(strict-ged_pid)/len(strict)))
# strictest: only 'event'
ev = set(k for k in rec if bucket(basis.get(k,''))=='event')
print("EVENT-basis only:", len(ev), "links; dropped:", len(ev-ged_pid),
      "= %.1f%%" % (100*len(ev-ged_pid)/len(ev)))
