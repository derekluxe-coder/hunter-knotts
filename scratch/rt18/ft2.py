"""RT0018 - targeted full-text queries with the matched snippet, not just the title.

The distributees of Samuel Hunter Senior's estate (media 366, read blind by two strong
readers on 8 Sep) were Daniel Hunter, Archibald Goin, Harrison Posey, Enoch Hunter and
Jessa/Jesse Hunter, $33.00 each. GOIN and POSEY are rare surnames in Jessamine County,
so a deed or suit that names either of them beside a Hunter is very likely the heirs'
conveyance the will directed - and that record has to enumerate the children.
"""
import json
import sys
import urllib.parse

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("familysearch.org")

SNIP = r"""
(function(){
  var out=[], seen={};
  var cards = document.querySelectorAll('li, article, div[role="listitem"]');
  for(var i=0;i<cards.length;i++){
    var c=cards[i];
    var a=c.querySelector('a[href*="/ark:/"], a[href*="full-text"]');
    if(!a) continue;
    var txt=(c.innerText||'').replace(/\s+/g,' ').trim();
    if(txt.length<60) continue;
    var k=txt.slice(0,80);
    if(seen[k]) continue; seen[k]=1;
    out.push({h:(a.href||'').split('?')[0], t:txt.slice(0,420)});
  }
  return JSON.stringify(out.slice(0,8));
})()
"""

QUERIES = [
    '"Archibald Goin"',
    '"Harrison Posey" Hunter',
    '"Enoch Hunter" heirs',
    '"Daniel Hunter" Jessamine heirs',
]

for q in QUERIES:
    url = ("https://www.familysearch.org/search/full-text/results?q.text="
           + urllib.parse.quote(q))
    print("=" * 78)
    print("QUERY", q)
    try:
        bw.navigate(url, wait=13)
        rows = json.loads(bw.evaluate(SNIP) or "[]")
        if not rows:
            t = bw.read_text("body", limit=1500)["text"]
            print("  (no cards) ", t[:400].replace("\n", " "))
        for r in rows:
            print("  --", r["t"][:400])
            print("     ", r["h"][-70:])
    except Exception as e:
        print("  ERROR", type(e).__name__, e)
