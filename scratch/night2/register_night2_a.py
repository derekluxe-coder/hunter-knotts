# -*- coding: utf-8 -*-
"""Night 2 (6 Sep 2026), batch A: the index pages opened for slot 128 (Thomas Hunter's parents).

Registers as media (routes RT0001/RT0002/RT0003 written BEFORE the captures; check P):
  342  Madison Co. KY Order Book E title card (frame 3 of media 007646920)
  343-345  Order Book E (1819-27) clerk's index, letter H, frames 17-19 - NO Hunter entry (negative N043)
  346-350  Jessamine Co. KY General Index to Wills etc. (media 004818813), letter H, frames 38-42 -
           every HUNTER probate entry 1799-1870s, read at native resolution by the orchestrator
Nothing here fills a slot. The Hunter entries are the route list for the will-book captures that follow.
"""
import json, io, hashlib, os, datetime as dt
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
Image.MAX_IMAGE_PIXELS = None

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    im = Image.open(src).convert("RGB")
    im.save(dst, quality=95)
    w, h = im.size
    t = im.copy(); t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16], (w, h)

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
ids = {s["id"] for s in S}
cap_ts = lambda p: dt.datetime.fromtimestamp(os.path.getmtime(os.path.join(WS, "scratch", p))).strftime("%Y-%m-%dT%H:%M:%S")

VIEW = "https://www.ancestry.com/imageviewer/collections/9066/images/{}_{:05d}"
OB = "007646920"; GI = "004818813"

