"""RT0024 (Joseph Knott(s)'s own death record, slots 96/97) and RT0025 (Henry O.
Moore's 1907 certificate, slots 84/85). Both route lines written 2026-09-10T16:01:27,
before anything here was opened.

Locating only; nothing is captured by this script.
"""
import json
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("ancestry.com")

ROWS = r"""
(function(){
  var out=[], seen={}, a=document.querySelectorAll('a');
  for(var i=0;i<a.length;i++){
    var h=a[i].href||'';
    if(!/\/search\/collections\/\d+\/records\/\d+/.test(h)) continue;
    var k=h.split('?')[0]; if(seen[k]) continue; seen[k]=1;
    var row=a[i].closest('tr')||a[i].parentElement;
    out.push({h:k,t:(row.innerText||'').replace(/\s+/g,' ').trim().slice(0,240)});
  }
  return JSON.stringify(out.slice(0,14));
})()
"""

Q = [
 ("RT0024 60716 Joseph Knotts, Madison Co.",
  "https://www.ancestry.com/search/collections/60716/?name=Joseph_Knotts&birth=1841&birth_x=5"),
 ("RT0024 60716 Joseph Knott (one t)",
  "https://www.ancestry.com/search/collections/60716/?name=Joseph_Knott&birth=1841&birth_x=5"),
 ("RT0024 Indiana death index 1882-1920, Joseph Knotts",
  "https://www.ancestry.com/search/collections/7683/?name=Joseph_Knotts"),
 ("RT0025 60716 Henry O. Moore d. 1907 Floyd Co.",
  "https://www.ancestry.com/search/collections/60716/?name=Henry+O_Moore&death=1907&death_x=1"),
]

for label, url in Q:
    print("=" * 78)
    print(label)
    try:
        bw.navigate(url, wait=8)
        t = bw.read_text("body", limit=2500)["text"]
        i = t.find("results for")
        print("  HEADER:", (t[max(0, i - 120):i + 60] if i > 0 else t[:160]).replace("\n", " "))
        rows = json.loads(bw.evaluate(ROWS) or "[]")
        if not rows:
            print("   (no record rows)")
        for r in rows[:10]:
            print("   ", r["h"].rsplit("/", 3)[-3:], "|", r["t"][:170])
    except Exception as e:
        print("  ERROR", type(e).__name__, e)
