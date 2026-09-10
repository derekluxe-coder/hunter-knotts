"""STANDING DIG (slot 128, Thomas Hunter's parents) - the ATHA HUNTER move.

N046's first reopen condition: Atha Hunter took $113.00 of Nathan Hunter's
estate against everyone else's $3-$40, which is the size of a widow's or an
eldest son's portion; fixing who Atha was would fix the shape of that family,
and Nathan Hunter is the only Jessamine Hunter estate whose settlement
distributes among named heirs.

This script only LOCATES.  Nothing is captured until a route line is written.
"""
import json
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("ancestry.com")

QUERIES = [
    ("1850 Jessamine Hunter households",
     "https://www.ancestry.com/search/collections/8054/?name=_Hunter&residence=_Jessamine-Jessamine+County-Kentucky-USA_1893&residence_x=_1-0"),
    ("Atha Hunter, Kentucky, any collection",
     "https://www.ancestry.com/search/?name=Atha_Hunter&location=3252&priority=usa"),
    ("Mastin Hunter, Kentucky",
     "https://www.ancestry.com/search/?name=Mastin_Hunter&location=3252&priority=usa"),
]

JS = r"""
(function(){
  var out = [];
  var all = document.querySelectorAll('a');
  for (var i=0;i<all.length;i++){
    var el = all[i];
    if (el.href && /\/(search\/collections\/\d+\/records\/\d+|discoveryui-content\/view)/.test(el.href)){
      out.push({href: el.href.split('?')[0], text: (el.closest('tr')||el).innerText.replace(/\s+/g,' ').trim().slice(0,220)});
    }
  }
  return JSON.stringify(out.slice(0,25));
})()
"""

for label, url in QUERIES:
    print("=" * 78)
    print(label)
    try:
        bw.navigate(url, wait=7)
        rows = json.loads(bw.evaluate(JS) or "[]")
        t = bw.read_text("body", limit=2500)["text"]
        i = t.find("results for")
        print("  header:", t[max(0, i - 90):i + 60].replace("\n", " ") if i > 0 else t[:180].replace("\n", " "))
        seen = set()
        for r in rows:
            if r["href"] in seen:
                continue
            seen.add(r["href"])
            print("   ", r["href"][-60:], "|", r["text"][:150])
    except Exception as e:
        print("  ERROR", e)
