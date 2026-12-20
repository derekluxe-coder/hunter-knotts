"""Open the indexed record detail for the 1810 Henry Hunter probate entry.

Confirms the county and the volume BEFORE any image is captured, so the capture
is aimed by the collection's own metadata rather than by the date alone.
"""
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

URL = "https://www.ancestry.com/search/collections/9066/records/542957"
bw.navigate(URL, wait=10)
time.sleep(5)

info = bw.evaluate("""(function(){
  var t = document.body ? document.body.innerText : '';
  return {len: t.length, text: t.slice(0, 3000)};
})()""") or {}
print("len:", info.get("len"))
print(info.get("text", ""))
