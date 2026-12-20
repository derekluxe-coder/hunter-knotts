import re,json
h=open('out/index.html',encoding='utf-8').read()
# per-person doc counts from the HTML cards
cards=re.findall(r'<article class="card">.*?</article>',h,re.S)
html_docs={}
for c in cards:
    m=re.search(r'· (P\d{4})</div>',c)
    if not m: continue
    html_docs[m.group(1)]=len(re.findall(r'<a class="th"',c))
print('HTML person cards:',len(html_docs),' with >=1 doc thumbnail:',len([k for k,v in html_docs.items() if v]))
G=open('scratch/_gedverify/audited.ged',encoding='utf-8').read();L=G.split('\n')
ctx=None;ged_docs={}
for l in L:
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: ctx=m.group(1); ged_docs.setdefault(ctx,0); continue
    if l.startswith('0 '): ctx=None; continue
    if ctx and re.match(r'^[12] SOUR @',l): ged_docs[ctx]+=1
print('GED INDI:',len(ged_docs),' with >=1 SOUR:',len([k for k,v in ged_docs.items() if v]))
both=[k for k in html_docs if html_docs[k]>0 and ged_docs.get(k,0)==0]
print('persons the HTML shows documents for but the GED shows NONE:',len(both))
print('  sample:',both[:6])
print('\nP0006 block in the .ged:')
i=L.index('0 @P0006@ INDI')
for n in range(i,i+8):
    if L[n].startswith('0 ') and n>i: break
    print('  line',n+1,'|',L[n])
print('  HTML doc thumbnails for P0006:',html_docs.get('P0006'))
