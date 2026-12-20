# -*- coding: utf-8 -*-
import json, re, io, sys
ged = io.open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
srcs = json.load(io.open('record/sources.json', encoding='utf-8'))

# emitted TITL values in order, with line numbers
titl = [(i+1, l[7:]) for i,l in enumerate(ged) if l.startswith('1 TITL ')]
print("emitted TITL lines:", len(titl), " sources.json entries:", len(srcs))

def build_titl(s):
    t = re.sub(r"[\r\n\t]+", " ", (s.get("caption") or s["id"])).strip()
    if len(t) > 200: t = t[:200].rsplit(" ", 1)[0] + "…"
    return t

mismatch = 0
lost_total = 0
n_ellipsis = 0
n_over200 = 0
worst = None
for (ln, emitted), s in zip(titl, srcs):
    full = re.sub(r"[\r\n\t]+", " ", (s.get("caption") or s["id"])).strip()
    exp = build_titl(s)
    if emitted != exp:
        mismatch += 1
        if mismatch <= 3:
            print("MISMATCH line", ln, "\n  emitted:", repr(emitted[:90]), "\n  expect :", repr(exp[:90]))
    if len(full) > 200: n_over200 += 1
    if emitted.endswith('…'): n_ellipsis += 1
    kept = len(emitted.rstrip('…'))
    loss = len(full) - kept
    if loss > 0:
        lost_total += loss
        if worst is None or loss > worst[1]: worst = (s['id'], loss, len(full), kept, ln)
print("captions >200 chars in sources.json:", n_over200)
print("emitted TITL ending in U+2026 :", n_ellipsis)
print("emitted != rebuilt-from-json   :", mismatch)
print("TOTAL characters in sources.json captions not present in the .ged:", lost_total)
print("worst (id, lost, full_len, kept_len, ged_line):", worst)
