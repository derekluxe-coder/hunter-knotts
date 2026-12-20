from PIL import Image
import numpy as np

held = Image.open('deploy/main/media/131_Jessamine_WillBookA_p33_full.jpg').convert('L')
page = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg').convert('L')
print('held131', held.size, 'fetched L33', page.size)

resized = page.resize(held.size, Image.LANCZOS)
a = np.asarray(held, dtype=np.float32)
b = np.asarray(resized, dtype=np.float32)
r = np.corrcoef(a.ravel(), b.ravel())[0, 1]
print('pearson r (whole page, no offset) = %.5f' % r)
print('MAE = %.2f grey levels' % np.mean(np.abs(a - b)))
print('pct within 12 levels = %.2f%%' % (100.0 * np.mean(np.abs(a - b) <= 12)))

side = Image.new('L', (held.width * 2 + 12, held.height), 255)
side.paste(held, (0, 0))
side.paste(resized, (held.width + 12, 0))
side.save('scratch/_s22/_adv_jess/side131.png')
print('wrote side131.png (held media/131 left, fetched L33 right)')
