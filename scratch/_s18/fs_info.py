"""Open one FamilySearch ark and read its INFORMATION panel.

A capture cannot be registered without a citation that names the holder, the
volume, the film/DGS and the image number -- and check P wants the route
written BEFORE the capture, so those details must be in hand first. This reads
them off the record's own Information tab rather than reconstructing them.

One navigation per invocation. Lane A, human pace, rule 6.

    tools\\venv\\Scripts\\python.exe scratch\\_s18\\fs_info.py <shot> "<ark>"
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import browser_worker as BW  # noqa: E402

name = sys.argv[1]
target = sys.argv[2]
url = target if target.startswith("http") else "https://www.familysearch.org" + target

BW.navigate(url, wait=12.0)
time.sleep(6)

print("clicked:", BW.evaluate("""
(() => {
  let hit='none';
  document.querySelectorAll('button,[role=tab],a').forEach(b=>{
    const t=(b.textContent||'').trim();
    if (hit==='none' && /^INFORMATION$/i.test(t)) { b.click(); hit=t; }
  });
  return hit;
})()
"""))
time.sleep(5)

got = BW.read_text("body", limit=20000)
txt = got.get("text", "") if isinstance(got, dict) else (got or "")
print("LOCATION:", BW.evaluate("location.href"))
print("SHOT:", BW.screenshot(name))
print("CHARS:", len(txt))
print("=" * 72)
print(txt)
