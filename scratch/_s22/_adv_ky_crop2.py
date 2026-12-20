import re
from PIL import Image

im = Image.open('scratch/_s22/_adv_ky_leaf129.jpg')
W, H = im.size

src = open('scratch/_s22/_adv_ky.xml', encoding='utf-8', errors='replace').read()
objs = re.split(r'(?=<OBJECT )', src)
o = objs[129]

# find coords for the 'Tredtr' token and the footer token
for m in re.finditer(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', o):
    t = m.group(2)
    if 'Tred' in t or '125' in t or 'Levy' in t:
        print('TOKEN', repr(t), 'coords', m.group(1))

# zoom the Treder word: coords reported below
word = im.crop((560, 255, 900, 330))
word = word.resize((word.width * 8, word.height * 8), Image.LANCZOS)
word.save('scratch/_s22/_adv_ky_treder.png')
print('treder crop', word.size)

foot = im.crop((600, H - 260, 1100, H - 60))
foot = foot.resize((foot.width * 4, foot.height * 4), Image.LANCZOS)
foot.save('scratch/_s22/_adv_ky_foot2.png')
print('foot crop', foot.size)
