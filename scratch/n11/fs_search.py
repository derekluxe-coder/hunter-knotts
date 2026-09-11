# -*- coding: utf-8 -*-
"""Round-robin locating searches: FamilySearch INDEXED records (read-only, lane A).
One search per priority line's top open slot. Nothing is captured here; this names
the record so a route line can be written before anything is opened."""
import sys, time, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

def search(params, label, lines=70, wait=15):
    url = "https://www.familysearch.org/search/record/results?" + urllib.parse.urlencode(params)
    print("=" * 78); print(label); print("URL:", url)
    bw.navigate(url, wait=8.0); time.sleep(wait)
    txt = str(bw.evaluate("document.body.innerText") or "")
    i = txt.find("Results")
    body = txt[i if i >= 0 else 0:][:7000]
    for l in [x.strip() for x in body.split("\n") if x.strip()][:lines]:
        print(l[:165])

WHICH = sys.argv[1] if len(sys.argv) > 1 else "all"

if WHICH in ("all", "knotts98"):
    search({"q.givenName": "Susan~", "q.surname": "Knott~",
            "q.deathLikePlace": "Indiana, United States",
            "q.deathLikeDate.from": 1890, "q.deathLikeDate.to": 1945},
           "A) ahn 49 Susannah Knotts's OWN death record (Indiana 1899+ names her parents -> slots 98/99)")

if WHICH in ("all", "knotts96"):
    search({"q.surname": "Knott~", "q.surname.exact": "on",
            "q.residencePlace": "Rush, Indiana, United States",
            "q.residenceDate.from": 1850, "q.residenceDate.to": 1850},
           "B) ahn 48's childhood household: Knott(s) in Rush Co., Indiana, 1850 census")

if WHICH in ("all", "sherry"):
    search({"q.surname": "Sherry", "q.surname.exact": "on",
            "q.residencePlace": "Rush, Indiana, United States",
            "q.residenceDate.from": 1860, "q.residenceDate.to": 1860},
           "C) ahn 49's childhood household: Sherry in Rush Co., Indiana, 1860 census")

if WHICH in ("all", "birk"):
    search({"q.surname": "Birkenbine~",
            "q.anyPlace": "Lancaster, Pennsylvania, United States"},
           "D) slots 184/185: Birkenbine in Lancaster Co., Pennsylvania (the only pre-1850 lead)")

if WHICH == "sus2":
    search({"q.givenName": "Susan~", "q.surname": "Knott~",
            "q.spouseGivenName": "Joseph", "q.spouseSurname": "Knott~",
            "q.anyPlace": "Indiana, United States"},
           "A2) ahn 49 by SPOUSE: any Indiana record of a Susan* Knott(s) whose husband is Joseph")

if WHICH == "sus3":
    search({"q.givenName": "Susan~", "q.surname": "Knott~",
            "q.birthLikeDate.from": 1845, "q.birthLikeDate.to": 1856,
            "q.deathLikePlace": "Madison, Indiana, United States"},
           "A3) ahn 49's own death, Madison Co. Indiana, born about 1845-1856")

if WHICH == "k1880":
    search({"q.givenName": "Joseph", "q.surname": "Knott~",
            "q.residencePlace": "Rush, Indiana, United States",
            "q.residenceDate.from": 1880, "q.residenceDate.to": 1880,
            "f.recordType": "1"},
           "E) RT0031: the 1880 household, Union Township, Rush County", lines=40)

if WHICH == "k1880b":
    search({"q.surname": "Knott~", "q.surname.exact": "on",
            "q.residencePlace": "Union Township, Rush, Indiana, United States",
            "q.residencePlace.exact": "on",
            "q.residenceDate.from": 1880, "q.residenceDate.to": 1880},
           "E2) RT0031: every Knott(s) enumerated in Union Township, Rush Co., 1880", lines=60)
