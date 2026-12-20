"""Navigate the Vol A-C viewer to a frame and capture it at native resolution.

Combined into one run because the viewer takes ~60-90s to settle and a separate
navigate step kept timing out mid-load. Human-paced: one frame per invocation,
with waits, exactly as a person turning pages would.
"""
import os
import re
import sys
import time
import json

sys.path.insert(0, "tools")
import browser_worker as bw

MEDIA = "004818849"
frame = int(sys.argv[1])
out = sys.argv[2]

url = f"https://www.ancestry.com/imageviewer/collections/9066/images/{MEDIA}_{frame:05d}"
print("navigating:", url)
try:
    bw.navigate(url, wait=15)
except Exception as exc:
    print("navigate raised (often just a slow load):", type(exc).__name__)

# Wait for the tile descriptor for THIS frame to appear in the performance log.
want = f"{MEDIA}_{frame:05d}.json"
desc = None
for attempt in range(30):
    time.sleep(6)
    try:
        urls = bw.evaluate("""(function(){
          var out=[];
          performance.getEntriesByType('resource').forEach(function(e){
            if (/\\.json/i.test(e.name) && /securitytoken/.test(e.name)) out.push(e.name);
          });
          return out;
        })()""") or []
    except Exception as exc:
        print(f"  [{attempt}] evaluate retry ({type(exc).__name__})")
        continue
    hits = [u for u in urls if want in u]
    print(f"  [{attempt}] descriptors seen={len(urls)} matching={len(hits)}")
    if hits:
        desc = hits[-1]
        break

if not desc:
    print("NO DESCRIPTOR for frame", frame)
    raise SystemExit(1)

print("descriptor OK")
os.environ["ANC_FORCE_DESC"] = desc
sys.argv = ["anc_capture.py", out]
exec(open("scratch/anc_capture.py").read())
