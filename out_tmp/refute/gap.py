import numpy as np
from PIL import Image

im = Image.open('scratch/matricula/03160_08_0029.jpg').convert('L')
g = np.asarray(im).astype(np.int16)

# zoom on the right end of the word + the gap + the true neighbour
z = im.crop((2400, 535, 2480, 600)).resize((80 * 8, 65 * 8), Image.NEAREST)
z.save('out_tmp/refute/right_gap_x8.png')

# is 152-168 inside the parchment texture range? sample clean parchment
patch = g[538:602, 2255:2270]          # the left gap, known empty
print("clean parchment patch stats: min=%d p1=%.0f median=%.0f" %
      (patch.min(), np.percentile(patch, 1), np.median(patch)))
strip = g[550:590, 2439:2442]          # the reviewer's alleged 'token' at right k=2..4
print("alleged right token stats:   min=%d p1=%.0f median=%.0f" %
      (strip.min(), np.percentile(strip, 1), np.median(strip)))
real = g[550:590, 2458:2464]           # the genuine neighbouring token
print("genuine neighbour stats:     min=%d p1=%.0f median=%.0f" %
      (real.min(), np.percentile(real, 1), np.median(real)))
