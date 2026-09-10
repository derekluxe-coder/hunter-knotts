"""RT0021 step 1 - open the record page and read the index detail (lead only;
the certificate image is the document).  Then open the image viewer."""
import os
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("ancestry.com")
REC = "https://www.ancestry.com/search/collections/60716/records/1044691"
print(bw.navigate(REC, wait=5))
t = bw.read_text("body", limit=6000)
print("chars:", t["chars"])
print(t["text"])
