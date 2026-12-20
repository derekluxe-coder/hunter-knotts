from PIL import Image
im = Image.open('scratch/_s22/_verify_eli/my_91938.jpg')
W, H = im.size
print('size', W, H)
# downscaled whole page for orientation
im.resize((W//2, H//2)).save('scratch/_s22/_verify_eli/whole_half.png')
# right half (likely printed page 30)
im.crop((W//2, 0, W, H)).save('scratch/_s22/_verify_eli/right_half.png')
im.crop((0, 0, W//2, H)).save('scratch/_s22/_verify_eli/left_half.png')
print('done')
