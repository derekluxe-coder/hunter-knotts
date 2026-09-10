from PIL import Image
import numpy as np

def rulemask(a, thr=170, runlen=50):
    darkpx = a < thr
    mask = np.zeros_like(darkpx)
    for y in range(a.shape[0]):
        row = darkpx[y]; x = 0
        while x < len(row):
            if row[x]:
                x2 = x
                while x2 < len(row) and row[x2]: x2 += 1
                if x2 - x >= runlen: mask[y, x:x2] = True
                x = x2
            else: x += 1
    for x in range(a.shape[1]):
        col = darkpx[:, x]; y = 0
        while y < len(col):
            if col[y]:
                y2 = y
                while y2 < len(col) and col[y2]: y2 += 1
                if y2 - y >= runlen: mask[y:y2, x] = True
                y = y2
            else: y += 1
    grown = mask.copy()
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            grown |= np.roll(np.roll(mask, dy, 0), dx, 1)
    return grown

def asciimap(name, inkthr=235, heavythr=170, cols=104, rows=26):
    a = np.array(Image.open(name).convert('L')).astype(float)
    ruled = rulemask(a)
    H, W = a.shape
    print(f'=== {name}  {W}x{H}  ink<{inkthr}; @=darkest #=dark +germ ==mid :=palest; R=rule ===')
    print('cols: each col = %.1f px' % (W / cols))
    hdr = '     ' + ''.join(str(int(c * (W / cols) / 100) % 10) for c in range(cols))
    print(hdr)
    for r in range(rows):
        y0, y1 = H * r // rows, H * (r + 1) // rows
        line = ''
        for c in range(cols):
            x0, x1 = W * c // cols, W * (c + 1) // cols
            blk = a[y0:y1, x0:x1]; msk = ruled[y0:y1, x0:x1]
            vals = blk[~msk]
            if vals.size == 0:
                line += 'R'; continue
            mn = vals.min()
            if mn < heavythr: ch = '@'
            elif mn < 195: ch = '#'
            elif mn < 210: ch = '+'
            elif mn < 222: ch = '='
            elif mn < inkthr: ch = ':'
            else: ch = ' '
            line += ch
        print(f'{H * r // rows:4d} {line}')

for f in ['t1.jpg', 'c1.jpg', 'c2.jpg', 'c3.jpg']:
    asciimap(f)
    print()
