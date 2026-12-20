"""Find the fifth Indiana certificate: ahn 61, died 1933.

WHY THE FIRST ATTEMPT MISSED HER. It searched three exact name-plus-year
combinations and stopped. This woman is the hardest of the five to name, for a
reason the record already states: she was widowed in 1919 and the chart's note
says she REMARRIED A CHAPMAN, so by 1933 she may be indexed under a married
surname the record has never written down. "Mattie" is also a pet form, so the
index may hold Martha, Mattie, Matilda or an initial.

SO THIS SEARCHES BY SHAPE, NOT BY NAME. It sweeps given-name and surname
variants, reads every returned row, and filters on the two things that do not
change: a birth year near 1861 and a death in Madison County, Indiana. The rows
are printed so the filter can be checked rather than trusted.
"""
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
COLL = "https://www.ancestry.com/search/collections/60716/"

QUERIES = [
    ("chapman_mattie",  {"name": "Mattie_Chapman", "deathyear": "1933", "deathyear_x": "5"}),
    ("chapman_martha",  {"name": "Martha_Chapman", "deathyear": "1933", "deathyear_x": "5"}),
    ("hatton_mattie",   {"name": "Mattie_Hatton", "deathyear": "1933", "deathyear_x": "5"}),
    ("hatton_martha",   {"name": "Martha_Hatton", "deathyear": "1933", "deathyear_x": "5"}),
    ("ray_mattie",      {"name": "Mattie_Ray", "deathyear": "1933", "deathyear_x": "5"}),
    ("anyname_madison", {"name": "Mattie_", "deathyear": "1933", "deathyear_x": "4",
                         "birth": "1861", "birthyear_x": "5"}),
    ("martha_madison",  {"name": "Martha_", "deathyear": "1933", "deathyear_x": "3",
                         "birth": "1861", "birthyear_x": "3"}),
]

ROWJS = r"""
(function(){
  var rows=[];
  document.querySelectorAll('tr').forEach(function(tr){
    var a=tr.querySelector('a[href*="/records/"]');
    if(!a) return;
    var cells=Array.prototype.map.call(tr.querySelectorAll('td,th'),function(c){
      return (c.innerText||'').replace(/\s+/g,' ').trim();});
    rows.push({href:a.href, cells:cells});
  });
  return JSON.stringify(rows);
})()
"""


def settle(max_wait=45.0):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        t = bw.read_text("body", limit=40000)["text"]
        if "Search results" in t and "View Record" in t:
            return True
        time.sleep(2.5)
    return False


if __name__ == "__main__":
    bw.connect_to("ancestry.com")
    hits = []
    seen = set()
    for label, params in QUERIES:
        url = COLL + "?" + urllib.parse.urlencode(params)
        bw.navigate(url, wait=6.0)
        settle()
        try:
            rows = json.loads(bw.evaluate(ROWJS) or "[]")
        except Exception:
            rows = []
        print("=" * 76)
        print("[%s] %s -> %d linked rows" % (label, params.get("name"), len(rows)))
        for r in rows:
            line = " | ".join(r["cells"])
            # the two invariants: born near 1861, died in Madison County Indiana
            madison = re.search(r"\bMadison\b", line)
            b1860s = re.search(r"\b18(5[5-9]|6[0-9])\b", line)
            d1930s = re.search(r"\b193[0-6]\b", line)
            if madison and (b1860s or d1930s):
                key = r["href"].split("?")[0]
                if key not in seen:
                    seen.add(key)
                    hits.append({"label": label, "line": line[:190], "href": r["href"]})
                    print("   *** CANDIDATE:", line[:170])
                    print("       ", r["href"][:150])
        time.sleep(7.0)
    print("\n%d candidate row(s) matching 'Madison' plus a plausible year" % len(hits))
    json.dump(hits, open(os.path.join(OUT, "fifth_hits.json"), "w"), indent=1)
