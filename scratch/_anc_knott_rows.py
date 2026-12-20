"""Read the full result table from the search already on screen.

No new query: the page is already loaded, so this is reading what is in front of
me rather than another request. Extracts one row per result so candidates can be
compared on FACTS, not on a name (RESUME: same name is not same person).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import browser_worker as BW  # noqa: E402

JS = r"""
(function(){
  var rows = Array.from(document.querySelectorAll('tr'));
  var out = [];
  rows.forEach(function(tr){
    var cells = Array.from(tr.querySelectorAll('td,th')).map(function(td){
      return (td.innerText||'').replace(/\s+/g,' ').trim();
    }).filter(function(s){return s.length;});
    if (cells.length >= 3) out.push(cells);
  });
  var links = Array.from(document.querySelectorAll('a[href*="/discoveryui-content/view/"],a[href*="/imageviewer/"]'))
    .map(function(a){return a.href;});
  return JSON.stringify({rows: out, links: links.slice(0,40),
                         href: location.href});
})()
"""

raw = BW.evaluate(JS)
d = json.loads(raw) if raw else {}
print("url:", d.get("href", "")[:140])
print()
for i, r in enumerate(d.get("rows", [])):
    print(f"[{i}] {r}")
print()
print("record links found:", len(d.get("links", [])))
for l in d.get("links", [])[:20]:
    print("  ", l)
