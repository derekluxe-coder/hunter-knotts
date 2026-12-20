import json,re,hashlib
G='record/hunter-knotts.ged'
g=open(G,encoding='utf-8').read()
print('md5',hashlib.md5(open(G,'rb').read()).hexdigest(),'lines',g.count('\n'))
print('--- A. finding reproduces mechanically ---')
for i,l in enumerate(g.split('\n'),1):
    if re.match(r'^1 NAME .*/[^/]*[\[\]()?][^/]*/$',l): print('  L%d %s'%(i,l))
print('  NOTE tags anywhere:',len(re.findall(r'^\d NOTE\b',g,re.M)))
print('--- B. sub-claim "four genuine /Knotts/ records incl. P0003" ---')
kn=[(i,l) for i,l in enumerate(g.split('\n'),1) if l.endswith('/Knotts/')]
print('  /Knotts/ NAME lines:',len(kn),[i for i,_ in kn])
print('  P0003 actual line 22:',repr(g.split('\n')[21]))
print('--- C. "caveat is dropped" vs record\'s own instruction ---')
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
ns=[x for x in pj if x.get('name_status')][0]
print('  name_status says:',ns['name_status'][ns['name_status'].find('The bracket'):][:96])
print('  .ged surname slot:',repr([l for l in g.split("\n") if 'Sherry?' in l][0]))
print('  bracket+? present in .ged:', '/[Sherry?]/' in g)
print('--- D. is NOTE-dropping names-specific? ---')
tot=sum(len(s) for x in pj for s in (x.get('notes') or []))
print('  persons w/ notes: %d/%d  note chars dropped: %d  name_status chars: %d (%.1f%%)'
      %(sum(1 for x in pj if x.get('notes')),len(pj),tot,len(ns['name_status']),100*len(ns['name_status'])/(tot+len(ns['name_status']))))
print('--- E. GEDCOM 5.5.1 Appendix A: are these chars legal in NAME_TEXT? ---')
R=[(0x21,0x22),(0x24,0x2F),(0x3A,0x3F),(0x5B,0x5E),(0x60,0x60),(0x7B,0x7E),(0x80,0xFE)]
for c in '()[]?':
    print('   %r %s otherchar=%s  -> legal'%(c,hex(ord(c)),any(a<=ord(c)<=b for a,b in R)))
