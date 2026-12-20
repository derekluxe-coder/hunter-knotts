# -*- coding: utf-8 -*-
import json, re, html
srcs = json.load(open('record/sources.json', encoding='utf-8'))
for s_ in srcs:
    if s_.get('caption'): s_['caption'] = html.unescape(s_['caption'])
def titl(s_):
    t = re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
    return (t[:200].rsplit(" ", 1)[0] + "…") if len(t) > 200 else t
# Does the surviving 200-char TITL still carry an archival locator?
LOC = re.compile(r"\b(p\.?\s?\d|page\s?\d|roll\s?\d|book\s+[A-Z0-9]|vol\.|volume|no\.\s?\d|NARA|county|Co\.|parish|census|ED\s?\d|certificate|district|archives|FHL|film|W\.\d|item\b|Will Book|Deed Book|entry)\b", re.I)
YEAR = re.compile(r"\b1[5-9]\d\d\b|\b20[0-2]\d\b")
hit = sum(1 for s_ in srcs if LOC.search(titl(s_)))
both = sum(1 for s_ in srcs if LOC.search(titl(s_)) and YEAR.search(titl(s_)))
print('TITLs (of %d) retaining an archival locator word: %d' % (len(srcs), hit))
print('TITLs retaining BOTH a locator and a 4-digit year: %d' % both)
# how many source ids/filenames themselves encode locus
fn = sum(1 for s_ in srcs if YEAR.search(s_['id']))
print('source FILE paths whose own filename carries a year: %d' % fn)
print()
for s_ in srcs[:0]: pass
# sample 3 truncated TITLs verbatim
n=0
for s_ in srcs:
    t = titl(s_)
    if t.endswith('…') and LOC.search(t) and n < 3:
        n += 1; print('---', s_['id']); print(t)
