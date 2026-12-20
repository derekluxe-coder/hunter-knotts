import re

raw = open('scratch/_s22/_adv_verify/my_djvu.xml', encoding='utf-8', errors='replace').read()
# split on <OBJECT ...> which delimits pages in djvu xml
parts = re.split(r'<OBJECT\b', raw)
print('object count:', len(parts) - 1)

targets = ['Felinda', 'STE', 'WAD', 'BOOx', 'PAGE']
for i, p in enumerate(parts[1:]):
    # page file name attribute
    m = re.search(r'usemap="([^"]+)"', p)
    words = re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)
    joined = ' '.join(words)
    if 'Felinda' in joined:
        print('--- FELINDA page object idx', i, 'usemap', m.group(1) if m else None)
        print('    first words:', words[:14])
    if 'BOOx' in joined or ('BOOK' in joined and 'PAGE' in joined and 'DECEASED' in joined):
        print('--- HEADING page object idx', i, 'usemap', m.group(1) if m else None)
        print('    first words:', words[:26])
