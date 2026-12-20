import re

src = open('scratch/_s22/_adv_ky.xml', encoding='utf-8', errors='replace').read()

# Split into OBJECT blocks (one per scanned leaf)
objs = re.split(r'(?=<OBJECT )', src)
print('object blocks:', len(objs))

target = 'Rentfroe'
for idx, o in enumerate(objs):
    if target in o:
        m = re.search(r'usemap="([^"]+)"', o)
        w = re.search(r'width="(\d+)"', o)
        h = re.search(r'height="(\d+)"', o)
        pn = re.search(r'<PARAM name="PAGE" value="([^"]+)"', o)
        print('--- block index', idx)
        print('usemap =', m.group(1) if m else None)
        print('PAGE param =', pn.group(1) if pn else None)
        print('img w/h =', w.group(1) if w else None, h.group(1) if h else None)
        # all word tokens on this leaf, in order
        words = re.findall(r'<WORD [^>]*>([^<]*)</WORD>', o)
        print('word count on leaf:', len(words))
        print('FIRST 25 WORDS:', ' '.join(words[:25]))
        print('LAST 25 WORDS :', ' '.join(words[-25:]))
        # locate the Rentfroe token position
        for i, wd in enumerate(words):
            if 'Rentfroe' in wd:
                print('Rentfroe at word index', i, 'context:', ' '.join(words[max(0, i - 12):i + 14]))
