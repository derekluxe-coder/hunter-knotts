"""Pull the RECORD LINKS out of the four Ancestry result pages.

The index line is a finding aid, never the finding (house rule 18). What is wanted
is each certificate's own record page and then its image, so the printed FATHER and
MOTHER fields can be READ rather than taken from Ancestry's index transcription.

Targeted rows, identified by the exact index values already seen:
  Enos Huttson    16 Mar 1906  Harrison, Delaware     (rel: John, Anne, Melvina)
  Melvina Huttson 19 Mar 1906  Harrison, Delaware     (rel: Vinson, Jame, Essa)
  Eli Hatton      8 Mar 1919   Monroe, Madison        (rel: Jacob, Jane, Mattie Ray)
  Myra McDermott  27 Jul 1926  Indianapolis, Marion   (rel: none indexed)
"""
import json
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
COLL = "https://www.ancestry.com/search/collections/60716/"

PAGES = [
    ("enos", {"name": "Enos_Hutson", "deathyear": "1906", "deathyear_x": "2"}),
    ("melvina", {"name": "Malvina_Hutson", "deathyear": "1906", "deathyear_x": "2"}),
    ("eli", {"name": "Eli_Hatton", "deathyear": "1919", "deathyear_x": "2"}),
    ("myra", {"name": "Myra_McDermott", "deathyear": "1926", "deathyear_x": "3"}),
]

JS = r"""
(function(){
  var rows = [];
  document.querySelectorAll('tr').forEach(function(tr){
    var a = tr.querySelector('a[href*="/discoveryui-content/view/"], a[href*="pId="], a[href*="/search/collections/60716/records/"]');
    if(!a) return;
    var cells = Array.prototype.map.call(tr.querySelectorAll('td,th'), function(c){
      return (c.innerText||'').replace(/\s+/g,' ').trim();
    });
    rows.push({href: a.href, cells: cells});
  });
  return JSON.stringify(rows);
})()
"""


def settle(max_wait=40.0):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        t = bw.read_text("body", limit=20000)["text"]
        if "Search results" in t and "View Record" in t:
            return True
        time.sleep(2.5)
    return False


if __name__ == "__main__":
    bw.connect_to("ancestry.com")
    allrows = {}
    for key, params in PAGES:
        url = COLL + "?" + urllib.parse.urlencode(params)
        bw.navigate(url, wait=6.0)
        settle()
        raw = bw.evaluate(JS) or "[]"
        try:
            rows = json.loads(raw)
        except Exception:
            rows = []
        allrows[key] = rows
        print("=" * 76)
        print("[%s] %d linked rows" % (key, len(rows)))
        for r in rows[:8]:
            print("   ", " | ".join(r["cells"])[:150])
            print("        ->", r["href"][:170])
        time.sleep(7.0)
    with open(os.path.join(OUT, "anc_links.json"), "w", encoding="utf-8") as fh:
        json.dump(allrows, fh, indent=1)
    print("\nwrote anc_links.json")
