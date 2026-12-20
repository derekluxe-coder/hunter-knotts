"""Wait for the Ancestry viewer's tile descriptor, then hand off to anc_capture.

The viewer is a canvas app: the JSON descriptor and the tiles arrive after the
page's load event, and performance entries are cleared by navigation. So poll
rather than assume, and REPORT the image's own dimensions from the descriptor -
that number is the holder's ceiling and there is no point chasing more.

usage: python scratch/_s22/anc_grab.py <outname>
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

PROBE = r"""(function(){
  var out={json:[],tiles:0};
  performance.getEntriesByType('resource').forEach(function(e){
    var u=e.name;
    if(/\.json/i.test(u) && /securitytoken/.test(u)) out.json.push(u);
    if(/_files\/\d+\/\d+_\d+\.jpg/.test(u)) out.tiles++;
  });
  return JSON.stringify(out);
})()"""

bw.connect_to("ancestry.com/imageviewer")
print("viewer:", (bw.evaluate("location.href") or "")[:180])

# nudge the canvas so the viewer requests tiles
for attempt in range(14):
    raw = bw.evaluate(PROBE) or '{"json":[],"tiles":0}'
    d = json.loads(raw)
    print("  probe %2d: descriptors=%d tiles=%d" % (attempt, len(d["json"]), d["tiles"]))
    if d["json"]:
        print("  DESCRIPTOR FOUND:", d["json"][-1][:150])
        break
    # scroll/zoom nudge
    bw.evaluate("window.scrollBy(0,120); window.dispatchEvent(new Event('resize'));")
    time.sleep(4.0)
else:
    print("NO DESCRIPTOR after polling - the viewer did not load its tile source.")
    sys.exit(2)
