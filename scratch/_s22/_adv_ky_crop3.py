from PIL import Image

im = Image.open('scratch/_s22/_adv_ky_leaf129.jpg')
# djvu coords for 'Tredtr,' = 637,263,779,226  -> x 637-779, y 226-263
w = im.crop((600, 205, 850, 280))
w = w.resize((w.width * 9, w.height * 9), Image.LANCZOS)
w.save('scratch/_s22/_adv_ky_treder2.png')
print('crop', w.size)

# whole Levy Reynolds line
ln = im.crop((110, 205, 1150, 280))
ln = ln.resize((ln.width * 4, ln.height * 4), Image.LANCZOS)
ln.save('scratch/_s22/_adv_ky_levyline.png')
print('crop', ln.size)
