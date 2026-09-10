"""RT0025 - capture Henry O. Moore's 1907 New Albany death certificate at native
resolution. Route written 2026-09-10T16:01:27, before the record was opened."""
import sys, time
sys.path.insert(0, "tools"); sys.path.insert(0, "scratch")
import browser_worker as bw
IMG = ("https://www.ancestry.com/imageviewer/collections/60716/images/"
       "45232_356132-01168?pid=9375&usePUB=true")
bw.connect_to("ancestry.com")
print(bw.navigate(IMG, wait=13))
for _ in range(6):
    time.sleep(2)
    n = bw.evaluate("performance.getEntriesByType('resource').filter(function(e){return /_files\/\d+\/\d+_\d+\.jpg/.test(e.name);}).length")
    print("tiles seen:", n)
    if n and n > 4: break
import anc_capture
anc_capture.OUT = "rt25/henry_o_moore_dc1907"
anc_capture.main()
