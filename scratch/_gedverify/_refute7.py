import re, collections, sys
p = sys.argv[1] if len(sys.argv)>1 else 'record/hunter-knotts.ged'
L = open(p, encoding='utf-8-sig').read().split('\n')
defined = {}          # xref -> (line, tag)
referenced = collections.Counter()
recs=[]; cur=None
for i,l in enumerate(L,1):
    if not l.strip(): continue
    m = re.match(r'^(\d+) (@[^@]+@) (\w+)\s*$', l)   # 0-level record with xref
    if m and m.group(1)=='0':
        defined[m.group(2)] = (i, m.group(3))
        cur = {'x':m.group(2),'t':m.group(3),'line':i,'sub':[]}
        recs.append(cur); continue
    m0 = re.match(r'^0 (\w+)', l)
    if m0:
        cur = {'x':None,'t':m0.group(1),'line':i,'sub':[]}; recs.append(cur); continue
    # any pointer value anywhere
    mv = re.match(r'^(\d+) (\w+)(?: (.*))?$', l)
    if mv and cur is not None:
        lvl,tag,val = int(mv.group(1)), mv.group(2), mv.group(3)
        if lvl==1: cur['sub'].append((tag,val))
        if val and re.fullmatch(r'@[^@]+@', val.strip()):
            referenced[val.strip()] += 1

print('total 0-level records:', len(recs))
print('defined xrefs:', len(defined))
byt = collections.Counter(t for (_,t) in defined.values())
print('defined by tag:', dict(byt))
unref = [x for x in defined if referenced[x]==0]
print('UNREFERENCED xrefs:', len(unref))
print('unref by tag:', dict(collections.Counter(defined[x][1] for x in unref)))
dangling = [x for x in referenced if x not in defined]
print('DANGLING pointers:', len(dangling), dangling[:10])

iso=[]
for r in recs:
    if r['t']!='INDI': continue
    tags=[t for t,_ in r['sub']]
    if 'FAMC' not in tags and 'FAMS' not in tags:
        nm = dict(r['sub']).get('NAME')
        iso.append((r['x'], r['line'], nm))
print('floating INDI (no FAMC, no FAMS):', len(iso))
for x in iso: print('   ', x)
