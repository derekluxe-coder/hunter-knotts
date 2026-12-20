from PIL import Image

date = Image.open('scratch/_s22/_adv_crop_date.jpg').convert('L')
ctrl = Image.open('scratch/_s22/_adv_whole.jpg').convert('L')

# scale both to the same text height-ish, stack vertically
f = 8
d2 = date.resize((date.width * f, date.height * f), Image.LANCZOS)
c2 = ctrl.resize((int(ctrl.width * f * 0.55), int(ctrl.height * f * 0.55)), Image.LANCZOS)

w = max(d2.width, c2.width)
canvas = Image.new('L', (w, d2.height + c2.height + 30), 255)
canvas.paste(d2, (0, 0))
canvas.paste(c2, (0, d2.height + 30))
canvas.save('scratch/_s22/_adv_digit_compare.png')
print('saved', canvas.size)
