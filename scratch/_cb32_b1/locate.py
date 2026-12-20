import sys
from PIL import Image, ImageDraw
def grid(img, box, out, step=50):
    im = Image.open(img).convert("RGB").crop(box); d = ImageDraw.Draw(im)
    x0, y0 = box[0], box[1]
    for gx in range((x0//step+1)*step, box[2], step):
        d.line([(gx-x0, 0), (gx-x0, 8)], fill="red"); d.text((gx-x0+1, 9), str(gx), fill="red")
    for gy in range((y0//step+1)*step, box[3], step):
        d.line([(0, gy-y0), (8, gy-y0)], fill="blue"); d.text((10, gy-y0-5), str(gy), fill="blue")
    im.save(out)
M301 = "deploy/main/media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg"
M304 = "deploy/main/media/304_Mechenried_marriages_1721-22_03159_04_0023.jpg"
M294 = "deploy/main/media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg"
grid(M301, (560, 560, 1060, 800), "scratch/_cb32_b1/preview/loc301.png")
grid(M304, (1900, 0, 2500, 250), "scratch/_cb32_b1/preview/loc304.png")
grid(M294, (1500, 840, 1900, 1000), "scratch/_cb32_b1/preview/loc294.png", step=25)
print("ok")
grid(M304, (60, 1950, 1500, 2554), "scratch/_cb32_b1/preview/loc304b.png", step=50)
grid(M294, (380, 1940, 1000, 2220), "scratch/_cb32_b1/preview/loc294b.png", step=20)
