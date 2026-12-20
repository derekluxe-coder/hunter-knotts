# -*- coding: utf-8 -*-
import json, re, io, html
ged = io.open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
srcs = json.load(io.open('record/sources.json', encoding='utf-8'))
titl = [(i+1, l[7:]) for i,l in enumerate(ged) if l.startswith('1 TITL ')]
mism=0; lost=0; nell=0; worst=None
for (ln, emitted), s in zip(titl, srcs):
    full = re.sub(r"[\r\n\t]+"," ", html.unescape(s.get("caption") or s["id"])).strip()
    exp = full[:200].rsplit(" ",1)[0] + "…" if len(full) > 200 else full
    if emitted != exp:
        mism += 1
        if mism<=3: print("MISMATCH", ln, repr(emitted[:80]), "|", repr(exp[:80]))
    if emitted.endswith("…"): nell += 1
    loss = len(full) - len(emitted.rstrip("…"))
    if loss>0:
        lost += loss
        if worst is None or loss>worst[1]: worst=(s['id'],loss,len(full),len(emitted.rstrip("…")),ln)
print("emitted TITL == exact rebuild(html.unescape+200-cut) for", len(titl)-mism, "of", len(titl))
print("truncated (ellipsis) :", nell)
print("characters of caption absent from the .ged :", lost)
print("worst:", worst)
