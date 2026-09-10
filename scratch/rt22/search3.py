"""RT0022 (standing dig: Mastin/Atha Hunter) and RT0023 (the disputed G/H
capital on media 376).  Both route lines written before anything here was
opened: RT0022 at 2026-09-09T23:50:53, RT0023 at 23:51:56.

Locating only.  Nothing is captured by this script.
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
  return JSON.stringify(uniq.slice(0,20));
})()
"""

Q = [
    # --- RT0023: Elmer in his father's household ---
    ("RT0023  1900 census - Elmer Kilgore b. Nov 1882 Indiana",
     "https://www.ancestry.com/search/collections/7602/?name=Elmer_Kilgore&birth=1882&birth_x=2&birth_location=_indiana-usa_21"),
    ("RT0023  1900 census - Kilgore households, Tipton Co. Ind.",
     "https://www.ancestry.com/search/collections/7602/?name=_Kilgore&residence=Tipton%2C%20Indiana%2C%20USA"),
    ("RT0023  any collection - Gilbert Kilgore Indiana",
     "https://www.ancestry.com/search/?name=Gilbert_Kilgore&birth_location=_indiana-usa_21&priority=usa"),
    ("RT0023  any collection - Hilbert Kilgore Indiana",
     "https://www.ancestry.com/search/?name=Hilbert_Kilgore&birth_location=_indiana-usa_21&priority=usa"),
    # --- RT0022: the Jessamine Hunters ---
    ("RT0022  KY county marriages 61372 - Mastin Hunter",
     "https://www.ancestry.com/search/collections/61372/?name=Mastin_Hunter"),
    ("RT0022  KY county marriages 61372 - Atha Hunter",
     "https://www.ancestry.com/search/collections/61372/?name=Atha_Hunter"),
]

for label, url in Q:
    print("=" * 78)
    print(label)
    try:
        bw.navigate(url, wait=8)
        t = bw.read_text("body", limit=3000)["text"]
        i = t.find("results for")
        print("  HEADER:", (t[max(0, i - 130):i + 70] if i > 0 else t[:200]).replace("\n", " "))
        rows = json.loads(bw.evaluate(ROWS_JS) or "[]")
        if not rows:
            print("   (no record rows on the page)")
        for r in rows[:14]:
            print("   ", "/".join(r["href"].split("/")[-3:]), "|", r["text"][:165])
    except Exception as e:
        print("  ERROR", type(e).__name__, e)
