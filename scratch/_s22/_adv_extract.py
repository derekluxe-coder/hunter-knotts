import json, re, io

p = 'scratch/_s22/_adv_alto_0353.xml'
d = json.load(open(p, encoding='utf-8'))
key = list(d.keys())[0]
ft = d[key]['full_text']
print('KEY:', key)
print('FULLTEXT chars:', len(ft))
open('scratch/_s22/_adv_loc_fulltext.txt', 'w', encoding='utf-8').write(ft)

for m in re.finditer(r'[Hh]uts?[oe]n', ft):
    s = max(0, m.start() - 600)
    e = min(len(ft), m.end() + 600)
    print('=' * 70)
    print('MATCH at char', m.start(), repr(m.group(0)))
    print('-' * 70)
    print(ft[s:e])

print('=' * 70)
# count variants
for pat in ['Hutson', 'Hudson', 'Stout', 'Pensions', 'pension']:
    print(pat, '->', len(re.findall(pat, ft)))

# compare to the agent's local file
loc = open('scratch/_s22/inobits/enos_hutson_sentinel_18871026_p1.txt', encoding='utf-8').read()
a = ft.replace('\r\n', '\n').strip()
b = loc.replace('\r\n', '\n').strip()
print('IDENTICAL TO LOCAL FILE:', a == b)
if a != b:
    print('len mine', len(a), 'len local', len(b))
    for i in range(min(len(a), len(b))):
        if a[i] != b[i]:
            print('first diff at', i, repr(a[i-80:i+80]), '||', repr(b[i-80:i+80]))
            break
