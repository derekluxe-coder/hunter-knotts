import json, re, collections
P = json.load(open('record/persons_joined.json', encoding='utf-8'))
ps = P['persons'] if isinstance(P, dict) else P

L = [l.rstrip('\n') for l in open('record/hunter-knotts.ged', encoding='utf-8')]
# map P-id -> DB record via order of INDI emission (build.py emits in persons order)
pids = [m.group(1) for m in (re.match(r'^0 @(P\d+)@ INDI', l) for l in L) if m]
assert len(pids) == len(ps), (len(pids), len(ps))
living_pid = {pid for pid, p in zip(pids, ps) if p.get('living')}
print("living P-ids:", sorted(living_pid))

fam = collections.defaultdict(lambda: {'HUSB': None, 'WIFE': None, 'CHIL': []})
cur = None
for l in L:
    m = re.match(r'^0 @(F\d+)@ FAM', l)
    if m:
        cur = m.group(1); continue
    if l.startswith('0 '):
        cur = None; continue
    if cur:
        t, v = l[2:].split(' ', 1); v = v.strip('@')
        if t == 'CHIL': fam[cur]['CHIL'].append(v)
        else: fam[cur][t] = v

print("\nSpec 5.5.1 p.61 criterion: mark FAM 'privacy' only if HUSB or WIFE is assumed living.")
print("Finding claims F0001,F0002,F0003,F0005 should all carry RESN. Test each:\n")
for f in ('F0001', 'F0002', 'F0003', 'F0005'):
    r = fam[f]
    sp_liv = [x for x in (r['HUSB'], r['WIFE']) if x in living_pid]
    ch_liv = [x for x in r['CHIL'] if x in living_pid]
    verdict = "QUALIFIES (living spouse %s)" % sp_liv if sp_liv else \
              "DOES NOT QUALIFY - living person %s is a CHIL, not HUSB/WIFE" % ch_liv
    print("  %s HUSB=%s WIFE=%s CHIL=%s\n    -> %s" % (f, r['HUSB'], r['WIFE'], r['CHIL'], verdict))
