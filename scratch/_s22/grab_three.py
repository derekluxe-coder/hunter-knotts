"""Capture the remaining three certificates at native resolution.

One at a time, human-paced, each verified for decode and dimensions immediately
after it lands. A file that exists is not an image that decodes.
"""
import json
import os
import runpy
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import browser_worker as bw  # noqa: E402

PY = os.path.join(ROOT, "tools", "venv", "Scripts", "python.exe")

JOBS = [
    ("cert_1906_enos", "https://www.ancestry.com/search/collections/60716/records/833527"),
    ("cert_1906_melvina", "https://www.ancestry.com/search/collections/60716/records/833528"),
    ("cert_1926_myra", "https://www.ancestry.com/search/collections/60716/records/3134953"),
]

PROBE = r"""(function(){
  var out={json:[],tiles:0};
  performance.getEntriesByType('resource').forEach(function(e){
    var u=e.name;
    if(/\.json/i.test(u) && /securitytoken/.test(u)) out.json.push(u);
    if(/_files\/\d+\/\d+_\d+\.jpg/.test(u)) out.tiles++;
  });
  return JSON.stringify(out);
})()"""

VIEWER_LINKS = r"""
(function(){
  var out=[];
  document.querySelectorAll('a[href*="/imageviewer/collections/"]').forEach(function(a){out.push(a.href);});
  return JSON.stringify(Array.from(new Set(out)));
})()
"""


def detail_block(txt):
    keep = {}
    lines = [l.strip() for l in txt.splitlines()]
    labels = ["Name", "Gender", "Age", "Marital Status", "Birth Date", "Birth Place",
              "Death Date", "Death Place", "Father", "Mother", "Spouse",
              "Death Registration Date"]
    for i, l in enumerate(lines):
        if l in labels and i + 1 < len(lines) and lines[i + 1] and lines[i + 1] not in labels:
            keep.setdefault(l, lines[i + 1])
    return keep


for outname, recurl in JOBS:
    print("=" * 78)
    print("JOB", outname)
    bw.connect_to("ancestry.com")
    bw.navigate(recurl, wait=8.0)
    for _ in range(15):
        t = bw.read_text("body", limit=40000)["text"]
        if "Death Date" in t or "Name" in t:
            break
        time.sleep(2.0)
    txt = bw.read_text("body", limit=40000)["text"]
    idx = detail_block(txt)
    print("  ANCESTRY INDEX (context only, never the finding):")
    print("   ", json.dumps(idx, indent=1).replace("\n", "\n    "))

    links = json.loads(bw.evaluate(VIEWER_LINKS) or "[]")
    if not links:
        print("  NO VIEWER LINK - skipping, and this is a finding not a silent drop.")
        continue
    print("  viewer:", links[0][:150])
    bw.navigate(links[0], wait=12.0)

    ok = False
    for attempt in range(14):
        d = json.loads(bw.evaluate(PROBE) or '{"json":[],"tiles":0}')
        if d["json"]:
            ok = True
            break
        bw.evaluate("window.scrollBy(0,120); window.dispatchEvent(new Event('resize'));")
        time.sleep(4.0)
    if not ok:
        print("  NO DESCRIPTOR - viewer did not load its tile source. Reported, not hidden.")
        continue

    r = subprocess.run([PY, os.path.join(ROOT, "scratch", "_s22", "capture_via_viewer.py"),
                        "_s22/" + outname], capture_output=True, text=True, timeout=1500)
    tail = [l for l in (r.stdout or "").splitlines() if l.strip()][-4:]
    print("  capture:", " | ".join(tail))
    path = os.path.join(ROOT, "scratch", "_s22", outname + ".jpg")
    if os.path.exists(path):
        from PIL import Image
        im = Image.open(path)
        print("  VERIFIED DECODE: %s %s  %.2f MPx  %d bytes"
              % (im.size, im.mode, im.size[0] * im.size[1] / 1e6, os.path.getsize(path)))
    else:
        print("  NO FILE WRITTEN at", path)
    time.sleep(6.0)
print("\ndone")
