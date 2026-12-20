import json, re, collections, io

G = open('record/hunter-knotts.ged', encoding='utf-8-sig').read().splitlines()
print("ged lines:", len(G))

# --- parse ged into records ---
recs = []   # (xref, tag, [ (lineno, level, tag, val) ])
cur = None
for i, ln in enumerate(G, 1):
    m = re.match(r'^(\d+) (?:(@[^@]+@) )?(\w+)(?: (.*))?$', ln)
    if not m:
        print("UNPARSED", i, repr(ln)); continue
    lvl, xref, tag, val = int(m.group(1)), m.group(2), m.group(3), m.group(4)
    if lvl == 0:
        cur = {'xref': xref, 'tag': tag, 'lines': [], 'start': i}
        recs.append(cur)
    else:
        cur['lines'].append((i, lvl, tag, val))

bytag = collections.Counter(r['tag'] for r in recs)
print("0-level record tags:", dict(bytag))

indi = [r for r in recs if r['tag']=='INDI']
fam  = [r for r in recs if r['tag']=='FAM']
sour = [r for r in recs if r['tag']=='SOUR']
print("INDI",len(indi),"FAM",len(fam),"SOUR",len(sour))

# --- SOUR pointers anywhere ---
ptr_total = 0
indi_with_sour = 0
indi_sour_pairs = set()
sour_referenced = set()
for r in indi:
    ptrs = [ (i,lvl,v) for (i,lvl,t,v) in r['lines'] if t=='SOUR' and v and v.startswith('@') ]
    if ptrs:
        indi_with_sour += 1
    for (i,lvl,v) in ptrs:
        ptr_total += 1
        sour_referenced.add(v)
        indi_sour_pairs.add((r['xref'], v))
print("INDI with >=1 SOUR ptr:", indi_with_sour, "of", len(indi))
print("total SOUR ptrs under INDI:", ptr_total)
print("distinct (INDI,SOUR) pairs:", len(indi_sour_pairs))

fam_sour = 0
for r in fam:
    ptrs = [ v for (i,lvl,t,v) in r['lines'] if t=='SOUR' and v and v.startswith('@') ]
    if ptrs: fam_sour += 1
    for v in ptrs: sour_referenced.add(v)
print("FAM with >=1 SOUR ptr:", fam_sour, "of", len(fam))

all_sour_xrefs = set(r['xref'] for r in sour)
orphans = all_sour_xrefs - sour_referenced
print("SOUR records referenced by nothing:", len(orphans), "of", len(all_sour_xrefs))

# where do the SOUR ptrs sit (parent tag)?
parent_ctx = collections.Counter()
for r in indi:
    stack = {}
    for (i,lvl,t,v) in r['lines']:
        stack[lvl] = t
        if t=='SOUR' and v and v.startswith('@'):
            parent_ctx[stack.get(lvl-1,'INDI')] += 1
print("SOUR ptr parent contexts (INDI):", dict(parent_ctx))
