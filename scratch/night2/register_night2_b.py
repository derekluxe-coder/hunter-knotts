# -*- coding: utf-8 -*-
"""Night 2 (6 Sep 2026), batch B: the two Knotts documents opened under routes RT0004 (slot 97) and RT0005 (slot 99).

  351  1900 U.S. census, Monroe Twp, Madison Co., Indiana, sheet 8 B, the Joseph Knott(s) household (dwelling 158,
       family 160) - the sheet E0165 cites from prose only. Ancestry's index reads the third person as 'P Knotts,
       MOTHER'; the orchestrator's first look at the faint scan reads the relation word as a longer word resembling
       'Daughter' and the name as 'Pear[l?] M' (age 20, b. Dec 1880). NOTHING is changed on that look: the cell goes
       to two blind readers with controls (engine runs kn1900-rel / kn1900-name) before any event is written.
  352  Lelia (Knotts) Vannatter's 1900 Indiana death certificate (Delaware Co.; father Joseph Knotts, mother's
       maiden name line 'Susana' only).
"""
import json, io, hashlib, os, datetime as dt
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
Image.MAX_IMAGE_PIXELS = None

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    im = Image.open(src).convert("RGB"); im.save(dst, quality=95); w, h = im.size
    t = im.copy(); t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16], (w, h)

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
ids = {s["id"] for s in S}
cap_ts = lambda p: dt.datetime.fromtimestamp(os.path.getmtime(os.path.join(WS, "scratch", p))).strftime("%Y-%m-%dT%H:%M:%S")

