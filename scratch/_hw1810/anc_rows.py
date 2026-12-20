"""Read EVERY result row for Henry Hunter in the Kentucky probate collection.

Rule from 18 Sep, which cost a whole extra pass: a sweep once declared a person
'not found' after reading the top three rows of a twenty-row page. Every row is
read here, and the count is printed so the coverage is enumerated, not narrated.
"""
import json
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

rows = bw.evaluate("""(function(){
  var out = [];
  document.querySelectorAll('tr').forEach(function(tr){
    var tds = tr.querySelectorAll('td, th');
    if (!tds.length) return;
    var cells = [];
    tds.forEach(function(td){ cells.push((td.innerText||'').trim().replace(/\\s+/g,' ')); });
    var links = [];
    tr.querySelectorAll('a').forEach(function(a){ if (a.href) links.push(a.href); });
    if (cells.join('').length) out.push({cells: cells, links: links.slice(0,4)});
  });
  return out;
})()""") or []

print("rows returned:", len(rows))
for i, r in enumerate(rows):
    joined = " | ".join(r["cells"])[:200]
    print(f"\n[{i}] {joined}")
    for L in r["links"]:
        print("     ->", L[:150])
