import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

url = "https://www.ancestry.com/imageviewer/collections/1222/images/KYVR_7020657-2144?usePUB=true"
print(bw.navigate(url, wait=15))
time.sleep(15)
txt = str(bw.read_text("body", limit=8000))
print(txt[:3000])
