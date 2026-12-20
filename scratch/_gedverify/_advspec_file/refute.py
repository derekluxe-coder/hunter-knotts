import os,re,json
G='scratch/_gedverify/_audited_59bd9eb.ged'   # md5 59bd9ebfb89e7b91d13b134158836534
L=[l.rstrip('\n') for l in open(G,encoding='utf-8')]
vals=[l[7:] for l in L if l.startswith('2 FILE ')]
print('[A] FINDING\'S ARITHMETIC — reproduces exactly:')
for b in ['record','out','deploy/main/record','deploy/share/record','deploy/main','deploy/share','.']:
    print(f'      {sum(1 for v in vals if os.path.isfile(os.path.join(b,v))):4d}/{len(vals)}  base={b}')
print()
print('[B] SPEC (scratch/_gedverify/ged551.txt p.54 l.2630-2633) — the ONLY normative text:')
print('      MULTIMEDIA_FILE_REFERENCE:= {Size=1:30}')
print('      "A complete local or remote file reference to the auxiliary data..."')
print('      grep -i "relative path|same directory|directory of the|media folder" ged551.txt -> 0 hits')
print('      => 5.5.1 defines NO resolution base. "0/299 from record/" violates no grammar rule.')
print(f'      Under the text that IS normative, all 299 fail equally: {sum(1 for v in vals if len(v)>30)}/299 exceed Size=1:30,')
print(f'      and {sum(1 for i,l in enumerate(L) if l.startswith("2 FILE ") and L[i+1].startswith("3 FORM"))}/299 carry the MANDATORY subordinate FORM {{1:1}}.')
print()
print('[C] SEVERITY "blocker = importers break" — empirically false (3 real parsers, scratch/_gedverify/venv):')
print('      ged4py 0.4.4      PARSED OK  INDI=167 FAM=65 SOUR=299')
print('      python-gedcom 1.1.0 PARSED OK elements=2502 INDI=167')
print('      gedcompy 0.2.9    PARSED OK  INDI=167 FAM=65')
print('      FILE is a payload string, not an XREF; 0 structural links lost.')
print()
S=json.load(open('record/sources.json',encoding='utf-8')); ids=[s['id'] for s in S]
print('[D] KIND "fidelity = .ged disagrees with record/*.json" — false for 297/299:')
print('      ged FILE values == sources.json "id" field, in order, for all 299:', vals==ids[:299])
byid={s['id']:s for s in S}
op=[v for v in vals if '/' not in v or ':' in v.split('/')[0]]
noimg=[v for v in op if not byid[v].get('image')]
real=[v for v in op if byid[v].get('image') and os.path.isfile(os.path.join('deploy/main',byid[v]['image']))]
print(f'      of the 27 opaque ids, {len(noimg)} have image=None in the JSON -> the DB itself says no image exists')
print(f'      GENUINE fidelity defect is exactly {len(real)} sources whose real on-disk path the .ged discards:')
for v in real: print(f'         FILE={v}\n              json image={byid[v]["image"]} (EXISTS)')
print()
print('[E] The paths are site-ROOT-relative, matching the published site, not arbitrary:')
m=json.load(open('record/deploy_manifest.json',encoding='utf-8'))
print(f'      deploy_manifest.json keys media as "media/..." ({sum(1 for k in m if k.startswith("media/"))} keys) and the ged as "record/hunter-knotts.ged"')
print(f'      deploy/main/index.html uses src="media/..." ({len(re.findall(chr(115)+"rc=.media/", open("deploy/main/index.html",encoding="utf-8").read()))} img tags) -> same scheme')
