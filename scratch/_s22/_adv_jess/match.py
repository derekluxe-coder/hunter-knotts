from PIL import Image, ImageChops
import numpy as np

held = Image.open('deploy/main/media/130_Henry_Hunter_will_1810_JessamineA304.jpg').convert('L')
page = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg').convert('L')
hw, hh = held.size
print('held', held.size, 'page', page.size)

ha = np.asarray(held, dtype=np.float32)
pa = np.asarray(page, dtype=np.float32)

best = None
# coarse scan then fine
for step, xr, yr in ((8, range(0, 700, 8), range(2300, 3000, 8)),):
    for y in yr:
        if y + hh > pa.shape[0]:
            continue
        for x in xr:
            if x + hw > pa.shape[1]:
                continue
            sub = pa[y:y + hh, x:x + hw]
            d = float(np.mean(np.abs(sub - ha)))
            if best is None or d < best[0]:
                best = (d, x, y)
print('coarse best MAE=%.3f at x=%d y=%d' % best)

d0, bx, by = best
for y in range(by - 10, by + 11):
    for x in range(bx - 10, bx + 11):
        if y < 0 or x < 0 or y + hh > pa.shape[0] or x + hw > pa.shape[1]:
            continue
        sub = pa[y:y + hh, x:x + hw]
        d = float(np.mean(np.abs(sub - ha)))
        if d < best[0]:
            best = (d, x, y)
print('fine  best MAE=%.3f at x=%d y=%d' % best)

d, bx, by = best
sub = page.crop((bx, by, bx + hw, by + hh))
sub.save('scratch/_s22/_adv_jess/page_matchregion.png')
sa = np.asarray(sub, dtype=np.float32)
corr = np.corrcoef(sa.ravel(), ha.ravel())[0, 1]
print('pearson r = %.5f' % corr)
print('pct pixels within 12 levels: %.2f%%' % (100.0 * np.mean(np.abs(sa - ha) <= 12)))
diff = ImageChops.difference(sub, held)
print('diff extrema', diff.getextrema())
diff.point(lambda v: min(255, v * 4)).save('scratch/_s22/_adv_jess/diffmap.png')
