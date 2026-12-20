# -*- coding: utf-8 -*-
import json, re, html
GED = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
srcs = json.load(open('record/sources.json', encoding='utf-8'))
for s_ in srcs:
    if s_.get('caption'): s_['caption'] = html.unescape(s_['caption'])
titl = [(i+1, ln[len('1 TITL '):]) for i, ln in enumerate(GED) if ln.startswith('1 TITL ')]
def build_titl(s_):
    t = re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
    return (t[:200].rsplit(" ", 1)[0] + "…") if len(t) > 200 else t
mis = [(l, s_['id']) for (l, got), s_ in zip(titl, srcs) if got != build_titl(s_)]
print('TITL lines differing from fresh render (with html.unescape as build.py does):', len(mis))
for m in mis[:5]: print('  ', m)

disc = trunc = 0; worst = []
for s_ in srcs:
    t = re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
    if len(t) > 200:
        trunc += 1
        cut = t[:200].rsplit(" ", 1)[0] + "…"
        worst.append((len(t) - len(cut), len(t), len(cut), s_['id'])); disc += len(t) - len(cut)
worst.sort(reverse=True)
print('truncated TITLs: %d / %d ; caption chars discarded: %d' % (trunc, len(srcs), disc))
print('ellipsis-terminated TITL lines in the .ged: %d' % sum(1 for l,v in titl if v.endswith('…')))
print('captions already ending in "…" before truncation: %d' %
      sum(1 for s_ in srcs if (s_.get('caption') or '').strip().endswith('…')))
for w in worst[:3]: print('  top loss %d  (caption %d -> TITL %d)  %s' % w)
