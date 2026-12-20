"""Independent auditor re-derivation. Written from scratch; does NOT import the
agent's tools/dna_crosscheck_gedmatch.py. Prints NUMBERS ONLY - never a name,
email, kit id or any identifier value."""
import json, re, hashlib, collections, os

R = lambda p: json.load(open(p, encoding='utf-8'))

G = R('dna/gedmatch/onetomany_20260919.json')
GR = G['data']
F19 = R('dna/ftdna/matches_20260919.json')
F19R = F19['records']
F04 = R('dna/ftdna/matches_20260904.json')
F04R = F04['matches']

out = {}
def P(label, val):
    out[label] = val
    print(f"{label}\t{val}")

# ---- 1 rows parsed
P('G.rows_len', len(GR))
P('G.header_rows', G.get('rows'))
P('G.params', json.dumps(G.get('params')))

# ---- 2 lowest / top row
cm = [float(r['shared_cm']) for r in GR]
P('G.min_shared_cm', min(cm))
P('G.max_shared_cm', max(cm))
top = max(GR, key=lambda r: float(r['shared_cm']))
P('G.top_largest', top['largest'])
P('G.rows_below_20', sum(1 for c in cm if c < 20.0))
P('G.rows_below_7', sum(1 for c in cm if c < 7.0))
P('G.1900_div_100', len(GR) / 100.0)

# ---- 3 Y publishers
ypub = [r for r in GR if str(r.get('Y_haplo') or '').strip() != '']
P('G.Y_publishers', len(ypub))
mtpub = [r for r in GR if str(r.get('MT_haplo') or '').strip() != '']
P('G.MT_publishers', len(mtpub))

# ---- 4 terminal Y branch
m167 = [r for r in GR if 'M167' in str(r.get('Y_haplo') or '')]
sry = [r for r in GR if 'SRY2627' in str(r.get('Y_haplo') or '')]
P('G.Y_M167_count', len(m167))
P('G.Y_M167_cms', sorted([float(r['shared_cm']) for r in m167], reverse=True))
P('G.Y_M167_labels', sorted(set(str(r['Y_haplo']) for r in m167)))
P('G.Y_SRY2627_count', len(sry))

# ---- 5 upstream DF27
UP = ('ZZ12', 'Z209', 'Z195', 'Z198', 'DF27')
up = [r for r in GR if any(u in str(r.get('Y_haplo') or '') for u in UP)
      and 'M167' not in str(r.get('Y_haplo') or '') and 'SRY2627' not in str(r.get('Y_haplo') or '')]
P('G.Y_upstream_count', len(up))
P('G.Y_upstream_labels', sorted(collections.Counter(str(r['Y_haplo']) for r in up).items()))

# ---- 6 FTDNA terminal branch
f_sry = [r for r in F19R if 'SRY2627' in str(r.get('yDnaHaplogroup') or '')]
f_m167 = [r for r in F19R if 'M167' in str(r.get('yDnaHaplogroup') or '')]
P('F19.Y_SRY2627_count', len(f_sry))
P('F19.Y_SRY2627_cms', sorted([r.get('sharedDna') for r in f_sry], reverse=True))
P('F19.Y_M167_count', len(f_m167))

# ---- 7/8 mt exact + strictly inside
exact = [r for r in GR if str(r.get('MT_haplo') or '').strip() == 'H13a1a1']
P('G.MT_exact_H13a1a1', len(exact))
inside = [r for r in GR if str(r.get('MT_haplo') or '').strip().startswith('H13a1a1')
          and str(r.get('MT_haplo') or '').strip() != 'H13a1a1']
P('G.MT_strictly_inside', len(inside))
P('G.MT_inside_cms', sorted([float(r['shared_cm']) for r in inside], reverse=True))
h13 = [r for r in GR if str(r.get('MT_haplo') or '').strip().startswith('H13')]
P('G.MT_H13star_total', len(h13))
P('G.MT_H13star_breakdown', sorted(collections.Counter(str(r['MT_haplo']).strip() for r in h13).items()))

