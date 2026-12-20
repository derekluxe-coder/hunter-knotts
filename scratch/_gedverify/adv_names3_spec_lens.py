# ADVERSARIAL re-verification of finding "names #3" under the SPEC lens.
import json,re,hashlib
G='record/hunter-knotts.ged'
raw=open(G,'rb').read()
print('md5',hashlib.md5(raw).hexdigest(),'lines',raw.count(b'\n')+ (0 if raw.endswith(b'\n') else 1))
g=raw.decode('utf-8').split('\n')

print('\n--- A. the 9 lines exist exactly as claimed ---')
nine=[(i,l) for i,l in enumerate(g,1) if l.startswith('1 NAME') and re.search(r'n[eé]e',l) and '(' not in l]
for i,l in nine: print(' L%-4d %s'%(i,l))
print(' count =',len(nine),' lines =',[i for i,_ in nine])

print('\n--- B. FIDELITY test: does the .ged disagree with record/*.json? ---')
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
cur=None; exact=0; living=0; mism=[]
for i,l in enumerate(g,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1); continue
    if l.startswith('1 NAME ') and cur:
        v=l[7:]
        if v=='Living /Living/': living+=1; cur=None; continue
        flat=v.replace('/','')
        (mism.append((i,cur,flat,pj[cur]['name'])) if flat!=pj[cur]['name'] else None)
        exact += flat==pj[cur]['name']
        cur=None
print(' NAME values that round-trip BYTE-EXACT to persons_joined.json["name"]:',exact)
print(' Living-suppressed:',living,'  mismatches:',len(mism))
for r in mism: print('  MISMATCH',r)
print(' -> of the 9 nee names, mismatching:',[m for m in mism if 'n\u00e9e' in m[2] or 'n\u00e9e' in m[3]] or 'NONE')

print('\n--- C. does the DATABASE hold a separate married/maiden surname the .ged dropped? ---')
ps=json.load(open('record/persons.json',encoding='utf-8'))
keys=set()
for p in ps: keys|=set(p)
print(' every key in persons.json:',sorted(keys))
for p in ps:
    if (p.get('name') or '').startswith('Kunigunda'):
        print(' sample record name field ->',repr(p['name']),' (one flat string; no maiden/married/surname field)')

print('\n--- D. SPEC: are SURN/GIVN required by 5.5.1? ---')
s=open('scratch/_gedverify/_indep_spec.txt',encoding='utf-8').read()  # extracted from gedcom.io PDF this session
i=s.find('PERSONAL_NAME_STRUCTURE:=')
print(s[i:i+260].replace('\n',' | '))
j=s.find('The NPFX, GIVN, NICK')
print(' SPEC TEXT:',s[j:j+330].replace('\n',' '))
k=s.find('NAME_TEXT:=')
print(' SPEC TEXT:',s[k:k+110].replace('\n',' | '))

print('\n--- E. tag counts ---')
t=open(G,encoding='utf-8').read()
print({x:len(re.findall(r'^\d %s\b'%x,t,re.M)) for x in ('SURN','GIVN','NICK','NSFX','NPFX','SPFX','NOTE','TYPE')})
print(' comma-bearing 1 NAME lines:',len([l for l in g if l.startswith('1 NAME') and ',' in l]))
