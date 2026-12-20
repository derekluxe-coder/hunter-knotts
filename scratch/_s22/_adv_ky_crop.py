from PIL import Image

im = Image.open('scratch/_s22/_adv_ky_leaf129.jpg')
W, H = im.size
print('full', im.size)

# Top of page: the first few entries (Rentfroe line sits at y~121-162)
top = im.crop((120, 60, 1560, 320))
top = top.resize((top.width * 3, top.height * 3), Image.LANCZOS)
top.save('scratch/_s22/_adv_ky_p125_top.png')
print('top crop', top.size)

# Just the Rentfroe line, very large
line = im.crop((200, 95, 1100, 185))
line = line.resize((line.width * 5, line.height * 5), Image.LANCZOS)
line.save('scratch/_s22/_adv_ky_p125_line.png')
print('line crop', line.size)

# Bottom of page: the folio number
bot = im.crop((400, H - 320, 1300, H - 40))
bot = bot.resize((bot.width * 3, bot.height * 3), Image.LANCZOS)
bot.save('scratch/_s22/_adv_ky_p125_foot.png')
print('foot crop', bot.size)
