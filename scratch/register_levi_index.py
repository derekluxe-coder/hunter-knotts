# -*- coding: utf-8 -*-
"""4 Sep, batch 6 (bounded): register the FS 1900/1910 census INDEX records for
the Levi Hunter household as corroborating sources. The census images are
already held (media/159, media/161, read at magnification with honest gaps);
these indexes independently agree on the roster and speak at three of those
gaps: (1) the 1889 son the image read left illegible = ALLEN G (1900) /
ALLEN THURMAN (1910), agreeing with the obit's 'Thurman'; (2) the 1910 'Jessie'
row the image read produced is ABSENT from the index, which instead carries
Bessie (12) and Inez (5) — noted, not adjudicated; (3) full months/ages as
indexed. Indexes are finding aids (E0227 precedent): they corroborate, the
image decides."""
import json, io

WS = r"C:\Users\derek\hunter-knotts"
S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
sid = {s["id"]: s for s in S}
byid = {e.get("event_id"): e for e in E}

F1900 = "fs:1900-census-Levi-Hunter-MM16-TMP"
F1910 = "fs:1910-census-Levi-Hunter-MKP9-S2S"

if F1900 not in sid:
    S.append({"id": F1900, "image": None, "thumb": None, "on_server": False,
     "image_pending": True,
     "caption": ("FamilySearch index entry, 1900 U.S. census, Levi L Hunter household, Center, Taylor Township, "
         "Howard, Indiana (the census image is already held as media/159). Read in the research browser 4 Sep 2026. "
         "The index reads the household: Levi L (40, b. Mar 1860 KY, m. 1881), Martha E (40, KY), children Clery W "
         "(19, KY), Allen G (11, KY), Dea M (9, KY), Ada Z (7, IN), Bessie (4, IN), Myrtie M (5, IN), Elsie M (1, IN)."),
     "repository": "FamilySearch, United States Census, 1900 (index record MM16-TMP)",
     "citation": "1900 U.S. Census, Center Twp., Howard Co., Indiana, Levi L. Hunter household; FamilySearch index ark:/61903/1:1:MM16-TMP, read 4 Sep 2026.",
     "transcription": ("Levi L Hunter Son-list: Clery W Hunter (Son, M, 19, Kentucky); Allen G Hunter (Son, M, 11, "
         "Kentucky); Dea M Hunter (Son, M, 9, Kentucky); Ada Z Hunter (Daughter, F, 7, Indiana); Bessie Hunter "
         "(Daughter, F, 4, Indiana); Myrtie M Hunter (Daughter, F, 5, Indiana); Elsie M Hunter (Daughter, F, 1, "
         "Indiana); Martha E Hunter (Wife, F, 40, Kentucky). Marriage 1881. Father's Birthplace Kentucky; Mother's "
         "Birthplace Kentucky."),
     "attached_to": [],
     "image_pending_reason": "FS page images cannot be copied from this driver (known limitation); the SAME census page is already published as media/159 — this debt closes if media/159 is accepted as the image of record.",
     "verified_against_image": "Index read in the research browser beside its image link, 4 Sep 2026; cross-checked against the record's own magnified image read (E0031).",
     "capture_attempted": "FS viewer route (known: canvas tainted, download writes to Derek's disk); image already held as media/159, captured 30 Aug 2026."})
    sid[F1900] = S[-1]

