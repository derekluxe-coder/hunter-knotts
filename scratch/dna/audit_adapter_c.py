"""Auditor part C - chart-side surname join, sources.json anchors, self-test."""
import json, re, sys, collections, os
sys.path.insert(0, 'tools')
import dna_crosscheck as dx

R = lambda p: json.load(open(p, encoding='utf-8'))
G = R('dna/gedmatch/onetomany_20260919.json')['data']
F19 = R('dna/ftdna/matches_20260919.json')['records']

persons = R('record/persons.json')
print('persons in record/persons.json:', len(persons))
idx, by_ahn, _p = dx.build_chart_index()
print('chart surname classes:', len(idx))

def gtoks(r):
    return [t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", str(r.get('name') or ''))]

# key sets per class
rows_tok = [(gtoks(r), r) for r in G]
anyhit = {}
finalhit = {}
for canon, e in idx.items():
    ks = set(e['keys'])
    a = 0; f = 0
    for toks, r in rows_tok:
        if not toks:
            continue
        kt = [dx.keys_of(t) for t in toks]
        if any(ks & k for k in kt):
            a += 1
        if ks & kt[-1]:
            f += 1
    anyhit[e['display']] = a
    finalhit[e['display']] = f

nonzero = sum(1 for v in anyhit.values() if v > 0)
print('classes with >=1 row (any token):', nonzero, ' zero:', len(idx) - nonzero)
print('top 10 by any-token:')
for k, v in sorted(anyhit.items(), key=lambda x: -x[1])[:10]:
    print(f'   {k}: any={v} final={finalhit[k]}')
kn = [k for k in anyhit if 'knot' in dx.fold(k)]
print('Knott-class entries:', [(k, anyhit[k], finalhit[k]) for k in kn])
print('max any-token count:', max(anyhit.values()))

# ---- sources.json anchors
src = R('record/sources.json')
print('\nsources.json entries:', len(src))
txt = json.dumps(src)
print('GEDmatch row fields present? surnames:', 'surnames' in G[0],
      'maternalAncestorName:', 'maternalAncestorName' in G[0],
      'paternalAncestorName:', 'paternalAncestorName' in G[0],
      'lastName:', 'lastName' in G[0])
print('rows publishing an ancestral surname list:', sum(1 for r in G if r.get('surnames')))

# ---- FTDNA anchor 466 / 10 Knott rows / 2 under sources rule
def ft_all_tokens(r):
    s = ' '.join(str(r.get(k) or '') for k in
                 ('name', 'firstName', 'middleName', 'lastName',
                  'maternalAncestorName', 'paternalAncestorName'))
    s += ' ' + ' '.join(str(x) for x in (r.get('surnames') or []))
    return [t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", s)]
kkeys = set()
for k in kn:
    kkeys |= set(idx[dx.fold(k)]['keys'])
if not kkeys:
    for canon, e in idx.items():
        if 'knot' in canon:
            kkeys |= set(e['keys'])
ftknott = sum(1 for r in F19 if any(kkeys & dx.keys_of(t) for t in ft_all_tokens(r)))
print('FTDNA rows whole-word Knott/Knotts over five name fields:', ftknott)
gknott = sum(1 for r in G if any(kkeys & dx.keys_of(t) for t in gtoks(r)))
print('GEDmatch rows whole-word Knott/Knotts:', gknott)

# ---- adapter self-test claim: dx.load_matches on 4 Sep
try:
    m = dx.load_matches()
    print('\ndx.load_matches(4 Sep) rows:', len(m))
except Exception as e:
    print('\ndx.load_matches failed:', type(e).__name__, e)
print('raw 4 Sep matches:', len(R('dna/ftdna/matches_20260904.json')['matches']))
