"""Navigate the Vol A-C viewer to a frame and read the written page numbers.

Aim by render and eye, never by arithmetic (operating note, 18 Sep): the frame
is CHOSEN by estimate but CONFIRMED by looking at the page's own numbering.
"""
import os
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

MEDIA = "004818849"
frame = int(sys.argv[1])
tag = sys.argv[2] if len(sys.argv) > 2 else f"f{frame:05d}"

url = f"https://www.ancestry.com/imageviewer/collections/9066/images/{MEDIA}_{frame:05d}"
bw.navigate(url, wait=14)
time.sleep(9)

for attempt in range(5):
    try:
        info = bw.evaluate("""(function(){
          var imgs=[];
          document.querySelectorAll('img').forEach(function(i){
            if (i.naturalWidth>300) imgs.push({w:i.naturalWidth,h:i.naturalHeight,src:(i.src||'').slice(0,110)});
          });
          var cv=[];
          document.querySelectorAll('canvas').forEach(function(c){ cv.push({w:c.width,h:c.height}); });
          return {url: location.href, imgs: imgs.slice(0,6), canvases: cv.slice(0,6),
                  text: (document.body.innerText||'').slice(0,400)};
        })()""")
        break
    except Exception as exc:
        print("retry", attempt, type(exc).__name__)
        time.sleep(8)
        info = None

if info:
    print("url:", info["url"])
    print("canvases:", info["canvases"])
    for im in info["imgs"]:
        print("  img", im["w"], "x", im["h"], im["src"])

path = bw.screenshot(f"probe_{tag}")
print("screenshot ->", path)
