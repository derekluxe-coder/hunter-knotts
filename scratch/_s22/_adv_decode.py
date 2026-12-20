import os, glob, hashlib
from PIL import Image
files = sorted(glob.glob(r'scratch/_s22/garner_enoch_1812/*.jpg'))
print('count', len(files))
for f in files:
    try:
        im = Image.open(f)
        im.load()
        h = hashlib.md5(open(f,'rb').read()).hexdigest()[:10]
        print(os.path.basename(f), im.size, im.mode, os.path.getsize(f), h)
    except Exception as e:
        print(os.path.basename(f), 'FAIL', e)
