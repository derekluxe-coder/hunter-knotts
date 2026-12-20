from PIL import Image
im37 = Image.open('scratch/_s22/_verify_eli/my_91937.jpg')
print('91937 size', im37.size)
W, H = im37.size
im37.resize((W//2, H//2)).save('scratch/_s22/_verify_eli/leaf15_half.png')

im38 = Image.open('scratch/_s22/_verify_eli/my_91938.jpg')
c = im38.crop((1650, 2120, 2150, 2270))
c.resize((c.width*3, c.height*3), Image.LANCZOS).save('scratch/_s22/_verify_eli/pagenum30_x3.png')
print('ok')
