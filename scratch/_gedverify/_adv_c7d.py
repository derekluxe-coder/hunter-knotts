import json,re,html
GED='scratch/_gedverify/audited.ged'
L=open(GED,encoding='utf-8').read().split('\n')
S=json.load(open('record/sources.json',encoding='utf-8'))
by={s['id']:s for s in S}
print('2 SOUR citation-pointer lines:',sum(1 for l in L if l.startswith('2 SOUR ')))
print('lines containing CONC or CONT:',sum(1 for l in L if re.match(r'^\d+ (CONC|CONT)\b',l)))
print()
# is TITL just a truncated caption?
coll=lambda s: re.sub(r'[\r\n\t]+',' ',s).strip()
recs=[];i=0
while i<len(L):
    m=re.match(r'^0 @S(\d+)@ SOUR$',L[i])
    if m:
        t=f=None;j=i+1
        while j<len(L) and not L[j].startswith('0 '):
            if L[j].startswith('1 TITL '): t=L[j][7:]
            if L[j].startswith('2 FILE '): f=L[j][7:]
            j+=1
        recs.append((int(m.group(1)),i+1,t,f)); i=j
    else: i+=1
trunc=pref=other=0
for n,ln,t,f in recs:
    cap=coll(html.unescape(by[f].get('caption') or f))
    if t==cap: pref+=1
    elif t.endswith('…') and cap.startswith(t[:-1]): trunc+=1
    else:
        other+=1
        if other<=3: print('OTHER S%d: cap=%r ttl=%r'%(n,cap[:80],t[:80]))
print('TITL == caption verbatim      :',pref)
print('TITL == caption truncated + U+2026:',trunc)
print('TITL neither                  :',other)
print()
# the two quoted examples
for mid in ('media/130',):
    hit=[s for s in S if s['id'].startswith(mid)]
    for s in hit[:1]:
        print(s['id']); print('  citation  :',(s.get('citation') or '')[:220]); print('  repository:',(s.get('repository') or '')[:220])
print()
rep=[s for s in S if 'Diözesanarchiv Würzburg' in (s.get('repository') or '') and '03168' in (s.get('repository') or '')]
print('repositories matching the quoted Wuerzburg/03168 string:',len(rep))
if rep: print('  ',rep[0]['id'],'->',rep[0]['repository'][:220])
print()
s299=by['media/393_Mechenried_baptisms_folio17_1752_KASPAR_BRUENNER_baptism.jpg']
print('@S299@ source id:',s299['id'])
print('  caption   :',coll(html.unescape(s299['caption']))[:400])
print('  citation  :',(s299.get('citation') or 'NONE')[:300])
print('  repository:',(s299.get('repository') or 'NONE')[:300])
