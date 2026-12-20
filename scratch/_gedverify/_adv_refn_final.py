import re,json
G='record/hunter-knotts.ged'
g=open(G,encoding='utf-8').read()
print("[1] tag counts:", {t:len(re.findall(r'^[0-9]+ '+t+r'\b',g,re.M)) for t in ('REFN','RIN','CHAN','DATE')})
print("[2] line 8 :", repr(g.split('\n')[7]))
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
w=sum(1 for r in pj if r.get('ahn'))
print(f"[3] persons_joined: {len(pj)} total, {w} WITH ahn, {len(pj)-w} with ahn==[] (no ahnentafel number exists)")