if F1910 not in sid:
    S.append({"id": F1910, "image": None, "thumb": None, "on_server": False,
     "image_pending": True,
     "caption": ("FamilySearch index entry, 1910 U.S. census, Levi L Hunter household, Clay, Howard, Indiana "
         "(the census image is already held as media/161). Read in the research browser 4 Sep 2026. "
         "The index reads: Levi L (50, KY, married), Martha E (49, KY), children Allen Thurman (21, KY), Dea M (19, KY), "
         "Ada Z (17, IN), Myrtie M (15, IN), Bessie (12, IN), Elsie M (9, IN), Eldo K (7, IN), Inez (5, IN). "
         "NOTE: the record's own image read produced a 'Jessie Dau 1-' row that this index does NOT carry."),
     "repository": "FamilySearch, United States Census, 1910 (index record MKP9-S2S)",
     "citation": "1910 U.S. Census, Clay Twp. [ED 37], Howard Co., Indiana, Levi L. Hunter household; FamilySearch index ark:/61903/1:1:MKP9-S2S, read 4 Sep 2026.",
     "transcription": ("Children: Allen Thurman Hunter (Son, M, 21, Kentucky); Dea M Hunter (Son, M, 19, Kentucky); "
         "Ada Z Hunter (Daughter, F, 17, Indiana); Myrtie M Hunter (Daughter, F, 15, Indiana); Bessie Hunter "
         "(Daughter, F, 12, Indiana); Elsie M Hunter (Daughter, F, 9, Indiana); Eldo K Hunter (Son, M, 7, Indiana); "
         "Inez Hunter (Daughter, F, 5, Indiana). Wife Martha E Hunter (49, Kentucky). Event Place (Original): Clay, "
         "137, Howard, Indiana."),
     "attached_to": [],
     "image_pending_reason": "FS page images cannot be copied from this driver; the SAME census page is already published as media/161.",
     "verified_against_image": "Index read in the research browser beside its image link, 4 Sep 2026; cross-checked against the record's own magnified image read (E0034).",
     "capture_attempted": "FS viewer route (known limitation); image already held as media/161, captured 30 Aug 2026."})
    sid[F1910] = S[-1]

h = byid["E0031"]
h["source_ids"] = list(dict.fromkeys((h.get("source_ids") or []) + [F1900]))
h["note"] = str(h.get("note") or "") + (" || 4 SEP 2026 — the FamilySearch index of this same page (ark MM16-TMP) "
    "independently reads the roster and NAMES the 1889 son this image read left illegible: ALLEN G (11, KY). It "
    "agrees on Clery W (19), Dea M (9), Ada Z (7), Myrtie M (5), Bessie (4), Elsie M (1) and the marriage year 1881. "
    "Index fills gaps; the image remains the record of what the census taker wrote.")
h2 = byid["E0034"]
h2["source_ids"] = list(dict.fromkeys((h2.get("source_ids") or []) + [F1910]))
h2["note"] = str(h2.get("note") or "") + (" || 4 SEP 2026 — the FamilySearch index of this same page (ark MKP9-S2S) "
    "reads: Allen THURMAN (21, KY) — full name, agreeing with the obit's 'Thurman of Clinton county' — plus Dea M "
    "(19), Ada Z (17), Myrtie M (15), Bessie (12), Elsie M (9), Eldo K (7), Inez (5). THE INDEX CARRIES NO 'JESSIE': "
    "the 'Jessie Dau 1-' row in this record's own image read is ABSENT from the index, which instead reads BESSIE "
    "(12) and INEZ (5). A J/B misread on one side or an indexing omission on the other — noted, not adjudicated; a "
    "higher-magnification re-capture of that row on media/161 is the named route.")

for p_ in P:
    if p_.get("ahn") == [16] or p_.get("ahn") == 16:
        p_["notes"] = (p_.get("notes") or []) + [
            "4 SEP 2026 — Martha's ten children are now ALL NAMED across the held records: Clery W (b. KY ~1881), "
            "Clara L. (1886–1900, E0024), Allen G/Thurman (b. KY ~1889), Dea M. (b. KY 1891), Ada Zoner (1893–1918, "
            "E0028), Myrtie M. (~1895), Bessie (~1896), Elsie M. (~1899), Eldo K. (~1903), Inez (~1905; the 1940 "
            "census's 'Inez Odom'). THE ONE UNPLACED NAME IN THE OBIT IS 'WILLARD HUNTER OF MIAMI COUNTY' (E0007) — "
            "no Willard appears in the 1900 or 1910 households; he is either a post-1910 child (Martha was 49 in "
            "1910), a previously-unnamed child who left home before 1900, or an obituary's error. The FS indexes "
            "(MM16-TMP, MKP9-S2S) now corroborate both households and carry no Willard. Route: the 1920 census "
            "(Jefferson Twp., Tipton Co. — FS result seen 4 Sep) and Miami-Co. records."]
        break

json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S), "| Levi person note added")
