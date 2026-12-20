import json, re
G=[l for l in open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')]
src=json.load(open('record/sources.json',encoding='utf-8'))
by_id={s['id']:s for s in src}

# walk 0 @Sn@ SOUR blocks -> (titl, file)
blocks=[]; cur=None
for i,ln in enumerate(G):
    m=re.match(r'^0 (@S\d+@) SOUR$',ln)
    if m: cur={'xref':m.group(1),'line':i+1,'titl':None,'file':None}; blocks.append(cur); continue
    if cur is not None and ln.startswith('0 '): cur=None
    if cur is not None:
        if ln.startswith('1 TITL '): cur['titl']=ln[7:]; cur['titl_line']=i+1
        if ln.startswith('2 FILE '): cur['file']=ln[7:]
print("SOUR blocks:", len(blocks))

ell=[b for b in blocks if b['titl'].endswith('…')]
print("TITL ending in U+2026 ellipsis:", len(ell))

# recompute build.py transform and compare byte-for-byte
mismatch=0; lost=0; losses=[]
for b in blocks:
    s=by_id.get(b['file'])
    if s is None: print("NO SOURCE JSON for", b['file']); continue
    t=re.sub(r"[\r\n\t]+"," ",(s.get('caption') or s['id'])).strip()
    full=len(t)
    if len(t)>200: t=t[:200].rsplit(" ",1)[0]+"…"
    if t!=b['titl']: mismatch+=1; print("MISMATCH", b['file'])
    d=full-(len(b['titl'])-1) if b['titl'].endswith('…') else 0
    if d>0: lost+=d; losses.append((d,full,len(b['titl']),b['file']))
print("recomputed TITL != file TITL:", mismatch)
print("caption chars discarded (full - kept):", lost)
losses.sort(reverse=True)
print("top 5 losses (lost, caption_len, titl_len, id):")
for x in losses[:5]: print("   ",x)

# other dropped fields
def chars(k):
    n=0; c=0
    for s in src:
        v=s.get(k)
        if isinstance(v,str) and v.strip(): n+=1; c+=len(v)
    return n,c
for k in ['citation','transcription','repository','verified_against_image']:
    n,c=chars(k); print(f"{k}: {n} non-empty, {c} chars")
reps=set(s.get('repository') for s in src if isinstance(s.get('repository'),str) and s['repository'].strip())
print("distinct repository strings:", len(reps))
