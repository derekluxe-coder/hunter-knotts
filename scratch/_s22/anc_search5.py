"""The five determinate death certificates.

WHY THESE FIVE. Every one of them is a person already ON the chart whose OWN
parents are both missing, and every one died in Indiana after 1899 - which means
their death certificate carries PRINTED "NAME OF FATHER" and "MAIDEN NAME OF
MOTHER" fields. One certificate therefore fills TWO empty slots. That pairing is
the throughput pattern the 18 Sep measurement identified and it is the most
determinate record class reachable from this desk today.

  ahn 54  Enos Hutson        d. 16 Mar 1906  -> slots 108/109
  ahn 55  Malvina Garner     d. 19 Mar 1906  -> slots 110/111  (111 only; 110 filled)
  ahn 60  Eli Hatton         d.  8 Mar 1919  -> slots 120/121
  ahn 61  Mattie Ray         d.      1933    -> slots 122/123
  ahn 62  Myra McDermott     d.      1926    -> slots 124/125

SPELLING TRAPS ALREADY KNOWN, searched deliberately rather than hoped away:
  - Mattie Ray REMARRIED A CHAPMAN after Eli Hatton died in 1919, so a 1933
    certificate may be indexed under CHAPMAN, not Hatton or Ray.
  - "Myra" McDermott sits at an EVEN ahnentafel number, i.e. he is male. Myra is
    likely a rendering of Myron/Mira. Search both, and McDermot/MacDermott/Dermott.
  - Hutson is indexed as Hudson, Hutchins, Hutsen.
  - Garner appears as Gardner.

This script SEARCHES ONLY. It captures nothing and writes nothing to record/.
Human-paced: one query, settle, long gap.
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

TARGETS = [
    ("hutson_enos", {"name": "Enos_Hutson", "deathyear": "1906", "deathyear_x": "2"}),
    ("hutson_enos_b", {"name": "Enos_Hudson", "deathyear": "1906", "deathyear_x": "2"}),
    ("garner_malvina", {"name": "Malvina_Hutson", "deathyear": "1906", "deathyear_x": "2"}),
    ("garner_malvina_b", {"name": "Malvina_Garner", "deathyear": "1906", "deathyear_x": "5"}),
    ("hatton_eli", {"name": "Eli_Hatton", "deathyear": "1919", "deathyear_x": "2"}),
    ("ray_mattie_hatton", {"name": "Mattie_Hatton", "deathyear": "1933", "deathyear_x": "3"}),
    ("ray_mattie_chapman", {"name": "Mattie_Chapman", "deathyear": "1933", "deathyear_x": "3"}),
    ("ray_martha_chapman", {"name": "Martha_Chapman", "deathyear": "1933", "deathyear_x": "3"}),
    ("mcdermott_myra", {"name": "Myra_McDermott", "deathyear": "1926", "deathyear_x": "3"}),
    ("mcdermott_myron", {"name": "Myron_McDermott", "deathyear": "1926", "deathyear_x": "3"}),
]

ROW = re.compile(r"^(?P<name>[A-Z][A-Za-z.'\- ]+)\n", re.M)


def settle(max_wait=40.0):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        t = bw.read_text("body", limit=60000)["text"]
        low = t.lower()
        if "results" in low and ("view record" in low or "view image" in low
                                 or "no results" in low or "0 results" in low
                                 or "we couldn't find" in low):
            return t
        time.sleep(2.5)
    return bw.read_text("body", limit=60000)["text"]


def one(label, params, gap=8.0):
    url = COLL + "?" + urllib.parse.urlencode(params)
    bw.navigate(url, wait=6.0)
    t = settle()
    with open(os.path.join(OUT, "anc_%s.txt" % label), "w", encoding="utf-8") as fh:
        fh.write("URL: %s\n\n%s" % (url, t))
    # the results grid repeats the collection title per row
    hits = t.count("Indiana, U.S., Death Certificates")
    m = re.search(r"([\d,]+)\s+[Rr]esults", t)
    print("=" * 74)
    print("[%s] %s" % (label, params.get("name")))
    print("   url   :", url)
    print("   count :", m.group(1) if m else "(no count parsed)", "| row markers:", hits)
    # print the slice of text around the first results
    i = t.find("Name")
    if i > 0:
        print("   ---- results block ----")
        print("\n".join("   " + ln for ln in t[i:i + 1600].splitlines()[:45]))
    time.sleep(gap)
    return {"label": label, "url": url, "count": m.group(1) if m else None, "rows": hits}


if __name__ == "__main__":
    bw.connect_to("ancestry.com")
    out = []
    for label, params in TARGETS:
        try:
            out.append(one(label, params))
        except Exception as exc:
            print("[%s] ERROR %s" % (label, exc))
            out.append({"label": label, "error": str(exc)})
    with open(os.path.join(OUT, "anc_search5.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote anc_search5.json")