items = [
 ("342", "madison_ob_EG_img003.jpg", "342_Madison_KY_Order_Book_E_1819-27_title_card_frame003.jpg", "RT0003",
  "CAPTURED 6 Sep 2026 (night shift, lane A; research browser, native-resolution tile capture) - the microfilm title card of MADISON COUNTY, KENTUCKY, ORDER BOOK VOL. E, 1819-27 (frame 3 of Ancestry 9066 browse volume 'Order Books, Vol E-G, 1819-1839', media 007646920, 826 frames; frame 4 = 'Microfilmed by the Genealogical Society, Salt Lake City, Utah, at Madison County, Ky., March 1959, reduction 15'; frame 5 = BEGIN). Identifies the volume whose index is images 343-345.",
  "Madison County, Kentucky, County Court Order Book E (1819-1827), microfilm title card; FHL/GSU filming March 1959; Ancestry 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Madison > Order Books, Vol E-G, 1819-1839, image 3 of 826; captured 6 Sep 2026.", (OB, 3)),
 ("343", "madison_ob_EG_img017.jpg", "343_Madison_KY_Order_Book_E_index_H_p1_frame017.jpg", "RT0003",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture, two-page spread) - MADISON COUNTY ORDER BOOK E (1819-27), the clerk's own alphabetical index at the front of the volume: RIGHT page = letter H, first page (entries in page order, pp. 5-112: Hubbard John, Hill Martin, Ham Elizabeth, Halley Francis, Harris Thomas, Harris Patsy, Harris Robert, Hockersmith John, Hughes to Sullinger, Harris Thomas, Hurn Lucy, Hubbard John, Hill John, Haskell Bazel, Halley Nancy, Holeman Joseph, Hawkins Squire, Hall v Clarke, Hardwick Mitchell, Halley Presley, Hume Benjamin, Holeman Joseph, Ham Sheltons Exors, Halley Nancy, Halley Francis, Hooton Thomas, Ham John, Hume Benjamin, Halley Francis, Ham Neppy, Halley Francis, Hill Thomas, Horton Thomas, Hannah (a slave), Hays Peter, Ham Neppy, Harris Overton). LEFT page = tail of G. NO HUNTER on this page. Orchestrator read at native resolution in three bands (not a blind engine read; N043).",
  "Madison County, Kentucky, County Court Order Book E (1819-1827), front index, letter H p. 1; Ancestry collection 9066, browse Madison > Order Books, Vol E-G, 1819-1839, image 17 of 826; captured 6 Sep 2026.", (OB, 17)),
 ("344", "madison_ob_EG_img018.jpg", "344_Madison_KY_Order_Book_E_index_H_p2-3_frame018.jpg", "RT0003",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture, two-page spread) - MADISON COUNTY ORDER BOOK E (1819-27) front index, letter H, second and third pages (pp. 128-365 of the order book: Holeman, Howard, Hopkins, Hays, Halley, Ham, Hawkins, Harris, Hume, Herndon(?), Hoppin, Hill, Haggard, Homan, Hicatte, Haskell, Hardister, Henson ... ). NO HUNTER on either page. Orchestrator read at native resolution in six bands (not a blind engine read; N043).",
  "Madison County, Kentucky, County Court Order Book E (1819-1827), front index, letter H pp. 2-3; Ancestry collection 9066, browse Madison > Order Books, Vol E-G, 1819-1839, image 18 of 826; captured 6 Sep 2026.", (OB, 18)),
 ("345", "madison_ob_EG_img019.jpg", "345_Madison_KY_Order_Book_E_index_H_p4_and_I_frame019.jpg", "RT0003",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture, two-page spread) - MADISON COUNTY ORDER BOOK E (1819-27) front index: LEFT page = letter H, fourth (last) page (pp. 380-490: Hume George, Hubbard John's widow, Hill James, Hern Thos, Hubbard John's Admrs, Hawkins Cary Allen, Hays Peter, Hubbard John, Hardister to Greenhalgh, Hern to Clarke, Hill Sarah, Hardin James, Harris Robert, Haggard Edmund, Ham Joel, Herin Jackson, Haskell Bazel, Hume Sarah Ann, Hyle Jos, Howard Tho C, Hays Arthur); RIGHT page = letter I/J. NO HUNTER. Orchestrator read at native resolution in two bands (not a blind engine read; N043).",
  "Madison County, Kentucky, County Court Order Book E (1819-1827), front index, letter H p. 4 and letter I; Ancestry collection 9066, browse Madison > Order Books, Vol E-G, 1819-1839, image 19 of 826; captured 6 Sep 2026.", (OB, 19)),
 ("346", "jess_gi_img038.jpg", "346_Jessamine_KY_General_Index_Wills_H_p1_frame038_Hunter_Henry.jpg", "RT0002",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture) - JESSAMINE COUNTY COURT, 'GENERAL INDEX TO WILLS, ETC.' (typed consolidated index; columns Wills / Appraisements / Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements / Guardians' Reports / Guardians' Settlements / ... / Divisions & Dowers / Miscellaneous / Bundle, each Book+Page), letter H, FIRST page (Books A-D, from 1799). The only HUNTER on this page: 'Hunter, Henry - Wills A 304; Appraisements [ditto=A] 347; Sale Bills A 345' (the 1810 will already read and excluded as Thomas's father in an earlier session). Orchestrator read at native resolution; a ditto mark in a column repeats the last book letter written above it in that column.",
  "Jessamine County, Kentucky, County Court, General Index to Wills, etc. (1799-1865+), letter H p. 1; Ancestry collection 9066, browse Jessamine > General Index, 1799-1865, image 38 of 109; captured 6 Sep 2026.", (GI, 38)),
 ("347", "jess_gi_img039.jpg", "347_Jessamine_KY_General_Index_Wills_H_p2_frame039_Hunter_John_F.jpg", "RT0002",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture) - JESSAMINE COUNTY 'GENERAL INDEX TO WILLS, ETC.', letter H, SECOND page (Books D-F, c. 1826-1840). The only HUNTER on this page: 'Hunter, John - Appraisements F 115; Sale Bills F 116; Settlements of Ex'ors & Ad'rs [ditto=F] 290' (no will column entry: an intestate estate). Orchestrator read at native resolution.",
  "Jessamine County, Kentucky, County Court, General Index to Wills, etc., letter H p. 2; Ancestry collection 9066, browse Jessamine > General Index, 1799-1865, image 39 of 109; captured 6 Sep 2026.", (GI, 39)),
 ("348", "jess_gi_img040.jpg", "348_Jessamine_KY_General_Index_Wills_H_p3_frame040_Hunter_Jno_Saml.jpg", "RT0002",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture) - JESSAMINE COUNTY 'GENERAL INDEX TO WILLS, ETC.', letter H, THIRD page (Books F-H, c. 1840-1855). HUNTER entries: 'Hunter, Jno. - Appraisements [ditto=G] 98; Settlements of Ex'ors & Ad'rs [ditto=G] 217' and 'Hunter, Sam'l - Wills [ditto=G] 526; Appraisements [ditto=G] 529; Sale Bills [ditto=G] 544; Settlements of Ex'ors & Ad'rs H 108-328'. (Also 'Hunt, Wilson H - Wills G 447' - Hunt, not Hunter.) The book letter for the dittos is G: the last letter written above in each column is 'Hawkins, Jas - Wills G 55, Appraisements [\"] 98, Sale Bills [\"] 96' and, in the Settlements of Ex'ors column, 'Hines, Martha ... G 213'. Orchestrator read at native resolution; SAMUEL HUNTER'S WILL (Will Book G p. 526) is the record named for the next capture.",
  "Jessamine County, Kentucky, County Court, General Index to Wills, etc., letter H p. 3; Ancestry collection 9066, browse Jessamine > General Index, 1799-1865, image 40 of 109; captured 6 Sep 2026.", (GI, 40)),
 ("349", "jess_gi_img041.jpg", "349_Jessamine_KY_General_Index_Wills_H_p4_frame041_Hunter_Nathl_Moses.jpg", "RT0002",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture) - JESSAMINE COUNTY 'GENERAL INDEX TO WILLS, ETC.', letter H, FOURTH page (Books H-J, c. 1849-1865). HUNTER entries: 'Hunter, Nath'l - Appraisements [H] 380; Sale Bills [H] 382; Settlements of Ex'ors & Ad'rs I 237 / H 575'; 'Hunter, Mary E. - Guardians' Settlements H 413'; 'Hunter, Henry's Children - Guardians' Settlements [H] 422'; 'Hunter, Athy - Appraisements [I] 31; Sale Bills [I] 37; Settlements of Ex'ors [I] 534; Settlements [I] 236'; 'Hunter, Moses - Wills I 192 / 185; Appraisements [I] 205; Sale Bills [I] 409 / 210; Settlements of Ex'ors K 77-145; Settlements L 102-223 / J 20-233'; 'Hunter, Mary - Wills [I] 469'; 'Hunter, Jos. - Appraisements [I] 511; Sale Bills [I] 510; Settlements of Ex'ors [I] 753'. Orchestrator read at native resolution; bracketed book letters are dittos resolved from the column above and are to be confirmed on the page.",
  "Jessamine County, Kentucky, County Court, General Index to Wills, etc., letter H p. 4; Ancestry collection 9066, browse Jessamine > General Index, 1799-1865, image 41 of 109; captured 6 Sep 2026.", (GI, 41)),
 ("350", "jess_gi_img042.jpg", "350_Jessamine_KY_General_Index_Wills_H_p5_frame042_Hunter_JtoL.jpg", "RT0002",
  "CAPTURED 6 Sep 2026 (night shift, lane A; native-resolution tile capture) - JESSAMINE COUNTY 'GENERAL INDEX TO WILLS, ETC.', letter H, FIFTH page (Books J-L, 1860s-1870s+). HUNTER entries: 'Hunter, Henry - Wills J 140; Appraisements J 142; Sale Bills K 70 / J 143; Settlements of Ex'ors J 349; Settlements K 131; Divisions & Dowers K 101'; 'Hunter, Squire - Appraisements [J] 190; Settlements of Ex'ors [J] 538; Settlements [K] 268'; 'Hunter, Jacob M. - Appraisements [J] 430; Sale Bills [J] 431; Settlements of Ex'ors [J] 654'; 'Hunter, Chas. - Wills [J] 479; Appraisements [J] 508; Settlements of Ex'ors K 262'; 'Hunter, G. B. - Appraisements [J] 793; Sale Bills [J] 794; Settlements of Ex'ors [K] 443'; 'Hunter, Jno. P - Appraisements H 179; Sale Bills K 338; Settlements of Ex'ors K 387; Settlements L 35'; 'Hunter, Jas. - Wills [L] 504'. NO 'Hunter, Thomas' on any of the five H pages (images 346-350). Orchestrator read at native resolution.",
  "Jessamine County, Kentucky, County Court, General Index to Wills, etc., letter H p. 5; Ancestry collection 9066, browse Jessamine > General Index, 1799-1865, image 42 of 109; captured 6 Sep 2026.", (GI, 42)),
]

