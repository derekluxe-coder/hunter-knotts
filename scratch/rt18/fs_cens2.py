# -*- coding: utf-8 -*-
"""RT0021 probe 2: 1830 Jessamine, 1820/1830 Madison Hunter households; and Richmond Hunter b.~1806."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

def run(label, params, lines=120, wait=15):
    url = "https://www.familysearch.org/search/record/results?" + urllib.parse.urlencode(params)
    print("=" * 72); print(label); print("URL:", url)
    bw.navigate(url, wait=8.0); time.sleep(wait)
    txt = str(bw.evaluate("document.body.innerText") or "")
    i = txt.find("Results")
    body = txt[i if i >= 0 else 0:][:7000]
    for l in [x.strip() for x in body.split("\n") if x.strip()][:lines]:
        if l in ("More", "Principal", "Links", "Name\tEvents\tRelationships"): continue
        print(l[:160])

def census(county, year):
    return {"q.surname": "Hunter", "q.surname.exact": "on",
            "q.residencePlace": "%s, Kentucky, United States" % county, "q.residencePlace.exact": "on",
            "q.residenceDate.from": year, "q.residenceDate.to": year}

run("1820 Jessamine (page 2 of the 9)", dict(census("Jessamine", 1820), **{"offset": 20}))
run("1830 Jessamine", census("Jessamine", 1830))
run("1820 Madison", census("Madison", 1820))
run("Richmond Hunter, Kentucky, any record",
    {"q.givenName": "Richmond", "q.givenName.exact": "on", "q.surname": "Hunter", "q.surname.exact": "on",
     "q.anyPlace": "Kentucky, United States", "q.anyPlace.exact": "on"})
