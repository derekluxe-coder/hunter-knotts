import os,re,json,glob
H=r'[HIlFP][ul1][nu][tcf][ceo][rn]'   # OCR-tolerant Hunter
pats={
 'THOMAS_HUNTER': r'Th(?:o|os|omas)\w{0,4}\.?\s{1,4}'+H,
 'HUNTER_THOMAS': H+r'\s{0,3},\s{0,3}Th(?:o|os|omas)',
 'RICHMOND_HUNTER': r'Rich(?:mond|d|\.)\w{0,3}\s{1,4}'+H,
 'HUNTER_RICHMOND': H+r'\s{0,3},\s{0,3}Rich',
 'RENFRO': r'R[ea]n[tf]{1,2}ro|R[ea]n[tf]f?r[oa]w?e?',
 'MASTIN_H': r'Ma[rs]tin\s{1,4}'+H,
 'ATHA_H': r'Ath[ay]\s{0,4}\w{0,3}'+H+r'|'+H+r'\s{0,3},\s{0,3}Ath',
 'ENOCH_H': r'Enoch\s{1,4}'+H+r'|'+H+r'\s{0,3},\s{0,3}Enoch',
 'JESSA_H': r'Jess[ae]\s{1,4}'+H,
 'NATHAN_H': r'Nath\w{0,4}\s{1,4}'+H+r'|'+H+r'\s{0,3},\s{0,3}Nath',
 'MOSES_H': r'Moses\s{1,4}'+H+r'|'+H+r'\s{0,3},\s{0,3}Moses',
 'SAMUEL_H_SR': r'Sam\w{0,3}\.?\s{1,4}'+H+r'[^\n]{0,12}(?:Sen|Sr)',
}
files=sorted(glob.glob('corpus/*.txt'))
cand=json.load(open('cand.json'))
res={k:[] for k in pats}
for f in files:
    ident=os.path.basename(f)[:-4]
    d=open(f,encoding='utf-8',errors='replace').read()
    hasJ = re.search(r'Jessamine|Jessarnine|Jessaraine',d) is not None
    hasM = re.search(r'Madison',d) is not None
    for k,p in pats.items():
        for m in re.finditer(p,d):
            a=max(0,m.start()-200); b=min(len(d),m.end()+200)
            res[k].append((ident, m.start(), re.sub(r'\s+',' ',d[a:b]), hasJ, hasM))
o=open('scan_report.txt','w',encoding='utf-8')
for k in pats:
    v=res[k]
    o.write('\n\n################ %s  (%d hits across %d items)\n'%(k,len(v),len(set(x[0] for x in v))))
    for ident,off,ctx,hj,hm in v[:200]:
        t=cand.get(ident,('?','?','?'))
        o.write('\n-- %s [%s] (J=%s,M=%s)\n   TITLE: %s (%s)\n   %s\n'%(ident,off,hj,hm,t[0][:95],t[1],ctx))
o.close()
print({k:len(v) for k,v in res.items()})
print('items scanned', len(files))
