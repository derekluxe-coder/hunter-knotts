from PIL import Image
im = Image.open('scratch/_s22/_adv_crop_hutson.jpg')
print('orig', im.size, im.mode)
im2 = im.convert('L').resize((im.width * 4, im.height * 4), Image.LANCZOS)
im2.save('scratch/_s22/_adv_crop_hutson_x4.png')
print('x4', im2.size)
