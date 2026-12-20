import json,re,unicodedata,collections
raw=open('record/hunter-knotts.ged','rb').read()
txt=raw.decode('utf-8')
lines=txt.split('\n')
print('decode: OK, lines=',len(lines))

byTag=collections.defaultdict(list)
for i,l in enumerate(lines,1):
    m=re.match(r'^(\d) (?:@[^@]+@ )?(\w+)(?: (.*))?$',l)
    if m and m.group(3): byTag[m.group(2)].append((i,m.group(3)))

print('\n--- per-tag non-ASCII and normalization ---')
nfc_bad=[]
for tag,vals in sorted(byTag.items()):
    na=[(i,v) for i,v in vals if any(ord(c)>127 for c in v)]
    if not na: continue
    nnfc=[(i,v) for i,v in na if unicodedata.normalize('NFC',v)!=v]
    print('  %-5s values=%4d non-ascii=%4d NOT-NFC=%d'%(tag,len(vals),len(na),len(nnfc)))
    nfc_bad+= [(tag,i,v) for i,v in nnfc]
print('\nTOTAL values not in NFC:',len(nfc_bad))
for t,i,v in nfc_bad[:20]:
    print('   line',i,t,repr(v[:80]))
    print('      non-ascii cps:',[hex(ord(c)) for c in v if ord(c)>127][:12])

comb=[]
for i,l in enumerate(lines,1):
    for c in l:
        if unicodedata.combining(c):
            comb.append((i,hex(ord(c)),l[:90])); break
print('\nlines containing a COMBINING mark:',len(comb))
for c in comb[:10]: print('   ',c)

print('\nU+FFFD replacement chars:',txt.count(chr(0xFFFD)))
moji=[(i,l) for i,l in enumerate(lines,1) if re.search('[ÃÂ][-¿©®¼½¾]',l)]
print('mojibake signature (C3/C2 + continuation byte as chars):',len(moji))
for i,l in moji[:8]: print('   line',i,repr(l[:100]))

cps=collections.Counter(c for c in txt if ord(c)>127)
print('\ndistinct non-ASCII codepoints:',len(cps))
for c,n in cps.most_common():
    print('   U+%04X %-38s x%-5d %s'%(ord(c),unicodedata.name(c,'?'),n,repr(c)))
