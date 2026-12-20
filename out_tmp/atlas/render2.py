import fitz

doc = fitz.open("c1880_14.pdf")
p = doc[24]
r = p.rect
# full width, rows band covering header + rows 1-15
clip = fitz.Rect(r.x0 + r.width * 0.15, r.y0 + r.height * 0.12, r.x1, r.y0 + r.height * 0.50)
pix = p.get_pixmap(matrix=fitz.Matrix(4.5, 4.5), clip=clip)
pix.save("p24_band.png")
print(pix.width, pix.height)
