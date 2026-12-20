import re, collections
P='record/hunter-knotts.ged'
L=open(P,encoding='utf-8-sig').read().replace('\r\n','\n').split('\n')
recs=[];cur=None
defined={}   # xref -> (tag, line)
for i,l in enumerate(L,1):
    m=re.match(r'^0 (?:(@[^@]+@) )?(\w+)\s*$',l)
    if m:
        cur={'x':m.group(1),'t':m.group(2),'line':i,'sub':[]}
        recs.append(cur)
        if m.group(1): defined[m.group(1)]=(m.group(2),i)
    elif cur is not None:
        mm=re.match(r'^(\d+) (\w+)(?: (.*))?$',l)
        if mm: cur['sub'].append((int(mm.group(1)),mm.group(2),mm.group(3)))
# references = any @X@ appearing in a value position (not the record-id position)
refs=collections.Counter()
for i,l in enumerate(L,1):
    if re.match(r'^0 @[^@]+@ ',l): continue
    for x in re.findall(r'@[^@\s]+@',l): refs[x]+=1
byt=collections.Counter(t for x,(t,_) in defined.items())
print('records by type:', dict(collections.Counter(r['t'] for r in recs)))
print('xrefs defined:', len(defined), dict(byt))
unref=[x for x in defined if refs[x]==0]
print('UNREFERENCED total:', len(unref))
print('  by type:', dict(collections.Counter(defined[x][0] for x in unref)))
dang=[x for x in refs if x not in defined]
print('dangling refs:', len(dang), dang[:10])
iso=[(r['x'],r['line'],next((v for lv,t,v in r['sub'] if lv==1 and t=='NAME'),None))
     for r in recs if r['t']=='INDI' and not any(t in ('FAMC','FAMS') for lv,t,v in r['sub'] if lv==1)]
print('floating INDI (no FAMC/FAMS):', len(iso))
for x in iso: print('   ',x)
