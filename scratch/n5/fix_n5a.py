# -*- coding: utf-8 -*-
"""Gate repairs for batch N5 (8 Sep 2026):
   [P] the route_id / captured FIELDS were left out of the three new sources - the
       information was in the caption prose only, which the check cannot read.
   [D] four CONFIRMED events rest on one document each and carry no single_source_reason.
   verification gate: E0315's quote had no registered reading of its own.
"""
import json, os
REC = r"C:\Users\derek\hunter-knotts\record"
M362 = "media/362_1950_census_Monroe_Twp_Madison_IN_ED48-84_sheet32_Knotts_household.jpg"
M363 = "media/363_1950_census_Alexandria_Madison_IN_ED48-77_sheet22_Kilgore_household.jpg"
M364 = "media/364_1848_will_Samuel_Hunter_Senr_Jessamine_KY_Will_Book_G_p526.jpg"
ROUTE = {M362: ("RT0011", "2026-09-07T05:34:19"),
         M363: ("RT0012", "2026-09-07T05:34:19"),
         M364: ("RT0002", "2026-09-06T02:38:00")}

src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
n = 0
for s in src:
    if s.get("id") in ROUTE:
        s["route_id"], s["captured"] = ROUTE[s["id"]]; n += 1
assert n == 3, n
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("route_id/captured set on", n, "sources")

REASON = {
 "E0312": ("A federal population schedule is a primary, government-created record and the "
   "relationship it states is on its face; this event claims only that Duane C. Knotts headed "
   "this household in April 1950. Corroboration is OWED and named as a route: his own marriage "
   "record of 1950 and the Alexandria papers. Until one of those is captured this stands on the "
   "census alone, and it is still the first document of any kind for him - E0140 rests on the "
   "family card narrative."),
 "E0313": ("Same schedule, the line below. She is named only by a given name and an over-inked "
   "middle initial with the surname carried as a ditto rule, so the identification rests on her "
   "being the wife of Duane C. Knotts in this county in this year. Corroboration is OWED: the "
   "1950 marriage record and her May 1998 obituary, both named as routes."),
 "E0314": ("The household event rests on this schedule alone, but the man does not: image 360, "
   "his own 1908 Indiana birth certificate, is already in the record and gives the same name, the "
   "same city and a birth date consistent with his age here. The three children named beside him "
   "match, independently, the sibling set attributed to his daughter. Corroboration of the "
   "household itself is OWED: a city directory for 720 W. Adams, or his 1979 obituary."),
 "E0315": ("She is named by a given name only, with the surname carried as a ditto rule and no "
   "maiden name anywhere on the sheet. The event claims only that a Margaret was the wife in this "
   "household in April 1950; the identification as ahn 15 rests on the marriage and is stated as "
   "such in ID006. Corroboration is OWED and is the route that would settle it: the Kilgore x "
   "Hatton marriage record, and her own 1980 death record."),
}
ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
n = 0
for e in ev:
    if e["event_id"] in REASON:
        e["single_source_reason"] = REASON[e["event_id"]]; n += 1
assert n == 4, n
json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("single_source_reason set on", n, "events")

rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
assert not any(r["reading_id"] == "E0315-line21" for r in rd)
base = [r for r in rd if r["reading_id"] == "E0314-household"][0]
rd.append({"reading_id": "E0315-line21", "image": base["image"], "image_sha256": base["image_sha256"],
    "box_fractional": base["box_fractional"], "scale": base["scale"],
    "text_read": "[ditto], Margaret | Wife",
    "note": ("Line 21 of the same read crop as E0314-household. cowork-opus and cowork-fable, four "
             "padded controls each, all passed, both CONFIDENCE high, agreed. The surname box holds a "
             "ditto rule; no maiden name and no middle initial appear anywhere on the line."),
    "hand": "handwritten", "engine_targets": ["kn1950-alx-l2124"]})
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("readings ->", len(rd))
