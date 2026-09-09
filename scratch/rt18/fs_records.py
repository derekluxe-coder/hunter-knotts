# -*- coding: utf-8 -*-
"""RT0020 probe: FamilySearch INDEXED records search (not images) for Hunter deaths in
Jessamine Co., Kentucky. Kentucky's county death registers 1852-62 and 1874-78 name the
deceased's father and mother, which is what slot 128/129 needs. Read-only."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

def search(params, label, wait=16):
    url = "https://www.familysearch.org/search/record/results?" + urllib.parse.urlencode(params)
    print("=" * 72); print(label); print("URL:", url)
    bw.navigate(url, wait=8.0); time.sleep(wait)
    txt = str(bw.evaluate("document.body.innerText") or "")
    i = txt.find("Results")
    if i < 0: i = 0
    body = txt[i:i + 5000]
    for l in [x.strip() for x in body.split("\n") if x.strip()][:110]:
        print(l[:170])

search({"q.surname": "Hunter", "q.deathLikePlace": "Jessamine, Kentucky, United States",
        "q.deathLikeDate.from": 1850, "q.deathLikeDate.to": 1885, "f.recordCountry": "United States"},
       "A) all Hunter deaths, Jessamine Co. KY, 1850-1885")
search({"q.givenName": "Thomas", "q.surname": "Hunter", "q.deathLikePlace": "Kentucky, United States",
        "q.deathLikeDate.from": 1850, "q.deathLikeDate.to": 1885},
       "B) Thomas Hunter deaths, Kentucky, 1850-1885")
