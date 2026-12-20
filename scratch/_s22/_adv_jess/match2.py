from PIL import Image
import numpy as np

held = Image.open('deploy/main/media/130_Henry_Hunter_will_1810_JessamineA304.jpg').convert('L')
page_full = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg').convert('L')
hw, hh = held.size
ha = np.asarray(held, dtype=np.float32)
ha = (ha - ha.mean()) / (ha.std() + 1e-6)

results = []
for scale in [round(0.60 + 0.02 * i, 2) for i in range(31)]:
    pw, ph = int(page_full.width * scale), int(page_full.height * scale)
    page = page_full.resize((pw, ph), Image.LANCZOS)
    pa = np.asarray(page, dtype=np.float32)
    if ph < hh or pw < hw:
        continue
    best = None
    for y in range(0, ph - hh + 1, 6):
        for x in range(0, pw - hw + 1, 6):
            sub = pa[y:y + hh, x:x + hw]
            s = sub.std()
            if s < 5:
                continue
            sn = (sub - sub.mean()) / (s + 1e-6)
            r = float(np.mean(sn * ha))
            if best is None or r > best[0]:
                best = (r, x, y)
    if best:
        results.append((best[0], scale, best[1], best[2]))
        print('scale %.2f  best r=%.4f at (%d,%d)' % (scale, best[0], best[1], best[2]))

results.sort(reverse=True)
print()
print('TOP:', results[:3])
r, scale, x, y = results[0]
pw, ph = int(page_full.width * scale), int(page_full.height * scale)
page = page_full.resize((pw, ph), Image.LANCZOS)
sub = page.crop((x, y, x + hw, y + hh))
sub.save('scratch/_s22/_adv_jess/best_match_region.png')
print('BEST scale=%.2f r=%.4f offset=(%d,%d) -> saved best_match_region.png' % (scale, r, x, y))
print('in original page pixels: x=%d y=%d w=%d h=%d' %
      (x / scale, y / scale, hw / scale, hh / scale))
