import json, re, os
G='record/hunter-knotts.ged'
g=open(G,encoding='utf-8').read(); L=g.split('\n')
print("A. finding's quoted lines, current bytes:")
for n in (10,11,12,13): print("  L%-4d %s"%(n,L[n-1]))
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
liv=[p for p in pj if p.get('living')]
print("B. living full names in the .ged:")
for p in liv: print("   %s %-22r in_ged=%s"%(p['id'],p['name'],p['name'] in g))
print("C. @SUB1@ / @P0001@ cross-links:",
      [l for l in L if re.match(r'^1 SUBM ',l)], "| P0001 body:", L[11:15])
print("D. other in-.ged disclosures of P0001's identity (NOT via SUBM):")
for i,l in enumerate(L,1):
    if 'Derek' in l and i!=11: print("   L%-5d %s"%(i,l[:120]))
print("E. THE PUBLISHED SITE, same deploy root as the .ged:")
for f in ('deploy/main/index.html','deploy/main/database.html'):
    h=open(f,encoding='utf-8').read()
    for p in liv:
        print("   %-28s %-22s count=%d"%(f,p['name'],h.count(p['name'])))
print("F. the project's ACTUAL stated policy, verbatim from the page:")
h=open('deploy/main/index.html',encoding='utf-8').read()
m=re.search(r'"nm": "Jeffrey W\. Hunter".{0,150}',h,re.S)
print("   ",m.group(0))
