from PIL import Image
import numpy as np

held = Image.open('deploy/main/media/130_Henry_Hunter_will_1810_JessamineA304.jpg').convert('L')
hw, hh = held.size
ha = np.asarray(held, dtype=np.float32)
ha = (ha - ha.mean()) / (ha.std() + 1e-6)

page_full = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg').convert('L')

best = None
for scale in [round(0.68 + 0.005 * i, 3) for i in range(15)]:
    pw, ph = int(page_full.width * scale), int(page_full.height * scale)
    page = page_full.resize((pw, ph), Image.LANCZOS)
    pa = np.asarray(page, dtype=np.float32)
    # search only the lower part of the page, coarse then fine
    y0 = int(2400 * scale)
    y1 = min(ph - hh, int(2950 * scale))
    loc = None
    for y in range(y0, y1 + 1, 4):
        for x in range(0, min(pw - hw, int(500 * scale)) + 1, 4):
            sub = pa[y:y + hh, x:x + hw]
            s = sub.std()
            if s < 5:
                continue
            r = float(np.mean(((sub - sub.mean()) / s) * ha))
            if loc is None or r > loc[0]:
                loc = (r, x, y)
    if loc:
        print('scale %.3f -> r=%.4f at (%d,%d)' % (scale, loc[0], loc[1], loc[2]))
        if best is None or loc[0] > best[0]:
            best = (loc[0], scale, loc[1], loc[2])

r, scale, x, y = best
print()
print('BEST r=%.4f scale=%.3f offset=(%d,%d)' % (r, scale, x, y))
pw, ph = int(page_full.width * scale), int(page_full.height * scale)
page = page_full.resize((pw, ph), Image.LANCZOS)
sub = page.crop((x, y, x + hw, y + hh))
sub.save('scratch/_s22/_adv_jess/best_match_region.png')
sa = np.asarray(sub, dtype=np.float32)
hb = np.asarray(held, dtype=np.float32)
print('MAE = %.2f grey levels' % np.mean(np.abs(sa - hb)))
side = Image.new('L', (hw, hh * 2 + 10), 255)
side.paste(held, (0, 0))
side.paste(sub, (0, hh + 10))
side.save('scratch/_s22/_adv_jess/side_by_side.png')
print('wrote side_by_side.png (held on top, freshly fetched page below)')
