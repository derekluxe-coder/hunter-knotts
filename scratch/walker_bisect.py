import sys, time, subprocess, os
sys.path.insert(0, 'tools')
import browser_worker as bw
from PIL import Image

TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if not os.path.exists(TESS): TESS = "tesseract"

def probe(n):
    url = f"https://www.ancestry.com/imageviewer/collections/1222/images/kyvr_994042-{n:04d}?usePUB=true"
    bw.navigate(url, wait=10); time.sleep(9)
    shot = bw.screenshot(f"ky994042_{n:04d}")
    p = shot['file'] if isinstance(shot, dict) else str(shot)
    im = Image.open(p).convert('L')
    w, h = im.size
    im.crop((0, 0, w, int(h*0.30))).save('scratch/tmp_head.png')
    r = subprocess.run([TESS, 'scratch/tmp_head.png', 'stdout', '--psm', '6'],
                       capture_output=True, text=True)
    txt = ' '.join(r.stdout.split())
    print(f"[{n:04d}] {txt[:220]}")
    return txt

for n in [300, 500, 570, 590, 600]:
    probe(n)
