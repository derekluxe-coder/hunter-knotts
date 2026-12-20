# -*- coding: utf-8 -*-
import json, re, sys, collections
GED = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
srcs = json.load(open('record/sources.json', encoding='utf-8'))

# 1. tag tally at every level
tags = collections.Counter()
for ln in GED:
    if not ln.strip(): continue
    parts = ln.split(' ')
    lvl = parts[0]
    rest = parts[1:]
    if rest and rest[0].startswith('@'):
        t = rest[1] if len(rest) > 1 else ''
    else:
        t = rest[0] if rest else ''
    tags[t] += 1
print('=== tags of interest ===')
for t in ('CONC','CONT','REPO','PAGE','TEXT','AUTH','PUBL','NOTE','TITL','SOUR','OBJE','FILE','FORM','MEDI'):
    print('%-5s %d' % (t, tags[t]))

# 2. TITL lines: how many end with the ellipsis char build.py appends
titl = [(i+1, ln[len('1 TITL '):]) for i, ln in enumerate(GED) if ln.startswith('1 TITL ')]
print('\n=== TITL ===')
print('TITL count', len(titl))
ell = [(i,v) for i,v in titl if v.endswith('…')]
print('ending in U+2026 ellipsis:', len(ell))
print('ending in ASCII "...":', sum(1 for i,v in titl if v.endswith('...')))
print('longest TITL value chars:', max(len(v) for i,v in titl))
print('longest full line bytes:', max(len(ln.encode('utf-8')) for ln in GED))

# 3. reproduce build.py truncation and measure discarded chars
def norm(s_):
    return re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
disc = 0; trunc = 0; worst = []
for s_ in srcs:
    t = norm(s_)
    if len(t) > 200:
        trunc += 1
        cut = t[:200].rsplit(" ", 1)[0] + "…"
        loss = len(t) - len(cut)
        disc += loss
        worst.append((loss, len(t), len(cut), s_['id']))
worst.sort(reverse=True)
print('\n=== caption truncation (recomputed from sources.json) ===')
print('sources:', len(srcs), 'truncated:', trunc, 'caption chars discarded:', disc)
for w in worst[:3]: print('  loss %d  caption %d -> titl %d  %s' % w)

# 4. other fields dropped
cit = [s_.get('citation') for s_ in srcs if s_.get('citation')]
tr  = [s_.get('transcription') for s_ in srcs if s_.get('transcription')]
rep = [s_.get('repository') for s_ in srcs if s_.get('repository')]
ver = [s_.get('verified_against_image') for s_ in srcs if s_.get('verified_against_image')]
print('\n=== fields present in sources.json, absent from .ged ===')
print('citations %d (%d chars); transcriptions %d (%d chars); repository strings %d (%d distinct); verified_against_image %d'
      % (len(cit), sum(map(len,cit)), len(tr), sum(map(len,tr)), len(rep), len(set(rep)), len(ver)))
for f in ('citation','transcription','repository','verified_against_image'):
    print('  "%s" appears verbatim in .ged? ' % f, end='')
    g = '\n'.join(GED)
    hits = sum(1 for s_ in srcs if s_.get(f) and s_[f][:60] in g)
    print(hits, 'of', sum(1 for s_ in srcs if s_.get(f)))
