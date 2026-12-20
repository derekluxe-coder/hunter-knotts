import re, io, os
src = r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
L = open(src, encoding='utf-8').read().split('\n')
# Remove ONLY the characters NAME_TEXT excludes (commas, digits, parens, brackets, quotes)
out = []
for l in L:
    if l.startswith('1 NAME '):
        v = l[7:]
        v2 = re.sub(r'[,0-9\[\]()"\']', '', v)
        v2 = re.sub(r'\s+', ' ', v2).strip()
        l = '1 NAME ' + v2
    out.append(l)
p = r'C:\users\derek\hunter-knotts\scratch\_gedverify\_refute4\nocommas.ged'
open(p, 'w', encoding='utf-8', newline='').write('\n'.join(out))
print('wrote', p)
