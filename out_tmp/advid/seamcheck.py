import numpy as np
from PIL import Image

pages = [
    ('390', 'snap/main/media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg'),
    ('391', 'snap/main/media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg'),
    ('392', 'snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p306_heirs_signature_probate.jpg'),
]

for tag, p in pages:
    a = np.asarray(Image.open(p).convert('L'), dtype=float)
    h, w = a.shape
    core = a[:, int(0.12 * w):int(0.88 * w)]
    ink = (core < 128).sum(axis=1)
    thr = max(3.0, ink.max() * 0.08)
    on = ink > thr
    bands = []
    s = None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        if (not v) and s is not None:
            if (i - s) > 8:
                bands.append((s, i))
            s = None
    if s is not None:
        bands.append((s, len(on)))
    cent = np.array([(b + e) / 2.0 for b, e in bands])
    if len(cent) < 3:
        print(tag, 'too few bands', len(cent))
        continue
    gaps = np.diff(cent)
    med = float(np.median(gaps))
    print(tag, 'lines=', len(bands), 'median gap=%.1f' % med,
          'min=%.1f max=%.1f' % (gaps.min(), gaps.max()))
    big = [(int(cent[i]), round(float(g), 1)) for i, g in enumerate(gaps) if g > 1.6 * med]
    print('   gaps over 1.6x median at y:', big)
    # row-to-row correlation discontinuity (stitch seam detector)
    rows = a[:, int(0.15 * w):int(0.85 * w)]
    d = np.abs(np.diff(rows, axis=0)).mean(axis=1)
    mu, sd = d.mean(), d.std()
    spikes = [(int(i), round(float((d[i] - mu) / sd), 1)) for i in np.argsort(d)[-8:] if (d[i] - mu) / sd > 6]
    print('   row-difference spikes (z over 6):', sorted(spikes))