# ---- 9 FTDNA mt
f_h13 = [r for r in F19R if str(r.get('mtDnaHaplogroup') or '').strip().startswith('H13')]
f_exact = [r for r in F19R if str(r.get('mtDnaHaplogroup') or '').strip() == 'H13a1a1']
f_inside = [r for r in F19R if str(r.get('mtDnaHaplogroup') or '').strip().startswith('H13a1a1')
            and str(r.get('mtDnaHaplogroup') or '').strip() != 'H13a1a1']
P('F19.MT_H13star', len(f_h13))
P('F19.MT_exact', len(f_exact))
P('F19.MT_inside', len(f_inside))
P('F19.MT_inside_breakdown', sorted(collections.Counter(str(r['mtDnaHaplogroup']).strip() for r in f_inside).items()))

# ---- 10 X matches
xr = [r for r in GR if float(r.get('x_shared_cm') or 0) > 0]
P('G.X_rows', len(xr))
sigs = set((float(r['shared_cm']), float(r['largest']), float(r['gen']), float(r['x_shared_cm']), float(r['x_largest'])) for r in xr)
P('G.X_distinct_signatures', len(sigs))
P('G.X_signature_values', sorted(sigs))
P('G.X_distinct_kits', len(set(str(r['kit_num']) for r in xr)))
P('G.X_distinct_names', len(set(str(r['name']).strip().lower() for r in xr)))
f_x = [r for r in F19R if float(r.get('xTotalCentimorgans') or 0) > 0]
P('F19.X_rows', len(f_x))

# ---- 11 FTDNA top row
fcm = [r.get('sharedDna') for r in F19R]
P('F19.max_sharedDna', max(fcm))
ftop = max(F19R, key=lambda r: r.get('sharedDna') or 0)
P('F19.top_longestBlock', ftop.get('longestBlock'))
# surname key comparison WITHOUT printing the value
g_last = str(top['name']).strip().split()[-1].lower()
f_last = str(ftop.get('lastName') or '').strip().lower()
P('TOP.surname_key_equal_G_vs_F', g_last == f_last)
P('TOP.delta_cM', round(float(max(fcm)) - float(max(cm)), 2))
P('TOP.delta_pct_of_F', round(100 * (float(max(fcm)) - float(max(cm))) / float(max(fcm)), 2))

# ahn-11 note shape regex -- located and compared inside, never printed
note_hit = None
for pth in ['record/persons.json', 'record/persons_joined.json', 'record/prose.json']:
    if os.path.exists(pth):
        txt = open(pth, encoding='utf-8').read()
        m = re.search(r'400\s*cM\s+([A-Za-z\'\-]+)\s+match', txt)
        if m:
            note_hit = (pth, m.group(1).lower())
            break
P('NOTE.400cM_regex_found', note_hit is not None)
if note_hit:
    P('NOTE.found_in_file', note_hit[0])
    P('NOTE.surname_matches_G_top', note_hit[1] == g_last)
    P('NOTE.surname_matches_F_top', note_hit[1] == f_last)

# ---- 12 >=100 cM
ge100 = [r for r in GR if float(r['shared_cm']) >= 100.0]
P('G.rows_ge_100', len(ge100))
P('G.rows_ge_100_cms', sorted([float(r['shared_cm']) for r in ge100], reverse=True))
P('F19.rows_ge_100', sum(1 for c in fcm if float(c or 0) >= 100.0))

# NEW split membership
NEW = R('dna/gedmatch/NEW_vs_FTDNA_20260919.json')
print('NEWKEYS', list(NEW.keys()) if isinstance(NEW, dict) else type(NEW))

