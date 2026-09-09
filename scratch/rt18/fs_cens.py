# -*- coding: utf-8 -*-
"""RT0021 probe: Hunter heads of household, Jessamine Co. KY, 1810/1820/1830 censuses.
A father of Thomas (b.~1800) and Richmond P. (b.~1806) must show the right age brackets.
Read-only; nothing captured."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

def search(year, wait=16):
    params = {"q.surname": "Hunter", "q.surname.exact": "on",
              "q.residencePlace": "Jessamine, Kentucky, United States", "q.residencePlace.exact": "on",
              "q.residenceDate.from": year, "q.residenceDate.to": year}
    url = "https://www.familysearch.org/search/record/results?" + urllib.parse.urlencode(params)
    print("=" * 72); print("CENSUS", year); print("URL:", url)
    bw.navigate(url, wait=8.0); time.sleep(wait)
    txt = str(bw.evaluate("document.body.innerText") or "")
    i = txt.find("Results")
    body = txt[i if i >= 0 else 0:][:7000]
    for l in [x.strip() for x in body.split("\n") if x.strip()][:120]:
        print(l[:160])

for y in (1810, 1820, 1830):
    search(y)
