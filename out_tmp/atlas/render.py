import fitz

doc = fitz.open("c1880_14.pdf")
for idx in (24, 25, 26, 27):
    p = doc[idx]
    r = p.rect
    # top-left quadrant-ish crop: first columns + row labels, top 60% of page
    clip = fitz.Rect(r.x0, r.y0, r.x0 + r.width * 0.55, r.y0 + r.height * 0.62)
    pix = p.get_pixmap(matrix=fitz.Matrix(4, 4), clip=clip)
    pix.save("p%d_left.png" % idx)
    print(idx, pix.width, pix.height)
