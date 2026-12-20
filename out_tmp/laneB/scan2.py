import re,glob,os
H=r'[HIlFP][ul1][nu][tcf][ceo][rn]'
targets=['kentuckyhistoryo00batt','cu31924052729112','kentuckyhistoryo00perr','biographicalcycl00chic',
'collinshistorica01coll','collinshistorica02coll','collinshistoricav01coll','collinshistoricav02coll',
'glimpsesofhistor00dorr','filsonclubpubli00clubgoog','filsonclubpubli01clubgoog','kentuckyrecordse0001arde',
'historicalsketch00colluoft','parkofkentucky1700gumn']
o=open('scan2.txt','w',encoding='utf-8')
for t in targets:
    p='corpus/%s.txt'%t
    if not os.path.exists(p): o.write('MISSING '+t+'\n'); continue
    d=open(p,encoding='utf-8',errors='replace').read()
    o.write('\n\n==================== %s  (%d chars)\n'%(t,len(d)))
    # 1) Hunter within 600 chars of Jessamine
    for m in re.finditer(r'Jessa\w{1,6}e',d):
        w=d[max(0,m.start()-700):m.end()+700]
        if re.search(H,w):
            o.write('\n  [JESSAMINE+HUNTER @%d] %s\n'%(m.start(), re.sub(r'\s+',' ',w)))
    # 2) Thomas Hunter / Richmond Hunter anywhere
    for lab,pat in [('THOS-H',r'Th(?:o|os|omas)\w{0,4}\.?\s{1,4}'+H),
                    ('RICH-H',r'Rich(?:mond|d|\.)\w{0,3}\s{1,4}'+H),
                    ('RENFRO',r'R[ea]n[tf]{1,2}r[oa]w?e?'),
                    ('H-FAMILY',H+r'[^\n]{0,40}(?:brother|son of|father of)')]:
        for m in re.finditer(pat,d):
            w=d[max(0,m.start()-300):m.end()+300]
            o.write('\n  [%s @%d] %s\n'%(lab,m.start(), re.sub(r'\s+',' ',w)))
o.close()
print('bytes', os.path.getsize('scan2.txt'))
