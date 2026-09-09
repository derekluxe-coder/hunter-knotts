# -*- coding: utf-8 -*-
"""RT0020: exact-match FamilySearch searches on the Jessamine Hunters. Read-only."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

def search(params, label, lines=90, wait=16):
    url = "https://www.familysearch.org/search/record/results?" + urllib.parse.urlencode(params)
    print("=" * 72); print(label); print("URL:", url)
    bw.navigate(url, wait=8.0); time.sleep(wait)
    txt = str(bw.evaluate("document.body.innerText") or "")
    i = txt.find("Results")
    body = txt[i if i >= 0 else 0:][:6000]
    out = [x.strip() for x in body.split("\n") if x.strip()]
    for l in out[:lines]:
        print(l[:170])

search({"q.surname": "Hunter", "q.surname.exact": "on",
        "q.residencePlace": "Jessamine, Kentucky, United States", "q.residencePlace.exact": "on",
        "q.residenceDate.from": 1860, "q.residenceDate.to": 1860},
       "A) 1860 residence, Hunter, Jessamine Co. KY (who is still there)")

search({"q.surname": "Hunter", "q.surname.exact": "on",
        "q.deathLikePlace": "Jessamine, Kentucky, United States", "q.deathLikePlace.exact": "on",
        "q.deathLikeDate.from": 1850, "q.deathLikeDate.to": 1885},
       "B) deaths, Hunter, Jessamine Co. KY, 1850-1885 (exact place)")

search({"q.givenName": "Thomas", "q.givenName.exact": "on", "q.surname": "Hunter", "q.surname.exact": "on",
        "q.anyPlace": "Jessamine, Kentucky, United States", "q.anyPlace.exact": "on"},
       "C) any record, Thomas Hunter, Jessamine Co. KY")
