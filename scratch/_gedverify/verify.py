#!/usr/bin/env python3
"""Reproduce every SOURCE AND CITATION FIDELITY finding. Read-only.

Usage:  python scratch/_gedverify/verify.py [check]
        checks: count  drop  person  fam  titl  file  form  fields  sanity  all
Run from the repo root (C:/users/derek/hunter-knotts).
"""
import json, re, os, sys, html, collections

GED = 'record/hunter-knotts.ged'
L = open(GED, encoding='utf-8').read().split('\n')
S = json.load(open('record/sources.json', encoding='utf-8'))
for s in S:
    if s.get('caption'):
        s['caption'] = html.unescape(s['caption'])
P = json.load(open('record/persons_joined.json', encoding='utf-8'))
E = json.load(open('record/events.json', encoding='utf-8'))
by = {s['id']: s for s in S}
files = [l[7:] for l in L if l.startswith('2 FILE ')]
titls = [l[7:] for l in L if l.startswith('1 TITL ')]
ptr2 = {f'@S{i+1}@': files[i] for i in range(len(files))}
coll = lambda s: re.sub(r'[\r\n\t]+', ' ', (s.get('caption') or s['id'])).strip()


def count():
    print('sources.json records            :', len(S), '(unique ids', len({s["id"] for s in S}), ')')
    print('0 @Sn@ SOUR records in the .ged :', sum(1 for l in L if re.match(r'^0 @S\d+@ SOUR$', l)))
    missing = [s['id'] for s in S if s['id'] not in set(files)]
    print('in sources.json, NOT in the .ged:', missing)
    print('in the .ged, not in sources.json:', [f for f in files if f not in by])


def drop():
    ref = {s for p in P for s in (p.get('source_ids') or [])} | \
          {s for e in E for s in (e.get('source_ids') or [])}
    print('distinct source ids referenced anywhere in the record :', len(ref))
    print('  referenced but ABSENT from sources.json (guard fires):',
          sorted(r for r in ref if r not in by))
    inst_ev = sum(len(e.get('source_ids') or []) for e in E)
    cites = sum(1 for l in L if l.startswith('2 SOUR '))
    print('source-reference instances on events (all types)      :', inst_ev)
    print('reaching the .ged as "2 SOUR"                         :', cites,
          '(%.1f%%)' % (cites * 100.0 / inst_ev))
    k = collections.Counter()
    for e in E:
        k[e.get('type')] += len(e.get('source_ids') or [])
    emit = {'birth', 'death', 'burial'}
    print('  on birth/death/burial events                        :',
          sum(v for t, v in k.items() if t in emit))
    print('  on event types build.py never emits                 :',
          sum(v for t, v in k.items() if t not in emit))
    for t, v in k.most_common(8):
        if t not in emit:
            print('        %-16s %d' % (t, v))
    cited = {ptr2[l[7:]] for l in L if l.startswith('2 SOUR ')}
    print('distinct documents actually cited in the .ged         :', len(cited))
    print('referenced documents never cited in the .ged          :', len(ref - cited))
    print('emitted SOUR records nothing points at (orphans)      :', len(files) - len(cited))


def person():
    cur, blocks = None, {}
    for l in L:
        m = re.match(r'^0 @(P\d+)@ INDI$', l)
        if m:
            cur = m.group(1); blocks[cur] = []
        elif l.startswith('0 '):
            cur = None
        elif cur:
            blocks[cur].append(l)
    withc = {k for k, v in blocks.items() if any(x.startswith('2 SOUR ') for x in v)}
    sourced = {p['id'] for p in P if p.get('source_ids')}
    print('level-1 "1 SOUR" lines in the whole file  :',
          [ (i+1, l) for i, l in enumerate(L) if l.startswith('1 SOUR') ])
    print('persons with non-empty source_ids         :', len(sourced))
    print('INDI records carrying at least one 2 SOUR :', len(withc))
    invis = sorted(sourced - withc)
    print('SOURCED PERSONS WITH ZERO CITATION        :', len(invis))
    worst = sorted(((len([p for p in P if p['id'] == i][0]['source_ids']), i) for i in invis),
                   reverse=True)[:8]
    for n, i in worst:
        nm = [p for p in P if p['id'] == i][0]['name']
        print('    %-7s %-45s %2d documents, 0 citations' % (i, nm[:45], n))


def fam():
    cur, n, c = None, 0, 0
    for l in L:
        if re.match(r'^0 @F\d+@ FAM', l):
            cur = 1; n += 1
        elif l.startswith('0 '):
            cur = None
        elif cur and re.match(r'^[12] SOUR', l):
            c += 1
    print('FAM records:', n, '| SOUR lines inside FAM records:', c)
    for t in ('parentage', 'marriage'):
        ev = [e for e in E if e.get('type') == t]
        print('  %s events: %d  distinct documents on them: %d  emitted: 0'
              % (t, len(ev), len({s for e in ev for s in (e.get('source_ids') or [])})))


