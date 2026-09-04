import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw
bw.navigate("https://www.ancestry.com/imageviewer/collections/1222/images/kyvr_994042-0590?usePUB=true", wait=14)
time.sleep(12)
