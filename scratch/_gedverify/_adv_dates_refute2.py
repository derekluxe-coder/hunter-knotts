import json, re, collections
raw = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
blocks = collections.OrderedDict(); cur = None
for i, ln in enumerate(raw, 1):
    m = re.match(r'^0 @(P\d+)@ INDI$', ln)
    if m: cur = m.group(1); blocks[cur] = []; continue
    if ln.startswith('0 '): cur = None; continue
    if cur: blocks[cur].append(ln)
living = [k for k, v in blocks.items() if '1 NAME Living /Living/' in v]
nonliving = [k for k in blocks if k not in living]
dateless = [k for k in nonliving
            if not any(re.match(r'^1 (BIRT|DEAT|BURI)$', l) for l in blocks[k])]
print('dateless:', len(dateless))
pj = {p['id']: p for p in json.load(open('record/persons_joined.json', encoding='utf-8'))}
for name, rx in [('4-digit anywhere', r'\b\d{4}\b'), ('1500-2029', r'\b(1[5-9]\d\d|20[0-2]\d)\b'),
                 ('3-4 digit', r'\d{3,4}'), ('any digit', r'\d')]:
    R = re.compile(rx)
    n = sum(1 for k in dateless if R.search(pj[k].get('life_string') or ''))
    print(' year-regex', name, '->', n)
ns = [k for k in dateless if not (pj[k].get('life_string') or '').strip()]
print('dateless with EMPTY/missing life_string:', len(ns))
R = re.compile(r'\b(1[5-9]\d\d|20[0-2]\d)\b')
odd = [(k, pj[k].get('name'), pj[k].get('life_string')) for k in dateless
       if (pj[k].get('life_string') or '').strip() and not R.search(pj[k]['life_string'])]
print('life_string present but no in-range 4-digit year:', len(odd))
for o in odd: print('   ', o)

# How many of the 74/75 are MARRIAGE-only or non-vital strings (cannot become BIRT/DEAT/BURI)?
vital_none = []
for k in dateless:
    ls = (pj[k].get('life_string') or '')
    if not R.search(ls): continue
    s = ls.lower()
    # strings whose only dated content is a marriage / residence / "fl." etc.
    if re.match(r'^\s*(m\.|md\.|married)\b', s) or ('m.' in s and not re.search(r'\bb\.|\bd\.|–|-|\bborn\b|\bdied\b', s)):
        vital_none.append((k, pj[k].get('name'), ls))
print('dateless whose life_string is marriage-only (no birth/death):', len(vital_none))
for v in vital_none: print('   ', v)
