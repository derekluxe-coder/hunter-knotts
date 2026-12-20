import json, re, collections
J = json.load(open('record/persons_joined.json', encoding='utf-8'))
S = json.load(open('record/sources.json', encoding='utf-8'))
srcmap = {s['id']: f"@S{i+1}@" for i,s in enumerate(S)}

# record links, expressed in GED xref space
rec_links = set()
for p in J:
    for sid in p.get('source_ids') or []:
        rec_links.add((f"@{p['id']}@", srcmap[sid]))
print("record links (xref space):", len(rec_links))

# ged links
G = open('record/hunter-knotts.ged', encoding='utf-8-sig').read().splitlines()
ged_links=set(); cur=None; stack={}
indi_all=[]; indi_sour=collections.defaultdict(set)
for ln in G:
    m=re.match(r'^(\d+) (?:(@[^@]+@) )?(\w+)(?: (.*))?$', ln)
    lvl,xref,tag,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    if lvl==0:
        cur=(xref,tag)
        if tag=='INDI': indi_all.append(xref)
    stack[lvl]=tag
    if tag=='SOUR' and val and val.startswith('@') and cur and cur[1]=='INDI':
        ged_links.add((cur[0], val)); indi_sour[cur[0]].add(val)
print("ged links:", len(ged_links))
print("ged links NOT in record:", len(ged_links-rec_links), sorted(ged_links-rec_links)[:5])
dropped = rec_links - ged_links
print("record links NOT in ged (DROPPED):", len(dropped))
print("drop rate: %.1f%%" % (100*len(dropped)/len(rec_links)))

# unsourced INDI
unsourced = [x for x in indi_all if x not in indi_sour]
print()
print("INDI total:",len(indi_all),"with SOUR:",len(indi_sour),"without:",len(unsourced))
byid = {f"@{p['id']}@":p for p in J}
u_sourced_true = [x for x in unsourced if byid[x].get('sourced') is True]
u_with_ids     = [x for x in unsourced if byid[x].get('source_ids')]
print("unsourced-in-ged but sourced=true in record:", len(u_sourced_true))
print("unsourced-in-ged but has >=1 source_id in record:", len(u_with_ids))
print("sample:", [(x, byid[x].get('sourced'), len(byid[x].get('source_ids') or [])) for x in u_with_ids[:6]])

# living suppressed
liv=[p for p in J if p.get('living')]
print()
print("living/suppressed persons:", len(liv), [p['id'] for p in liv])
print("  their record source_ids total:", sum(len(p.get('source_ids') or []) for p in liv))
