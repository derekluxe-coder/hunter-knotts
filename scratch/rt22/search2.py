"""RT0022 - locate MASTIN and ATHA HUNTER.  Route written 2026-09-09T23:50:53,
before anything below was opened (check P).

Round 1's location filter did not bind (an Indiana result set came back for a
Jessamine County query), so every query here prints the result header and the
row text, and a row is only believed when its own text names the county.
"""
import json
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("ancestry.com")

ROWS_JS = r"""
(function(){
  var out = [], all = document.querySelectorAll('a');
  for (var i=0;i<all.length;i++){
    var el = all[i];
    if (el.href && /\/search\/collections\/\d+\/records\/\d+/.test(el.href)){
      var row = el.closest('tr') || el.parentElement;
      out.push({href: el.href.split('?')[0],
                text: (row.innerText||'').replace(/\s+/g,' ').trim().slice(0,240)});
    }
  }
  var seen = {}, uniq = [];
  out.forEach(function(r){ if(!seen[r.href]){ seen[r.href]=1; uniq.push(r); } });
  return JSON.stringify(uniq.slice(0,30));
})()
"""

QUERIES = [
    ("KY county marriages 61372 - Mastin Hunter",
     "https://www.ancestry.com/search/collections/61372/?name=Mastin_Hunter"),
    ("KY county marriages 61372 - Atha Hunter",
     "https://www.ancestry.com/search/collections/61372/?name=Atha_Hunter"),
    ("KY county marriages 61372 - all Hunter, Jessamine",
     "https://www.ancestry.com/search/collections/61372/?name=_Hunter&marriage=_jessamine-kentucky-usa_2532&marriage_x=1-0"),
    ("1850 census 8054 - Hunter in Jessamine Co KY",
     "https://www.ancestry.com/search/collections/8054/?name=_Hunter&residence=_jessamine-kentucky-usa_2532&residence_x=1-0"),
]

for label, url in QUERIES:
    print("=" * 78)
    print(label)
    try:
        bw.navigate(url, wait=8)
        t = bw.read_text("body", limit=3000)["text"]
        i = t.find("results for")
        print("  HEADER:", (t[max(0, i - 120):i + 70] if i > 0 else t[:200]).replace("\n", " "))
        for r in json.loads(bw.evaluate(ROWS_JS) or "[]"):
            print("   ", r["href"].rsplit("/", 3)[-3:], "|", r["text"][:170])
    except Exception as e:
        print("  ERROR", type(e).__name__, e)
