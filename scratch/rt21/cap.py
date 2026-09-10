"""RT0021 step 2 - open the image viewer and tile-capture at native resolution.
Route RT0021 written 2026-09-09T20:42:47, before this capture (check P)."""
import os
import sys
import time

sys.path.insert(0, "tools")
sys.path.insert(0, "scratch")
import browser_worker as bw

IMG = ("https://www.ancestry.com/imageviewer/collections/60716/images/"
       "45232_356197-01932?pid=1044691&usePUB=true")

bw.connect_to("ancestry.com")
print(bw.navigate(IMG, wait=12))
# let the deep-zoom tiles register in performance entries
for _ in range(6):
    time.sleep(2)
    n = bw.evaluate("performance.getEntriesByType('resource').filter("
                    "function(e){return /_files\\/\\d+\\/\\d+_\\d+\\.jpg/.test(e.name);}).length")
    print("tiles seen:", n)
    if n and n > 4:
        break

import anc_capture
anc_capture.OUT = "rt21/elmer_dc1937"
anc_capture.main()
