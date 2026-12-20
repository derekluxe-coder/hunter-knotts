import json,re
srcs=json.load(open('record/sources.json',encoding='utf-8'))
b={s['id']:s for s in srcs}
lines=open('scratch/_gedverify/_audited_59bd9eb.ged',encoding='utf-8').read().split('\n')
recs=[]
for i,L in enumerate(lines):
    if re.match(r'^0 @S\d+@ SOUR$',L):
        recs.append((lines[i+1][7:], lines[i+3][7:]))
# How many truncated TITLs survive as pure CAPTURE/READ lab-metadata prefix?
lab=0; capt=0
for titl,fil in recs:
    if not titl.endswith('…'): continue
    if re.match(r'^(CAPTURED|READ|RE-?READ|RECAPTURED)\b',titl): lab+=1
    if titl.startswith('CAPTURED'): capt+=1
print('truncated TITLs beginning with a capture/read lab prefix:',lab,'of',sum(1 for t,_ in recs if t.endswith('…')))
print('  ...beginning with "CAPTURED":',capt)
# does the surviving TITL still name a place/date/doc type?
print()
for titl,fil in recs[:0]: pass
# sample 6 truncated
n=0
for titl,fil in recs:
    if titl.endswith('…') and titl.startswith('CAPTURED'):
        print('FILE',fil); print('  TITL:',titl[:150]); 
        cap=re.sub(r'[\r\n\t]+',' ',b[fil]['caption']).strip()
        print('  NEXT 160 DROPPED:',cap[200:360])
        n+=1
        if n>=4: break
