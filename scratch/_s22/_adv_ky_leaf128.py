import re

src = open('scratch/_s22/_adv_ky.xml', encoding='utf-8', errors='replace').read()
objs = re.split(r'(?=<OBJECT )', src)

for idx in (128, 129, 130):
    o = objs[idx]
    pn = re.search(r'<PARAM name="PAGE" value="([^"]+)"', o)
    words = re.findall(r'<WORD [^>]*>([^<]*)</WORD>', o)
    print('=== block', idx, 'PAGE', pn.group(1) if pn else None, 'words', len(words))
    print('  FIRST 12:', ' '.join(words[:12]))
    print('  LAST  12:', ' '.join(words[-12:]))

# coordinates of the Rentfroe line on leaf 129 so we can crop precisely
o = objs[129]
for m in re.finditer(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', o):
    if 'Rentfroe' in m.group(2) or 'Hunter' in m.group(2):
        print('WORD', m.group(2), 'coords', m.group(1))
