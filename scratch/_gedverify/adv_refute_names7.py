# Adversarial re-verification of finding "names #7" (materiality lens).
# READ-ONLY. Run from repo root: python scratch/_gedverify/adv_refute_names7.py
import re, json, hashlib
GED = 'scratch/_gedverify/_audited_59bd9eb.ged'   # pinned copy of the audited artifact
raw = open(GED, 'rb').read()
print('artifact md5', hashlib.md5(raw).hexdigest(), len(raw), 'bytes')
g = raw.decode('utf-8').split('\n')

print('\n[1] uncertainty notation is PRESERVED verbatim, not dropped')
for i, l in enumerate(g, 1):
    if re.search(r'[\[\]?]', l):
        t = l.split()[1] if len(l.split()) > 1 else ''
        if t in ('NAME', 'PLAC'):
            print('   L%-5d %s' % (i, l))
print('   -> house convention spans NAME and PLAC (and 15 TITL lines); it is systematic.')

print('\n[2] the claimed "four genuine /Knotts/ records" do not exist: there are THREE')
for i, l in enumerate(g, 1):
    if l.startswith('1 NAME') and l.rstrip().endswith('/Knotts/'):
        print('   L%-5d %s' % (i, l))
i = g.index('0 @P0003@ INDI')
print('   P0003, cited as the 4th, is a redaction:')
for j in range(i, i + 3):
    print('   L%-5d %s' % (j + 1, g[j]))

print('\n[3] lineage is carried by XREF, not by surname string -- "does not collate" is inert')
for tag in ('0 @P0024@ INDI', '0 @F0024@ FAM', '0 @F0039@ FAM', '0 @P0196@ INDI'):
    i = g.index(tag); j = i
    while True:
        print('   L%-5d %s' % (j + 1, g[j])); j += 1
        if j >= len(g) or g[j].startswith('0 '): break
    print()
print('   Grover /Knotts/ -> FAMC @F0024@ -> HUSB @P0044@ Joseph /Knott(s)/, WIFE @P0045@.')
print('   P0196 Eliza has NO FAMC: the file asserts no parents for her under any surname.')

print('[4] residual TRUE part: the 839-char name_status is absent and 2 NOTE was available')
p = [x for x in json.load(open('record/persons_joined.json', encoding='utf-8')) if x.get('name_status')]
txt = '\n'.join(g)
for x in p:
    print('   %s %r name_status len=%d  present in .ged: %s'
          % (x['id'], x['name'], len(x['name_status']), x['name_status'][:40] in txt))
print('   NOTE tags in .ged:', len(re.findall(r'^\d+ NOTE\b', txt, re.M)))
h = open('deploy/main/database.html', encoding='utf-8', errors='replace').read()
print('   caveat also ABSENT from the published database.html:',
      'GIVEN NAME DOCUMENTED, SURNAME NOT ESTABLISHED' not in h)