def titl():
    tr = [s for s in S if s['id'] in set(files) and len(coll(s)) > 200]
    print('TITL lines                       :', len(titls))
    print('TITL truncated (ends U+2026)     :', sum(1 for t in titls if t.endswith('\u2026')))
    print('captions >200 chars in the record:', len(tr))
    lost = sum(len(coll(s)) - len(coll(s)[:200].rsplit(' ', 1)[0]) for s in tr)
    print('caption characters discarded     :', lost,
          '(mean %.0f per truncated caption)' % (lost / len(tr)))
    print('longest original caption         :', max(len(coll(s)) for s in S), 'chars')
    print('max emitted TITL value length    :', max(len(t) for t in titls), '(5.5.1 limit 248)')
    print('captions containing \\r \\n or \\t  :',
          sum(1 for s in S if s.get('caption') and re.search(r'[\r\n\t]', s['caption'])))
    print('sources with no caption at all   :', sum(1 for s in S if not s.get('caption')))
    c = collections.Counter(titls)
    dups = {k: v for k, v in c.items() if v > 1}
    print('TITL strings shared by >1 record :', len(dups),
          '(', sum(dups.values()), 'records )')
    for k in dups:
        idx = [i for i, t in enumerate(titls) if t == k]
        a, b = coll(by[files[idx[0]]]), coll(by[files[idx[1]]])
        d = 0
        while d < min(len(a), len(b)) and a[d] == b[d]:
            d += 1
        print('  @S%d@ / @S%d@  cut at char %d, captions first differ at char %d'
              % (idx[0] + 1, idx[1] + 1, len(k) - 1, d))
        print('      ', files[idx[0]])
        print('      ', files[idx[1]])
        print('       A continues:', repr(a[d - 10:d + 40]))
        print('       B continues:', repr(b[d - 10:d + 40]))


def file():
    for label, b in (('record/ (dir of the .ged itself)', 'record'),
                     ('out/', 'out'),
                     ('deploy/main/record/ (dir of the deployed copy)', 'deploy/main/record'),
                     ('deploy/main/ (one level UP from the .ged)', 'deploy/main'),
                     ('deploy/share/', 'deploy/share'),
                     ('repo root', '.')):
        hit = sum(1 for f in files if os.path.exists(os.path.join(b, f)))
        print('  %3d/%d  resolving "2 FILE <id>" against %s' % (hit, len(files), label))
    op = [f for f in files if ':' in f]
    print('FILE values that are opaque ids, not paths :', len(op))
    for f in op[:6]:
        print('     ', f)
    mm = [f for f in files if f.startswith('media/') and not os.path.exists(os.path.join('deploy/main', f))]
    print('media/ paths absent even under deploy/main :', len(mm))
    for f in mm:
        print('     ', f)
    cited = {ptr2[l[7:]] for l in L if l.startswith('2 SOUR ')}
    print('CITED sources whose FILE exists nowhere    :',
          len([c for c in cited if not os.path.exists(os.path.join('deploy/main', c))]))


def form():
    print('"3 FORM" lines (5.5.1 requires one per inline OBJE/FILE):',
          sum(1 for l in L if l.startswith('3 FORM')))
    print('"1 OBJE" lines                                          :',
          sum(1 for l in L if l == '1 OBJE'))
    print('"2 FILE" lines                                          :', len(files))
    i = L.index('1 OBJE')
    print('sample block, lines %d-%d:' % (i, i + 2))
    for j in range(i - 1, i + 2):
        print('  %d: %s' % (j + 1, L[j][:120]))


def fields():
    for k in ('caption', 'repository', 'citation', 'transcription'):
        print('  %3d/%d sources carry a non-empty "%s"' % (sum(1 for s in S if s.get(k)), len(S), k))
    txt = '\n'.join(L)
    for tag in ('1 AUTH', '1 PUBL', '1 REPO', '1 TEXT', '1 ABBR', '1 NOTE',
                '2 PAGE', '2 QUAY', '2 DATA', '2 NOTE'):
        print('  "%s" lines in the .ged: %d' % (tag, len(re.findall('^' + tag + r'\b', txt, re.M))))
    sup = [s for s in S if s.get('superseded_by')]
    print('  sources marked superseded_by, still emitted as live SOUR:', len(sup))
    for s in sup:
        print('     ', s['id'], '->', s['superseded_by'])


def sanity():
    cur, fact, facts = None, None, []
    for i, l in enumerate(L):
        if l.startswith('0 '):
            m = re.match(r'0 @(\w+)@ INDI', l); cur = m.group(1) if m else None; fact = None
        elif re.match(r'^1 (BIRT|DEAT|BURI)$', l):
            fact = {'p': cur, 'tag': l[2:], 'src': []}; facts.append(fact)
        elif l.startswith('1 '):
            fact = None
        elif l.startswith('2 SOUR ') and fact is not None:
            fact['src'].append(l[7:])
    print('BIRT/DEAT/BURI facts in the .ged   :', len(facts))
    print('facts carrying >=1 citation        :', sum(1 for f in facts if f['src']))
    print('total 2 SOUR lines under facts     :', sum(len(f['src']) for f in facts))
    print('facts repeating the same pointer   :', sum(1 for f in facts if len(f['src']) != len(set(f['src']))))
    print('distinct @S@ targets               :', len({s for f in facts for s in f['src']}))
    jf = sum(len(p[k]['sources']) for p in P if not p.get('living')
             for k in ('birth', 'death', 'burial') if p.get(k))
    print('same number derived from persons_joined.json:', jf)


CH = dict(count=count, drop=drop, person=person, fam=fam, titl=titl,
          file=file, form=form, fields=fields, sanity=sanity)
want = sys.argv[1] if len(sys.argv) > 1 else 'all'
for name, fn in CH.items():
    if want in ('all', name):
        print('=' * 72)
        print('==', name)
        print('=' * 72)
        fn()
        print()
