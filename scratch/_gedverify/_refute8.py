import json,os,re
g=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
s=json.load(open('record/sources.json',encoding='utf-8'))
xr={f"@S{i+1}@":x['id'] for i,x in enumerate(s)}
print("[1] artifact:", len(g)-1,"lines,",os.path.getsize('record/hunter-knotts.ged'),"bytes;",
      sum(1 for l in g if l.startswith('0 @S')),"SOUR,",sum(1 for l in g if l.endswith(' INDI')),"INDI")
print("[2] image vs id across sources.json:",
      {k:v for k,v in sorted(__import__('collections').Counter(
        ('no image key' if 'image' not in x else 'image null' if x['image'] is None
         else 'image==id' if x['image']==x['id'] else 'image!=id') for x in s).items())})
print("[3] the two disputed FILE lines:")
for n in (1989,2157): print("    ",n,":",g[n-1])
print("[4] are the captured images named anywhere in the .ged?")
for tgt in ['media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg',
            'media/305_Stephens_Harry_1957_Indiana_death_certificate.jpg']:
    for i,l in enumerate(g,1):
        if l=='2 FILE '+tgt: print("     line",i,":",l)
print("[5] fact-level citations (2 SOUR) to placeholder vs real-image records:")
cited=set(re.findall(r'^2 SOUR (@S\d+@)$','\n'.join(g),re.M))
for want in ['fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index','media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg',
             'ancestry:60716-harry-stephens-1957-death','media/305_Stephens_Harry_1957_Indiana_death_certificate.jpg']:
    k=[a for a,b in xr.items() if b==want][0]
    print(f"     {k:7s} cited_by_a_fact={k in cited}  {want[:52]}")
print("[6] FILE refs resolving relative to each .ged copy's own dir (GEDCOM 5.5.1 rule):")
for ged in ['record/hunter-knotts.ged','out/hunter-knotts.ged','deploy/main/record/hunter-knotts.ged','deploy/share/record/hunter-knotts.ged']:
    d=os.path.dirname(ged); t=o=0
    for l in open(ged,encoding='utf-8'):
        if l.startswith('2 FILE '):
            t+=1; o+= os.path.exists(os.path.join(d,l[7:].strip()))
    print(f"     {o}/{t}  {ged}")
print("[7] FORM subordinate to FILE (required by 5.5.1 embedded OBJE):",
      sum(1 for l in g if l.startswith('3 FORM') or l=='2 FORM'), "found")
