"""Open one Ancestry record page, report what the INDEX says, and land the viewer
on the certificate image so anc_capture.py can take it at native resolution.

The index transcription printed here is CONTEXT ONLY. It is Ancestry's reading,
not ours, and nothing from it may reach the record: an index is a finding aid,
never the finding. The certificate image is the document.

usage: python scratch/_s22/anc_open.py <record_url>
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

url = sys.argv[1]
bw.connect_to("ancestry.com")
bw.navigate(url, wait=7.0)

for _ in range(15):
    t = bw.read_text("body", limit=40000)["text"]
    if "Name:" in t or "Death Date" in t:
        break
    time.sleep(2.0)

txt = bw.read_text("body", limit=40000)["text"]
print("=== RECORD PAGE (Ancestry's own index transcription - CONTEXT ONLY) ===")
i = txt.find("Name")
print(txt[max(0, i - 200): i + 2200])

# find the image-viewer link
links = bw.evaluate(r"""
(function(){
  var out=[];
  document.querySelectorAll('a[href*="imageviewer"], a[href*="/imageviewer/collections/"]').forEach(function(a){
    out.push(a.href);
  });
  return JSON.stringify(Array.from(new Set(out)));
})()
""") or "[]"
try:
    links = json.loads(links)
except Exception:
    links = []
print("\n=== IMAGE VIEWER LINKS ===")
for l in links[:6]:
    print("  ", l[:190])

if links:
    print("\nnavigating to viewer:", links[0][:160])
    bw.navigate(links[0], wait=12.0)
    time.sleep(10.0)
    got = bw.evaluate("""(function(){
      var n=0;
      performance.getEntriesByType('resource').forEach(function(e){
        if(/_files\\/\\d+\\/\\d+_\\d+\\.jpg/.test(e.name)) n++;
      });
      return n;
    })()""")
    print("tile requests seen in the viewer:", got)
    print("viewer url:", (bw.evaluate("location.href") or "")[:190])
else:
    print("\nNO VIEWER LINK FOUND on the record page.")
