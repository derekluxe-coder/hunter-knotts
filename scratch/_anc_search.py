"""One targeted Ancestry index search, printed as rows. Reusable, human-paced.

usage: _anc_search.py <collection> "<query string>" <label>
The query string is appended to the collection search URL verbatim, so the
caller states exactly what was asked -- no hidden defaults, and the exact URL is
printed so the route log can quote it.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import browser_worker as BW  # noqa: E402

coll, query, label = sys.argv[1], sys.argv[2], sys.argv[3]
URL = f"https://www.ancestry.com/search/collections/{coll}/?{query}"
print(f"=== {label} ===")
print(URL)
BW.navigate(URL, wait=9.0)
time.sleep(5)

JS = r"""
(function(){
  var rows = Array.from(document.querySelectorAll('tr')).map(function(tr){
    return Array.from(tr.querySelectorAll('td,th')).map(function(td){
      return (td.innerText||'').replace(/\s+/g,' ').trim();
    }).filter(function(s){return s.length;});
  }).filter(function(c){return c.length>=3;});
  var links = Array.from(document.querySelectorAll('a[href*="/imageviewer/"]')).map(function(a){return a.href;});
  var hdr = (document.body.innerText||'').split('\n').filter(function(l){
      return /results for|1-\d+ of|No results/i.test(l);}).slice(0,4);
  return JSON.stringify({rows:rows, links:links, hdr:hdr, href:location.href});
})()
"""
d = json.loads(BW.evaluate(JS) or "{}")
print("landed:", d.get("href", "")[:150])
for h in d.get("hdr", []):
    print("HDR:", h)
print()
rows = d.get("rows", [])
links = d.get("links", [])
seen = set()
idx = 0
for r in rows:
    if r[:2] == ["View Record", "Name"]:
        continue
    key = tuple(r)
    if key in seen:
        continue
    seen.add(key)
    link = links[idx] if idx < len(links) else ""
    idx += 1
    print(f"[{idx-1}] {r}")
    if link:
        print(f"      image: {link.split('&')[0]}")
print(f"\n{idx} data row(s); {len(links)} image link(s)")
BW.screenshot(f"anc_{label.replace(' ', '_')[:40]}")
