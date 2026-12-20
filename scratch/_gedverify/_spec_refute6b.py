# -*- coding: utf-8 -*-
import json, re
GED = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
srcs = json.load(open('record/sources.json', encoding='utf-8'))
titl = [(i+1, ln[len('1 TITL '):]) for i, ln in enumerate(GED) if ln.startswith('1 TITL ')]
def build_titl(s_):
    t = re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
    if len(t) > 200: t = t[:200].rsplit(" ", 1)[0] + "…"
    return t
mismatch = 0
for (lineno, got), s_ in zip(titl, srcs):
    want = build_titl(s_)
    if got != want:
        mismatch += 1
        if mismatch <= 6:
            print('LINE %d  %s' % (lineno, s_['id']))
            print('   ged : %r' % got[:120])
            print('   json: %r' % want[:120])
print('TITL lines differing from a fresh render of sources.json:', mismatch, 'of', len(titl))
