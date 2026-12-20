import json, os
from collections import defaultdict
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(WS, "scratch", "flashcards", "deck.json"),
                  encoding="utf-8"))
cs = d["cards"]
bysrc = defaultdict(list)
for c in cs:
    bysrc[c["source"]["recorded_path"]].append(c["region_native"])

tot_img = tot_cov = 0
tot_bytes = 0
print("%-66s %10s %9s %7s" % ("source", "img px", "cov px", "pct"))
for s, regs in sorted(bysrc.items()):
    p = os.path.join(WS, s.replace("/", os.sep))
    if not os.path.exists(p):
        print("MISSING ON DISK:", s)
        continue
    im = Image.open(p)
    W, H = im.size
    m = np.zeros((H, W), dtype=bool)
    for r in regs:
        if not r:
            m[:, :] = True
            continue
        x, y, w, h = r
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), W - x), min(int(h), H - y)
        m[y:y + h, x:x + w] = True
    cov = int(m.sum())
    tot_img += W * H
    tot_cov += cov
    tot_bytes += os.path.getsize(p)
    print("%-66s %10d %9d %6.3f%%" % (s[-66:], W * H, cov, 100.0 * cov / (W * H)))
print()
print("distinct source files used by shipped cards:", len(bysrc))
print("TOTAL source pixels %d ; covered by verified crops %d ; %.3f%%"
      % (tot_img, tot_cov, 100.0 * tot_cov / tot_img))
print("total bytes of those source files: %.1f MB" % (tot_bytes / 1e6))
