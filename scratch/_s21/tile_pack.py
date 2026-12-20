#!/usr/bin/env python3
"""Add a COMPLETE native-resolution tiling of each package image to a review
package, so a verifier that cannot run code can still get to the pixels.

WHY THIS EXISTS, and it is a weakening that is recorded rather than hidden.
The verifier prompt tells the reviewer to cut its own crops with PIL and look at
them. It cannot: the machine's launch guard permits only the Read tool outside
the project root, and a reviewer is deliberately run outside the project root so
that it cannot reach the repo, the answer key, or the commit subjects. Giving it
Bash would let it walk back into the project and read the key, which would void
the decoy silently - the one failure a review cannot survive.

So instead of ME choosing which crops the verifier sees - which would make the
verifier's independence a fiction - the page is tiled EXHAUSTIVELY with overlap
at native resolution and the reviewer chooses which tiles to open. Complete
coverage means no field can be hidden by the choice of crop, and native
resolution means what it can open is what the scan holds. The Read tool still
downsamples anything wider than about 1568 px, so tiles are cut under that.
"""
import os
import sys

from PIL import Image

TILE_W, TILE_H, OVER = 1400, 1000, 200


def tile(src, outdir, stem):
    os.makedirs(outdir, exist_ok=True)
    im = Image.open(src)
    W, H = im.size
    n = 0
    xs = list(range(0, max(1, W - OVER), TILE_W - OVER))
    ys = list(range(0, max(1, H - OVER), TILE_H - OVER))
    for iy, y in enumerate(ys):
        for ix, x in enumerate(xs):
            x2, y2 = min(x + TILE_W, W), min(y + TILE_H, H)
            if x2 - x < 200 or y2 - y < 200:
                continue
            name = "%s_r%dc%d.jpg" % (stem, iy + 1, ix + 1)
            im.crop((x, y, x2, y2)).save(os.path.join(outdir, name), quality=95)
            n += 1
    return n, len(ys), len(xs), (W, H)


if __name__ == "__main__":
    pack = sys.argv[1]
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    folder = os.path.join(root, "out", "_tmp", "review", pack)
    media = os.path.join(folder, "media")
    tdir = os.path.join(media, "tiles")
    lines = []
    for f in sorted(os.listdir(media)):
        if not f.lower().endswith((".jpg", ".png")):
            continue
        stem = os.path.splitext(f)[0]
        n, rows, cols, size = tile(os.path.join(media, f), tdir, stem)
        lines.append("  %s is %d x %d px. media/tiles/ holds %d overlapping "
                     "tiles of it at NATIVE resolution, named %s_r<row>c<col>.jpg, "
                     "rows 1-%d top to bottom and columns 1-%d left to right, "
                     "each 1400 x 1000 px with 200 px of overlap so no field "
                     "falls on a seam."
                     % (f, size[0], size[1], n, stem, rows, cols))
        print(f, "->", n, "tiles")
    note = (
        "\n\nHOW TO GET TO THE PIXELS IN THIS PACKAGE. You cannot run code here: "
        "this session is deliberately started outside the project so you cannot "
        "reach the repository, and the machine's guard therefore allows you only "
        "the Read tool. Reading a whole page shows it to you shrunk, which is not "
        "good enough to check a digit. So every page has been tiled for you:\n"
        + "\n".join(lines) +
        "\nThe tiling is EXHAUSTIVE and was not chosen by anyone - open whichever "
        "tiles you need, and open more than one if a field sits near an edge. "
        "If after opening the tiles a character still will not resolve, say so "
        "and use CANNOT TELL. Do not issue a verdict you did not look at.\n")
    p = os.path.join(folder, "prompt.txt")
    open(p, "a", encoding="utf-8").write(note)
    print("prompt extended:", p)
