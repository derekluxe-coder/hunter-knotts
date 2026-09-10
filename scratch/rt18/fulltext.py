"""RT0018 - FamilySearch FULL-TEXT search over Kentucky deed and probate images.

This is the tool the previous sessions did not have (it needs a signed-in
FamilySearch session, which the research browser now has). It OCRs whole deed
books, so the heirs' deed can be found by phrase instead of by browsing film.

Route RT0018 written 2026-09-08T04:44:56, before any of this was opened.
"""
import json
import sys
import urllib.parse

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("familysearch.org")

ROWS = r"""
(function(){
  var out=[], seen={};
  var a=document.querySelectorAll('a');
  for(var i=0;i<a.length;i++){
    var h=a[i].href||'';
    if(!/\/search\/full-text\/|\/ark:\//.test(h)) continue;
    if(seen[h]) continue; seen[h]=1;
    var row=a[i].closest('li')||a[i].closest('div')||a[i];
    out.push({h:h.split('?')[0].slice(-60),
              t:(row.innerText||'').replace(/\s+/g,' ').trim().slice(0,300)});
  }
  return JSON.stringify(out.slice(0,12));
})()
"""

QUERIES = [
    '"heirs of Samuel Hunter"',
    '"Samuel Hunter" Jessamine heirs',
    '"Enoch Hunter" Jessamine',
    '"Archibald Goin" Hunter',
]

for q in QUERIES:
    url = ("https://www.familysearch.org/search/full-text/results?q.text="
           + urllib.parse.quote(q)
           + "&f.recordCountry=United%20States&f.recordState=Kentucky")
    print("=" * 78)
    print("QUERY", q)
    try:
        bw.navigate(url, wait=12)
        t = bw.read_text("body", limit=3500)["text"]
        i = t.lower().find("result")
        print("  HEADER:", t[max(0, i - 100):i + 120].replace("\n", " ") if i > 0 else t[:200].replace("\n", " "))
        rows = json.loads(bw.evaluate(ROWS) or "[]")
        if not rows:
            print("   (no result rows)")
        for r in rows[:8]:
            print("   ", r["h"], "|", r["t"][:220])
    except Exception as e:
        print("  ERROR", type(e).__name__, e)