# ---- 13 FTDNA header inconsistency
P('F19.total_reported', F19['total_reported'])
P('F19.header_rows', F19['rows'])
P('F19.len_records', len(F19R))
P('F19.shortfall', F19['total_reported'] - len(F19R))
P('F04.totalCount', F04['totalCount'])
P('F04.match_count', F04['match_count'])
P('F04.len_matches', len(F04R))
P('F04.header_consistent', F04['totalCount'] == len(F04R) == F04['match_count'])

# ---- 14 shrinkage 4 Sep -> 19 Sep
def ftstats(rows):
    return dict(
        n=len(rows),
        ypub=sum(1 for r in rows if str(r.get('yDnaHaplogroup') or '').strip() != ''),
        mtpub=sum(1 for r in rows if str(r.get('mtDnaHaplogroup') or '').strip() != ''),
        surnlists=sum(1 for r in rows if r.get('surnames')),
        ge20=sum(1 for r in rows if float(r.get('sharedDna') or 0) >= 20.0),
        h13=sum(1 for r in rows if str(r.get('mtDnaHaplogroup') or '').strip().startswith('H13')),
        top=max((r.get('sharedDna') or 0) for r in rows),
        termy=sum(1 for r in rows if 'SRY2627' in str(r.get('yDnaHaplogroup') or '')),
        exacth=sum(1 for r in rows if str(r.get('mtDnaHaplogroup') or '').strip() == 'H13a1a1'),
        x=sum(1 for r in rows if float(r.get('xTotalCentimorgans') or 0) > 0),
        bucket=sum(1 for r in rows if r.get('bucketType')),
        segs=sum(1 for r in rows if r.get('sharedSegments')),
    )
s4, s19 = ftstats(F04R), ftstats(F19R)
for k in s4:
    P(f'FT.{k}', f'04={s4[k]} 19={s19[k]} {"MOVED" if s4[k]!=s19[k] else "unchanged"}')
P('FT.net_row_loss', s4['n'] - s19['n'])

# ---- 15 duplicate-kit measure (GEDmatch)
trip = collections.Counter((float(r['shared_cm']), float(r['largest']), float(r['gen'])) for r in GR)
groups = {k: v for k, v in trip.items() if v > 1}
P('G.dup_sig_groups', len(groups))
P('G.dup_excess_rows', sum(v - 1 for v in groups.values()))
# groups that also share a name token
bysig = collections.defaultdict(list)
for r in GR:
    bysig[(float(r['shared_cm']), float(r['largest']), float(r['gen']))].append(r)
shared_tok = 0
for k in groups:
    toks = [set(t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'\-]+", str(r.get('name') or ''))) for r in bysig[k]]
    inter = set.intersection(*toks) if toks else set()
    if inter:
        shared_tok += 1
P('G.dup_groups_sharing_name_token', shared_tok)
# FTDNA: is there a generation field?
P('FT.has_generation_field', any(k.lower().startswith('gen') for k in F19R[0].keys()))

# ---- 16 name tokens per GEDmatch row
def toks(s):
    return [t for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", str(s or ''))]
ntok = [len(toks(r.get('name'))) for r in GR]
P('G.rows_lt2_tokens', sum(1 for n in ntok if n < 2))
P('G.rows_0_tokens', sum(1 for n in ntok if n == 0))
P('G.rows_with_surnames_field', sum(1 for r in GR if 'surnames' in r))
P('G.row_has_lastName_field', 'lastName' in GR[0])
P('G.row_has_maternalAncestorName', 'maternalAncestorName' in GR[0])

# ---- 17 record/ digest
h = hashlib.md5()
for root, dirs, files in os.walk('record'):
    dirs.sort()
    for f in sorted(files):
        p = os.path.join(root, f)
        h.update(p.replace('\\', '/').encode())
        h.update(open(p, 'rb').read())
P('record.walk_digest_pathplusbytes', h.hexdigest())

json.dump(out, open('scratch/dna/audit_a_out.json', 'w'), indent=1, default=str)
print('\nWROTE scratch/dna/audit_a_out.json')