shas = {}
for num, src, name, route, caption, citation, (media, frame) in items:
    mid = "media/" + name
    assert mid not in ids, mid + " already registered"
    sha, (w, h) = add_media(os.path.join(WS, "scratch", src), name)
    shas[num] = (sha, w, h)
    S.append({"id": mid, "image": mid, "thumb": "mediacat/%s_t.jpg" % num, "on_server": True,
      "caption": caption + " [%dx%d px]" % (w, h),
      "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse image; viewer " + VIEW.format(media, frame) + "; original microfilm by the Genealogical Society of Utah (FHL) from the county clerk's volumes",
      "citation": citation,
      "transcription": None,
      "attached_to": [],
      "verified_against_image": "Orchestrator read at native resolution, 6 Sep 2026 (night shift); no blind engine read yet.",
      "route_id": route, "captured": cap_ts(src)})
    print("media/%s written, sha %s, %dx%d, captured %s" % (num, sha, w, h, cap_ts(src)))
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---- negative N043: Order Book E index, letter H, no Hunter ----
N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
assert not any(n.get("negative_id") == "N043" for n in N)
def unit(img, roi):
    return {"status": "scanned", "image": img, "roi": roi,
            "read_by": ["orchestrator native-resolution read, 6 Sep 2026 (not blind, no controls)"]}
