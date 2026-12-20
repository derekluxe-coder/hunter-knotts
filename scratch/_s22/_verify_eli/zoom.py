from PIL import Image
im = Image.open('scratch/_s22/_verify_eli/my_91938.jpg')
# Eli Hatton line, located from the half-scale view at approx y=778 (half) -> 1556 (full)
box = (1420, 1500, 2360, 1600)
c = im.crop(box)
c.resize((c.width*4, c.height*4), Image.LANCZOS).save('scratch/_s22/_verify_eli/zoom_hatton_x4.png')
# wider block: the whole "8-" day through day 9 heading
box2 = (1420, 1130, 2380, 1800)
c2 = im.crop(box2)
c2.resize((int(c2.width*2.2), int(c2.height*2.2)), Image.LANCZOS).save('scratch/_s22/_verify_eli/zoom_day8_block.png')
# page number 30 at foot of right page
box3 = (1700, 2130, 2100, 2260)
c3 = im.crop(box3)
c3.resize((c3.width*3, c3.height*3), Image.LANCZOS).save('scratch/_s22/_verify_eli/zoom_pagenum30.png')
print('ok')
