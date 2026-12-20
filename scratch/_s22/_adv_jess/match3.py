from PIL import Image
import numpy as np


def rows(img):
    a = 255.0 - np.asarray(img.convert('L'), dtype=np.float32)
    a[a < 60] = 0.0
    return a.sum(axis=1), a.sum(axis=0)


held = Image.open('deploy/main/media/130_Henry_Hunter_will_1810_JessamineA304.jpg')
hr, hc = rows(held)
print('HELD size', held.size)


def linebands(prof, thresh_frac=0.12):
    t = prof.max() * thresh_frac
    on = prof > t
    bands, s = [], None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if i - s >= 3:
                bands.append((s, i))
            s = None
    if s is not None:
        bands.append((s, len(on)))
    return bands


hb = linebands(hr)
print('HELD text line bands (y0,y1,height):')
for a, b in hb:
    print('   ', a, b, b - a)
if len(hb) > 1:
    pitch_h = np.mean(np.diff([a for a, b in hb]))
    print('HELD mean line pitch = %.2f px' % pitch_h)

page = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg')
# Hunter block region on the page, read off the earlier crops
sub = page.crop((150, 2500, 2318, 2960))
pr, pc = rows(sub)
pb = linebands(pr)
print()
print('PAGE (crop y2500-2960) text line bands:')
for a, b in pb:
    print('   ', a + 2500, b + 2500, b - a)
if len(pb) > 1:
    pitch_p = np.mean(np.diff([a for a, b in pb]))
    print('PAGE mean line pitch = %.2f px' % pitch_p)
    print()
    print('SCALE held/page = %.4f' % (pitch_h / pitch_p))

# horizontal extent of the longest Hunter line in each
print()
print('HELD ink column extent: first=%d last=%d width=%d' %
      (np.argmax(hc > hc.max() * 0.02),
       len(hc) - 1 - np.argmax(hc[::-1] > hc.max() * 0.02),
       held.size[0]))
