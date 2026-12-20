import json, re, html
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
src=json.load(open('record/sources.json',encoding='utf-8'))
for s in src:
    if s.get('caption'): s['caption']=html.unescape(s['caption'])
by_id={s['id']:s for s in src}
blocks=[];cur=None
for i,ln in enumerate(G):
    m=re.match(r'^0 (@S\d+@) SOUR$',ln)
    if m: cur={'xref':m.group(1),'titl':None,'file':None,'line':i+1};blocks.append(cur);continue
    if cur is not None and ln.startswith('0 '): cur=None
    if cur is not None:
        if ln.startswith('1 TITL '): cur['titl']=ln[7:];cur['tl']=i+1
        if ln.startswith('2 FILE '): cur['file']=ln[7:]
mm=0;lost=0;L=[]
for b in blocks:
    s=by_id[b['file']]
    t=re.sub(r"[\r\n\t]+"," ",(s.get('caption') or s['id'])).strip()
    full=len(t)
    trunc = len(t)>200
    if trunc: t=t[:200].rsplit(" ",1)[0]+"…"
    if t!=b['titl']:
        mm+=1
        if mm<=2: print("MISMATCH",b['file'],"\n  ged :",repr(b['titl'][:120]),"\n  calc:",repr(t[:120]))
    if trunc:
        kept=len(b['titl'])-1          # drop the ellipsis char
        lost+=full-kept; L.append((full-kept,full,len(b['titl']),b['file']))
print("SOUR blocks",len(blocks),"| TITL ending '…':",sum(1 for b in blocks if b['titl'].endswith('…')))
print("recomputed TITL != ged TITL:",mm)
print("TOTAL caption chars discarded:",lost)
L.sort(reverse=True)
for x in L[:3]: print("  worst:",x)
