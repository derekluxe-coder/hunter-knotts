# ovcrop.py - cut a box given in OVERVIEW coordinates from the NATIVE frame.
# Overviews were made as: right page = crop(w*0.50,0,w,h) ; left page = crop(0,0,w*0.52,h)
# then resized to 1500 wide.  This maps overview px -> native px and cuts at a scale.
import sys, json
from PIL import Image


def geom(frame, side):
    im = Image.open('scratch/jess_pr_HI_img%03d.jpg' % frame)
    w, h = im.size
    if side == 'R':
        box = (int(w * 0.50), 0, w, h)
    else:
        box = (0, 0, int(w * 0.52), h)
    cw = box[2] - box[0]
    s = 1500.0 / cw
    return im, box, s


def to_native(frame, side, ovbox):
    im, box, s = geom(frame, side)
    x0 = box[0] + ovbox[0] / s
    y0 = box[1] + ovbox[1] / s
    x1 = box[0] + ovbox[2] / s
    y1 = box[1] + ovbox[3] / s
    return im, (int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)))


def cut(frame, side, ovbox, out, scale=2.0, maxw=1500):
    im, nb = to_native(frame, side, ovbox)
    c = im.crop(nb)
    tw = int(c.width * scale)
    if tw > maxw:
        scale = maxw / float(c.width)
        tw = maxw
    c = c.resize((tw, int(c.height * scale)), Image.LANCZOS)
    c.save(out, quality=95)
    return nb, c.size


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    for s in spec:
        nb, sz = cut(s['frame'], s['side'], s['ov'], s['out'], s.get('scale', 2.0))
        region = '%d,%d,%d,%d' % (nb[0], nb[1], nb[2] - nb[0], nb[3] - nb[1])
        print('%-44s native_region=%-24s out=%s' % (s['out'], region, sz))