M351 = "media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
M352 = "media/352_Vannatter_Lelia_Knotts_1900_Indiana_death_certificate_Delaware_Co.jpg"
items = [
 (M351, "knotts_1900_Monroe_sheet8.jpg", "RT0004",
  "CAPTURED 6 Sep 2026 (night shift, lane B; research browser, native tile capture of Ancestry's frame - a FAINT, low-contrast scan) - 1900 U.S. CENSUS, Twelfth Census, Schedule No. 1 - Population: State Indiana, County Madison, Monroe Township, town Alexandria [as written on the header line], Supervisor's District [illegible], Enumeration District 95, Sheet No. 8, side B, enumerated 15 June 1900, enumerator [signature not resolved on this scan]. The KNOTTS household, dwelling 158, family 160, five lines in the lower-middle of the sheet: 'Knotts Joseph - Head - W M - [month] 18[4?][1?] - 59 - M - 2[8?]' ; 'Susanna - Wife' ; a THIRD person whose given name the orchestrator reads as 'Pear[l?] M' with a relation word LONGER than 'Wife' or 'Mother' (resembling 'Daughter'), 'W F Dec 1880 20 S' ; 'Grover - Son - W M Jan 188[6?]' ; 'Flossie - Daughter'. Ancestry's index calls the third person 'P Knotts, Mother'. THE RELATION AND NAME CELLS OF THE THIRD LINE ARE SENT TO THE READING ENGINE (two strong readers, controls Head/Wife/Son) BEFORE THE RECORD SAYS EITHER WAY. Nativity columns for the family read 'Indiana' throughout on the orchestrator's look, not yet engine-read.",
  "1900 U.S. census, Madison County, Indiana, population schedule, Monroe Township, Enumeration District 95, sheet 8 B, dwelling 158, family 160, Joseph Knotts household; NARA microfilm T623, roll 386; Ancestry '1900 United States Federal Census' (collection 7602), image 4118637_00405 (record 13597443 for Grover Knott); captured 6 Sep 2026.",
  "NARA T623 roll 386 via Ancestry collection 7602; viewer https://www.ancestry.com/imageviewer/collections/7602/images/4118637_00405"),
 (M352, "vannatter_lelia_1900_dc.jpg", "RT0005",
  "CAPTURED 6 Sep 2026 (night shift, lane B; research browser, native tile capture) - INDIANA STATE BOARD OF HEALTH, CERTIFICATE AND RECORD OF DEATH, Delaware County, town 'Slickville' [as written], Health Officer's Record Number 83, stamped 279: 'Lola Vannatter' on the physician's half / 'Lelia Vannatter' on the Record of Death; date of death April 19, 1900; attended April 12 to Ap 19; disease causing death Measles (duration 4 days of eruption), immediate cause Pneumonia (36 hours), contributory 'Confinement'; witness 20th day of April 1900, O. S. Coffin M.D., Alexandria Ind. RECORD OF DEATH: age 27 years 3 months 1 day; sex female, color white, Married; residence Delaware Co; occupation Domestic; birthplace Ind; place of death Del Co; FATHER'S NAME IN FULL 'Joseph Knotts'; father's birthplace Ind; MOTHER'S MAIDEN NAME IN FULL 'Susana' (a given name only - no surname written); mother's birthplace Ind; place of burial 'Mt Pisga[h?] Cem[etery]' [reading not settled]; reported by O. S. Coffin M.D., Alexandria; date of burial Apr 21, 1900; undertaker B. E. Dow[?], Alexandria, Ind. Orchestrator read at native resolution; the two parent lines are to be engine-read before any event cites them.",
  "Indiana State Board of Health, Certificate and Record of Death, Lelia Vannatter, Delaware County, 19 April 1900, Health Officer's Record No. 83; Indiana Archives and Records Administration, Indiana Death Certificates 1899-1900, roll 06; Ancestry 'Indiana, U.S., Death Certificates, 1899-2017' (collection 60716), image 45232_354298-02550, record 1063217; captured 6 Sep 2026.",
  "Indiana Archives and Records Administration via Ancestry collection 60716; viewer https://www.ancestry.com/imageviewer/collections/60716/images/45232_354298-02550"),
]
for mid, src, route, caption, citation, repo in items:
    assert mid not in ids, mid + " already registered"
    sha, (w, h) = add_media(os.path.join(WS, "scratch", src), os.path.basename(mid))
    S.append({"id": mid, "image": mid, "thumb": "mediacat/%s_t.jpg" % os.path.basename(mid).split("_")[0], "on_server": True,
      "caption": caption + " [%dx%d px; sha256 %s]" % (w, h, sha),
      "repository": repo, "citation": citation, "transcription": None, "attached_to": [],
      "verified_against_image": "Orchestrator read at native resolution, 6 Sep 2026 (night shift); blind engine reads pending on the decisive cells.",
      "route_id": route, "captured": cap_ts(src)})
    print("registered", mid, sha, w, h, cap_ts(src))
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [48]:
        p["source_ids"] = (p.get("source_ids") or []) + [M351, M352]
        p["notes"] = (p.get("notes") or []) + [
         "6 SEP 2026 (night shift): THE 1900 SHEET ITSELF IS NOW ON FILE (image 351) - E0165 had rested on prose. CAUTION RAISED, NOT YET DECIDED: Ancestry's index (and this record's earlier prose) call the household's third person 'P. Knotts, MOTHER'; on the sheet the orchestrator reads that line as 'Pear[l?] M', relation a long word resembling 'Daughter', 'W F Dec 1880 20 S'. If the blind readers confirm 'Daughter', the 'paternal grandmother in the house' claim falls and slot 97 loses that lead; the cell is in the reading engine (runs kn1900-rel-line70 / kn1900-name-line70). ALSO: Lelia (Knotts) Vannatter, 27, d. 19 Apr 1900 Delaware Co. IN, father 'Joseph Knotts' (b. Ind), mother 'Susana' (b. Ind), physician of Alexandria - a daughter of a Joseph and Susana Knotts of the Alexandria neighbourhood (image 352); the certificate's mother's-maiden-name line carries the given name only, so Susanna's surname is still unknown. Ancestry's death-certificate index lists further children of a 'Joseph Knotts' and 'Susan(n)a': Cora Fanny, Flora Cona, Pearl W., and a 'Susan' - their certificates (later decades, which do carry the mother's maiden surname) are the next captures for slot 99.",]
    if p.get("ahn") == [49]:
        p["source_ids"] = (p.get("source_ids") or []) + [M351, M352]
        p["notes"] = (p.get("notes") or []) + [
         "6 SEP 2026 (night shift): daughter Lelia's 1900 death certificate (image 352) writes the mother's maiden name as 'Susana' - given name only, no surname - so this document does NOT supply her maiden name; the later children's certificates (Cora Fanny, Flora Cona, Pearl W. per Ancestry's index under father Joseph Knotts) are the route. The 1900 sheet (image 351) is on file; her line reads 'Susanna - Wife' with Indiana nativity on the orchestrator's look."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))
print("DONE batch B")
