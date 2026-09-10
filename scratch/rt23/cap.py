"""RT0023 - capture the 1900 census page, Pipe Creek Twp, Madison Co., Indiana,
E.D. 0106, sheet 13, family 311: the Charles M. Leer household with Mary J. Leer
and her two Kilgore stepsons, Joseph 21 and ELMER 17 (b. Nov 1882).

Route RT0023 written 2026-09-09T23:51:56, before the record was opened.
"""
import sys
import time

sys.path.insert(0, "tools")
sys.path.insert(0, "scratch")
import browser_worker as bw

IMG = ("https://www.ancestry.com/imageviewer/collections/7602/images/"
       "4118637_00843?pid=13618735&usePUB=true")

bw.connect_to("ancestry.com")
print(bw.navigate(IMG, wait=14))
for _ in range(6):
    time.sleep(2)
    n = bw.evaluate("performance.getEntriesByType('resource').filter("
                    "function(e){return /_files\\/\\d+\\/\\d+_\\d+\\.jpg/.test(e.name);}).length")
    print("tiles seen:", n)
    if n and n > 4:
        break

import anc_capture
anc_capture.OUT = "rt23/cen1900_pipecreek_leer"
anc_capture.main()
