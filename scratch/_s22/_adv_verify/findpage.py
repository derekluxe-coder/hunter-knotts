txt = open('scratch/_s22/_adv_verify/my_djvu.txt', encoding='utf-8', errors='replace').read()
pages = txt.split('\x0c')
print('page count by formfeed:', len(pages))

# locate the STE-STE page and the heading pages
for i, p in enumerate(pages):
    if 'Stephens Felinda' in p:
        print('FELINDA on formfeed-page index', i)
    if 'BOOx PAGE' in p or 'BOOK | PAGE' in p:
        print('HEADING page index', i, '| header line:', [l.strip() for l in p.split('\n') if 'STE' in l or '=' in l][:3])