N.append({
 "negative_id": "N043", "date": "2026-09-06",
 "searched_for": "Any HUNTER entry (estate, will proved, administration, guardianship, orphan binding) in the clerk's index of Madison County, Kentucky, Order Book E (1819-1827), letter H - for the father of Thomas Hunter (ahn 64, b. ~1800, m. Madison Co. 1822)",
 "where": "Ancestry collection 9066, browse Madison > Order Books, Vol E-G, 1819-1839 (media 007646920): the index of Vol. E, letter H, frames 17 (right page), 18 (both pages), 19 (left page); captured as images 343-345; title card image 342",
 "result": "",
 "source_ids": ["media/342_Madison_KY_Order_Book_E_1819-27_title_card_frame003.jpg",
                "media/343_Madison_KY_Order_Book_E_index_H_p1_frame017.jpg",
                "media/344_Madison_KY_Order_Book_E_index_H_p2-3_frame018.jpg",
                "media/345_Madison_KY_Order_Book_E_index_H_p4_and_I_frame019.jpg"],
 "route_id": "RT0003",
 "reopen_when": ["the four H index pages (images 343-345) are read blind by two strong readers with controls through the reading engine",
                 "Order Books C-D (1800-1819, media 007646919), F and G (1827-1839, same film, index of F begins about frame 292, index of G not yet located) and H-K (1839-1855, media 007646921) have their H indexes captured and read",
                 "any Hunter entry is found under another spelling (Hunder, Huntor) in the same index"],
 "closes_slot": None,
 "coverage": {"kind": "images", "unit": "frame of Ancestry 9066 media 007646920 (Order Books E-G)",
   "range_declared": [17, 19],
   "units": {
     "17": unit("media/343_Madison_KY_Order_Book_E_index_H_p1_frame017.jpg", [int(shas["343"][1]*0.585), int(shas["343"][2]*0.30), int(shas["343"][1]*0.35), int(shas["343"][2]*0.645)]),
     "18": unit("media/344_Madison_KY_Order_Book_E_index_H_p2-3_frame018.jpg", [int(shas["344"][1]*0.25), int(shas["344"][2]*0.30), int(shas["344"][1]*0.685), int(shas["344"][2]*0.655)]),
     "19": unit("media/345_Madison_KY_Order_Book_E_index_H_p4_and_I_frame019.jpg", [int(shas["345"][1]*0.24), int(shas["345"][2]*0.30), int(shas["345"][1]*0.345), int(shas["345"][2]*0.36)])}},
 "note": "Every H entry on the four pages was read and listed in the captions of images 343-345; none is a Hunter. The index is the clerk's own and lists entries by the principal's surname; a Hunter appearing only inside another family's order (e.g. as a guardian or security) would not be indexed under H, so this negative covers Hunter PRINCIPALS only. Order Book E covers 1819-1827; Thomas married in this county by bond in April 1822 (media/113) - a father dying 1819-27 with Thomas as heir would have put a Hunter estate here."
})
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))

# ---- person 64 notes and sources ----
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [64]:
        p["source_ids"] = (p.get("source_ids") or []) + ["media/%s" % it[2] for it in items]
        p["notes"] = (p.get("notes") or []) + [
         "6 SEP 2026 (night shift): PARENT SEARCH, the record-class route. Madison Co. KY Order Book E (1819-27) clerk's index, letter H, read entire (images 343-345): NO Hunter principal (N043). Jessamine Co. KY General Index to Wills etc., letter H, read entire (images 346-350): the county's Hunter probates 1799-1870s are Henry (Will A 304, 1810 - excluded earlier), John (F 115/116/290, intestate, c. 1838), Jno. (G 98/217, c. 1844), SAMUEL (WILL G 526, appraisement G 529, sale bill G 544, settlements H 108-328, c. 1848), Nath'l (H 380/382, I 237, H 575), Mary E. (guardian H 413), Henry's children (guardian H 422), Athy, Moses (Will I 192/185), Mary (Will I 469), Jos., Henry (Will J 140), Squire, Jacob M., Chas. (Will J 479), G. B., Jno. P, Jas. (Will L 504). No 'Hunter, Thomas' entry. Samuel Hunter's will (G 526) and the John Hunter settlements (F 290, G 217) are the next captures; a will naming 'my son Thomas' is the only record that would fill slot 128."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))
print("DONE batch A")
