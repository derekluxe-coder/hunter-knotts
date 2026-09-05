# -*- coding: utf-8 -*-
"""4 Sep, batch 1b: file the source-scout negatives (scratch/source_scout_4sep.md)
into record/negatives.json. The scout's POSITIVE route verifications are route
notes, not facts, and stay in the scout file; only dead routes are logged here."""
import json, io
WS = r"C:\Users\derek\hunter-knotts"
N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
have = {json.dumps(n.get("searched_for", ""))[:60] for n in N}
new = [
 {"negative_id": "N026", "date": "2026-09-04",
  "searched_for": "Reclaim the Records holdings for Kentucky or Indiana (any vital-records set usable for the Madison-Co.-IN and Jessamine-Co.-KY lines)",
  "where": "reclaimtherecords.org/records/ (menu read 4 Sep 2026); their to-do list at reclaimtherecords.org/the-to-do-list/",
  "result": "NOT FOUND — the records menu lists CT, MD, MS, MO, National, NE, NJ, NYC, NYS, WA, WY only; NO Kentucky, NO Indiana. The to-do page returns HTTP 404. Not a route for either state.",
  "next": "Re-check only if RTR announces a KY/IN project; the scout file records the proof URLs.",
  "source_ids": [], "note": "Route verified as part of the rule-18 source scout for the four zero-found Madison-Co.-IN ancestors (scratch/source_scout_4sep.md §NEGATIVES)."},
 {"negative_id": "N027", "date": "2026-09-04",
  "searched_for": "Madison County, Indiana newspapers (Alexandria Times-Tribune, Anderson papers) in the free Hoosier State Chronicles portal",
  "where": "newspapers.library.in.gov browse-by-title list, 319 county titles read 4 Sep 2026",
  "result": "NOT FOUND — no Alexandria or Anderson titles; the only 'Madison' papers are Madison, JEFFERSON County. The Alexandria Times-Tribune remains reachable via newspapers.com paper 3383 (144,653 pages 1905-2022, subscription trial clock) and free on-site at the Alexandria-Monroe Public Library (microfilm 1905-2022, staff obit help).",
  "next": "Use newspapers.com before the Publisher Extra trial dies (~10 Sep 2026 per NEXT_SESSION); the library route needs no login but is on-site.",
  "source_ids": [], "note": "Free-route check for the Kilgore/Hatton obit route (rule 18: try free archives first)."},
 {"negative_id": "N028", "date": "2026-09-04",
  "searched_for": "The free standalone SSDI at ssdi.rootsweb.com (for Fred Kilgore 1979, Margaret Hatton Kilgore 1980, Herman Hatton, Myrtle McDermott death corroboration)",
  "where": "ssdi.rootsweb.com fetched 4 Sep 2026",
  "result": "GONE — the host now 301-redirects to rootsweb.com home; the standalone SSDI search no longer exists. SSDI remains at FamilySearch collection 1202535 (login) or Ancestry.",
  "next": "FS 1202535 via the research browser when an SSDI corroboration is wanted.",
  "source_ids": [], "note": "Exact behavior logged so the next session does not rediscover it."},
 {"negative_id": "N029", "date": "2026-09-04",
  "searched_for": "FamilySearch catalog film/item numbers for 'Madison, Indiana, United States' vital records (for the ~1908 Hatton-McDermott and ~1930 Kilgore-Hatton marriage films)",
  "where": "familysearch.org/search/catalog/results?count=50&query=+place:%22Madison,+Indiana,+United+States%22 in the research browser, 4 Sep 2026",
  "result": "PARTIAL — the place search renders the subject panel (Vital records 6 · Vital records - Indexes 6) but the item/film LIST did not render in this driver. Same limitation family as the known 'FS image viewer controls never operable' note. Counts proven, film numbers not.",
  "next": "FS collection 1410397 (Indiana Marriages 1811-2019) browse waypoints are the working alternative — proven in-record (1904/1929/1951 licences); the county is Madison and the era ~1908/~1930 sits inside its coverage.",
  "source_ids": [], "note": "Held as a negative because the determinate catalog route was not completable in this driver; the waypoint route replaces it."},
 {"negative_id": "N030", "date": "2026-09-04",
  "searched_for": "KDLA vital-statistics research page at its previously-recorded URL",
  "where": "kdla.ky.gov (old vitalstats URL) fetched 4 Sep 2026",
  "result": "MOVED — old URL 404; current page is kdla.ky.gov/Archives-and-Reference/Pages/Research-Guides.aspx and states the coverage: Vital Statistics (Birth, Marriage, Death) 1852-1910, microfilm rolls by county; reference email KDLA.Archives@ky.gov, (502) 564-1770.",
  "next": "Current URL is the citable one for the KY side; post-1910 KY deaths go to FS 1417491 / Ancestry 1222 (both proven in-record).",
  "source_ids": [], "note": "URL-rot record so the citation stays current."}]
for n in new:
    k = json.dumps(n["searched_for"])[:60]
    if k not in have:
        N.append(n)
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))
