# -*- coding: utf-8 -*-
"""4 Sep, batch 1 (this session): FILE the NARA W.8184 findings through the gates.

- media/277-287: eleven W.8184 pages captured at native resolution via the
  catalog IIIF service (route proven this session; mapping = NARA's own
  digitalObjects array, verified against the live viewer on p13/p19).
- E0187 marriage + E0188 death: now multi-source corroborated (Sims/Hargrove
  affidavits imaged; Bureau summary; Pension Office brief). E0188 raised
  PROBABLE -> CONFIRMED. The withdrawn 'helped to bury' phrase is restored,
  now that its page is in the record.
- E0228 migration (Apr 1834 KY->MO), E0229 bounty-land warrant 35,827,
  E0230 Mildred's 1865 Audrain replacement application (alive 8 Jul 1865).
- C043 CLOSED (the 'seventy-one' describes the queried Cornelius/Benjamin,
  for whom no claim was found; the Bureau's own summary of Neilly says 69).
- C046: new evidence filed (p14 crowd transcription of the SAME image reads
  'Martha H. Gally'; p19 and p22 read 'Martha H. Tally'); tight-crop engine
  re-read queued (resolves_if updated).
- L018 TRIAGED (W.8184 contains no parents/children/kin statement; bounds it).
- N021 resolved (the affidavit pages were beyond 00306, as its coverage
  predicted: 00316/00317).
"""
import json, io

WS = r"C:\Users\derek\hunter-knotts"
M = json.load(open(WS + r"\scratch\nara_batch1_manifest.json"))
def media(n): return M[str(n)]["media"]

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
byid = {e.get("event_id"): e for e in E}
sid = {s["id"]: s for s in S}
NEILLY = "IC2F830736A"

REP = "National Archives and Records Administration, RG 15, file W.8184, NAID 54133232, M804 roll 443"
def cit(fname, page):
    return (f"Revolutionary War Pension Application File W.8184, Neilly Bybee, Va.; NARA NAID 54133232, "
            f"image {fname[7:12]} (object page {page} of 64).")

def add_src(num, caption, transcription, attached):
    mid = media(num)
    assert mid not in sid, mid
    page = M[str(num)]["page"]; fname = M[str(num)]["file"]
    S.append({"id": mid, "image": mid, "thumb": f"mediacat/{num}_t.jpg", "on_server": True,
     "caption": caption, "repository": REP, "citation": cit(fname, page),
     "transcription": transcription, "attached_to": attached,
     "verified_against_image": ("Page image captured at full native resolution from NARA's catalog IIIF service "
         "(catalog.archives.gov, /full/max/), 4 Sep 2026. The transcription is NARA's own crowd transcription "
         "displayed beside this page image at catalog.archives.gov/id/54133232 (retrieved via the catalog's "
         "contributions proxy, 4 Sep 2026); it is a contributor's reading, not this record's engine read.")})
    sid[mid] = S[-1]

# ---------------------------------------------------------------- sources
add_src(277,
 "NARA W.8184 page 00297 (object page 15): THE MONROE COUNTY COURT&#8217;S CERTIFIED COPY of Mildred Bybee&#8217;s declaration and the BERRY AND MARTHA H. TALLY affidavit, recorded at the August adjourned term held October 1855, certified by W.N. Penn, Clerk, at Paris, Missouri. The counterpart page to the death-affidavit conflict C046: this clerk copy reads &#8220;Berry and Martha H Tally&#8221;.",
 open(WS + r"\scratch\nara_w8184\page_15.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(278,
 "NARA W.8184 page 00301 (object page 19): THE BOUNTY-LAND AFFIDAVIT of Berry Tally and MARTHA H. TALLY (&#8220;x her mark&#8221;), 1 October 1855, sworn before Geo. F. Palmer, supporting Mildred&#8217;s declaration under the Act of March 3, 1855 &#8212; &#8220;that we say the aforesaid Nealy Bybe die&#8221; &#8212; with Mildred&#8217;s agent appointment of A.W. Runkle J.P. of Paris. A SECOND page carrying the Martha H. reading (C046).",
 open(WS + r"\scratch\nara_w8184\page_19.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(279,
 "NARA W.8184 page 00303 (object page 21): THE BUREAU&#8217;S OWN SUMMARY of the file, Veterans Administration letter of 6 March 1940 (A.D. Hiller), page 2. Settles C043: &#8220;He gave his age then as sixty-nine years &#8230; In April 1834, he moved to live in Monroe County, Missouri. He died in November 1841 in that county.&#8221; Also: married August 21, 1837 by Joseph R. Mallory J.P.; warrant #35827, 160 acres; the sister in Fluvanna (1783, dead by 1832); NO parents, NO children named.",
 open(WS + r"\scratch\nara_w8184\page_21.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(280,
 "NARA W.8184 page 00304 (object page 22): the VA letter&#8217;s closing page &#8212; &#8220;Berry Tally and Martha H. Tally of Andrain County, Missouri, made affidavits in behalf of Mildred Bybee, in 1855, but did not state any relationship to this soldier&#8217;s family&#8221; &#8212; and the pension data block: &#8220;Mildred Bybee / Certificate #5636 / Issued January 16, 1856 / Rate $60 per annum / Commenced February 3, 1853 / Missouri Agency.&#8221;",
 open(WS + r"\scratch\nara_w8184\page_22.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(281,
 "NARA W.8184 page 00316 (object page 33): THE SIMS/HARGROVE EYEWITNESS AFFIDAVIT, page 1 &#8212; sworn 13 November 1855 before Wm J Freeland J.P., Monroe County, Missouri, by HENRY SIMES/SIMS and WILLIAM HAREGROVE/HARGROVE: &#8220;we saw the aforesaid Nealy Bybee and Mildred Bybee formed in Marriage at the residence of the aforesaid Mildred Bybee (then Mildred Wright) on the 21 day of August 1837 &#8230; that we saw the aforesaid Nealy Bybee die that we helped to berry the said Bybee.&#8221; The page N021 predicted would exist beyond image 00306 &#8212; found and captured.",
 open(WS + r"\scratch\nara_w8184\page_33.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(282,
 "NARA W.8184 page 00317 (object page 34): the Sims/Hargrove affidavit, page 2 &#8212; signatures &#8220;Henry Sims / William Hargrove&#8221;; sworn before Wm J Freeland J.P.; certified 14 November 1855 by W.N. Penn, Clerk of the Monroe County Court (&#8220;the affiants are credible persons&#8221;).",
 open(WS + r"\scratch\nara_w8184\page_34.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(283,
 "NARA W.8184 page 00320 (object page 37): THE PENSION OFFICE&#8217;S CASE BRIEF (R. Geddes, Examining Clerk) &#8212; &#8220;Marriage proved by certified transcript from the County Court records. It took place Augt. 21. 1837 &#8230; Husband was paid at 4th Sept 1841, as per 3d auditor&#8217;s certificate, and died in November following &#8230; his death proved by William Hargrove and Henry Sims.&#8221;",
 open(WS + r"\scratch\nara_w8184\page_37.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(284,
 "NARA W.8184 page 00323 (object page 40): the bounty-land warrant number leaf &#8212; &#8220;35,827&#8221; (the remainder illegible in the crowd transcription). The VA letter (page 00303) states the grant it belongs to: &#8220;one hundred sixty acres of bounty land on warrant #35827, under the Act of March 3, 1855.&#8221;",
 open(WS + r"\scratch\nara_w8184\page_40.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(285,
 "NARA W.8184 page 00329 (object page 46): MILDRED&#8217;S APPLICATION FOR A REPLACEMENT CERTIFICATE, 8 July 1865, Audrain County, Missouri &#8212; certificate #5636 lost &#8220;on or about the &#8212; day of March, 1865, at or near Mexico in the County of Audrain&#8221;; identity witnessed by John W. McRoberts Jr. and Edward C. Wilson; &#8220;Mildred Bybee x her mark&#8221;; sworn before John P. Clark, Clerk of the Circuit Court. PROVES HER ALIVE ON 8 JULY 1865.",
 open(WS + r"\scratch\nara_w8184\page_46.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(286,
 "NARA W.8184 page 00331 (object page 48): THE SECOND SIMS/HARGROVE AFFIDAVIT, sworn 11 December 1855 &#8212; &#8220;Neally Bybee was married to Mildred Wright on the 21 day of August 1837 by one Joseph R. Mallory a justice of the peace &#8230; That we saw the aforesaid Neally Bybee and Mildred Bybee then Mildred Wright joined in marriage that we saw the aforesaid Neally Bybee die and saw him berried &#8230; a pensioner upon the Missouri Roll.&#8221; Names the OFFICIANT and the MISSOURI ROLL.",
 open(WS + r"\scratch\nara_w8184\page_48.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])
add_src(287,
 "NARA W.8184 page 00332 (object page 49): the second affidavit&#8217;s oath and certification &#8212; sworn before William J Freeland J.P.; certified 12 December 1855 by W.N. Penn, Clerk, Monroe County Court.",
 open(WS + r"\scratch\nara_w8184\page_49.md", encoding="utf-8").read().split("\n", 5)[5].strip(),
 [NEILLY])

# ---------------------------------------------------------------- events
m = byid["E0187"]  # marriage
m["source_ids"] = list(dict.fromkeys((m.get("source_ids") or []) + [media(281), media(282), media(286), media(279), media(283)]))
m.pop("single_source_reason", None)
m["basis"] = ("FIVE agreeing documents in NARA file W.8184: (1) the court-certified copy of the 1837 marriage "
    "record (media/241, page 00285): solemnized 21 August 1837 by Joseph R. Mallory J.P., recorded 23 June 1838, "
    "certified 1 October 1855 by Recorder George Glenn; (2-3) the Sims/Hargrove eyewitness affidavits of 13 November "
    "1855 (media/281-282, pages 00316-00317, NOW IMAGED — N021 resolved): the wedding took place AT THE RESIDENCE OF "
    "THE BRIDE, 'then Mildred Wright'; (4) their second affidavit of 11 December 1855 (media/286, page 00331), which "
    "names the officiant Joseph R. Mallory J.P. and the Missouri Roll; (5) the Bureau's 1940 summary of the file "
    "(media/279, page 00303): 'This soldier married August 21, 1837, in Monroe County, Missouri, Mildred Wright … "
    "They were married by Joseph R. Mallory, a Justice of the Peace; the soldier's name was recorded then as Neayly "
    "Bybee.' The Pension Office brief (media/283) adds: 'Marriage proved by certified transcript from the County "
    "Court records. It took place Augt. 21. 1837.'")
m["note"] = str(m.get("note") or "") + (" || 4 SEP 2026 — THE AFFIDAVIT PAGES ARE NOW IN THE RECORD (media/281-282 "
    "= pages 00316-00317; the page N021 searched for was beyond 00306, as its coverage predicted). A SECOND, "
    "independent Sims/Hargrove affidavit of 11 Dec 1855 (media/286) names the officiant JOSEPH R. MALLORY J.P. — "
    "independently agreeing with the certified marriage record (media/241). One transcription variance stands noted, "
    "not adjudicated: the 31 Aug panel read of pp.33-34 gave 'joined in Marriage'; the Aug-2026 crowd transcription "
    "of p.33 gives 'formed in Marriage' (p.48's second affidavit reads 'joined in marriage'); the imaged page "
    "arbitrates on a future engine read. Either word carries the same fact.")
m["read_by"] = ("court-certified record read 3 Sep (controlled engine, media/241); affidavits and Bureau summary "
    "read from NARA's own transcriptions beside the page images, pages now captured at native resolution, 4 Sep 2026")

d = byid["E0188"]  # death
d["source_ids"] = list(dict.fromkeys((d.get("source_ids") or []) + [media(281), media(282), media(279), media(283)]))
d.pop("single_source_reason", None)
d["confidence"] = "CONFIRMED"
d["basis"] = ("FOUR agreeing documents in NARA file W.8184: (1) the widow's sworn declaration (media/247, page "
    "00296, controlled engine read 3 Sep): 'died in Monroe County in the State of Missouri in November AD 1841'; "
    "(2-3) the Sims/Hargrove eyewitness affidavits (media/281-282 pages 00316-00317, and media/286 page 00331): "
    "'we saw the aforesaid Nealy Bybee die that we helped to berry the said Bybee' (13 Nov 1855) and 'we saw the "
    "aforesaid Neally Bybee die and saw him berried' (11 Dec 1855); (4) the Bureau's 1940 summary (media/279, page "
    "00303): 'He died in November 1841 in that county.' The Pension Office brief (media/283) brackets it exactly: "
    "paid at 4 September 1841, 'died in November following.'")
d["quote"] = ("died in Monroe County in the State of Missouri in November AD 1841 … we saw the aforesaid Nealy "
    "Bybee die that we helped to berry the said Bybee … Husband was paid at 4th Sept 1841 … and died in November "
    "following")
d["note"] = str(d.get("note") or "") + (" || 4 SEP 2026 — 'HELPED TO BERRY [BURY]' IS RESTORED TO THE QUOTE: the "
    "phrase was withdrawn 3 Sep pending location of the affidavit's page; the page is now imaged (media/281, page "
    "00316; 'berry' and 'berried' are the deponents' own spellings, verbatim). RAISED PROBABLE -> CONFIRMED: the "
    "death now rests on the widow's declaration (engine-read), two eyewitness affidavits, the Bureau summary and "
    "the Pension Office brief — five documents, all agreeing on Monroe County, Missouri, November 1841. THE "
    "WITNESS-NAME SPELLING (Talby/Gally/Tally; Martin/Martha) REMAINS C046, now with the counterpart pages imaged.")
d["read_by"] = ("widow's declaration: controlled engine read audit2-E0188, 3 Sep; affidavits/Bureau/brief: NARA "
    "transcriptions beside page images now captured at native resolution, 4 Sep 2026")

w = byid["E0182"]  # widow's claim
w["source_ids"] = list(dict.fromkeys((w.get("source_ids") or []) + ["media/246_NARA_W8184_Neilly_Bybee_pension_page_00295.jpg", media(277)]))
w["note"] = str(w.get("note") or "") + (" || 4 SEP 2026: the declaration's own opening page (00295, media/246, "
    "already held) and the court's certified copy of declaration + Tally affidavit (media/277, page 00297) added "
    "as sources.")

i = byid["E0183"]  # identity resolution
i["source_ids"] = list(dict.fromkeys((i.get("source_ids") or []) + [media(279)]))
i["note"] = str(i.get("note") or "") + (" || ⚠ 4 SEP 2026 CORRECTION: this note previously treated the letter's "
    "'aged seventy-one years' as a statement about NEILLY ('puts his birth about 1761'). IT IS NOT. The letter's "
    "own structure (page 00302) makes the seventy-one-year-old the CULPEPER Cornelius/Benjamin MRS. GORDEN ASKED "
    "ABOUT — 'received a pension in 1832, aged seventy-one years, Montgomery County, Kentucky' — the very man for "
    "whom 'no claim for pension [was] found.' The Bureau's summary of Neilly himself (page 00303) says 'He gave "
    "his age then as sixty-nine years.' C043 is closed on this; the birth estimate stands at 1762/63 (E0194).")

b = byid["E0194"]  # birth
b["source_ids"] = list(dict.fromkeys((b.get("source_ids") or []) + [media(279)]))
b.pop("single_source_reason", None)
b["note"] = str(b.get("note") or "") + (" || 4 SEP 2026: corroborated by a second, independent route — the "
    "Bureau's 1940 summary of the file (media/279): 'He gave his age then as sixty-nine years' (agrees with the "
    "1832 declaration). The rival 'seventy-one' is settled as describing a DIFFERENT, unclaimed man (C043 closed).")

p = byid["E0185"]  # Mildred's award
p["source_ids"] = list(dict.fromkeys((p.get("source_ids") or []) + [media(280)]))
p["note"] = str(p.get("note") or "") + (" || 4 SEP 2026: the ISSUED certificate is numbered 5636 (the VA letter's "
    "data block, media/280: 'Certificate #5636 / Issued January 16, 1856 / Rate $60 per annum / Commenced February "
    "3, 1853 / Missouri Agency') — no. 6078 (image 41) is the admission certificate of the same allowance. She was "
    "also allowed 160 acres of bounty land on warrant #35827 (E0229). Certificate 5636 was LOST in March 1865 near "
    "Mexico, Audrain County, and she applied for a replacement on 8 July 1865 (E0230) — she was alive and drawing "
    "her pension seventeen years after the affidavit that proved the marriage.")

byid["E0186"]["note"] = str(byid["E0186"].get("note") or "") + (" || 4 SEP 2026: superseded in precision by E0188 "
    "(month certain, five agreeing documents); retained as the historical bound.")

# new events
E.append({"event_id": "E0228", "type": "migration", "person_ahn": 154,
 "person_name": "Cornelius “Neilly” Bybee", "date": "1834-04", "date_precision": "month",
 "place": "from Clark County, Kentucky to Monroe County, Missouri",
 "source_ids": [media(279)], "confidence": "CONFIRMED",
 "single_source_reason": "The pension office's own summary of his file, drawn from the file's records; no second document in W.8184 states the month of the move.",
 "basis": ("NARA file W.8184, page 00303 (media/279), the Bureau of Pensions summary of 6 March 1940: after "
     "pensioning in Clark County, Kentucky (1832), 'In April 1834, he moved to live in Monroe County, Missouri.' "
     "Consistent with the file's whole geography: married there 1837, died there 1841, widow's claim sworn there "
     "1855, 'a pensioner upon the Missouri Roll' (media/286)."),
 "quote": "He gave his age then as sixty-nine years … In April 1834, he moved to live in Monroe County, Missouri. He died in November 1841 in that county.",
 "note": "Brackets his Kentucky residence: sworn in Clark County July 1832; in Missouri by April 1834. The letter also refines the earlier moves (E0192): Fayette/Clarke counties, with the return to Virginia lasting until 1792.",
 "read_by": "NARA crowd transcription (taweisenburger182455, updated 2026-08-02) read beside the page image; page captured at native resolution 4 Sep 2026",
 "reading_id": "E0228-bureau-summary-p00303"})

E.append({"event_id": "E0229", "type": "bounty_land_award", "person_ahn": None,
 "person_name": "Mildred Bybee, his widow — bounty land", "subject_is_not_a_person": True,
 "date": "1855", "date_precision": "year", "place": "Missouri",
 "source_ids": [media(284), media(279)], "confidence": "CONFIRMED",
 "basis": ("NARA file W.8184: the warrant number leaf (media/284, page 00323) reads '35,827'; the Bureau's "
     "summary (media/279, page 00303) states the grant: 'She was allowed also one hundred sixty acres of bounty "
     "land on warrant #35827, under the Act of March 3, 1855, on account of his service in the Revolutionary War.'"),
 "quote": "35,827 … She was allowed also one hundred sixty acres of bounty land on warrant #35827, under the Act of March 3, 1855",
 "note": "The bounty-land side of the widow's claim, distinct from the money pension (E0185). The warrant leaf itself carries only the number; the terms come from the Bureau's summary — two pages, one fact, each supplying what the other lacks.",
 "read_by": "NARA crowd transcriptions beside page images; both pages captured at native resolution 4 Sep 2026"})

E.append({"event_id": "E0230", "type": "pension_claim", "person_ahn": None,
 "person_name": "Mildred Bybee, his widow — replacement certificate", "subject_is_not_a_person": True,
 "date": "1865-07-08", "date_precision": "day", "place": "Audrain County, Missouri",
 "source_ids": [media(285)], "confidence": "CONFIRMED",
 "single_source_reason": "Her own sworn application, in the file, with two identity witnesses and the Circuit Court clerk's certification.",
 "basis": ("NARA file W.8184, page 00329 (media/285): application of 8 July 1865 before John P. Clark, Clerk of "
     "the Audrain County Circuit Court — certificate #5636 'she by some means lost out of her possession' 'on or "
     "about the — day of March, 1865, at or near Mexico in the County of Audrain'; identity attested by John W. "
     "McRoberts Jr. and Edward C. Wilson; 'Mildred Bybee x her mark.'"),
 "quote": "personally appeared Mildred Bybee … that her name was placed on the pension roll of the State of Missouri … which certificate, on or about the - day of March, 1865, at or near Mexico in the County of Audrain … and which was numbered (5636) she by some means lost out of her possession. / Mildred Bybee x her mark",
 "note": "PROVES MILDRED ALIVE ON 8 JULY 1865, aged about 75. The Bureau's summary independently agrees: 'She was living in Audrain County, Missouri, in 1865' (media/279). Widowed 1841; still drawing twenty-four years later.",
 "read_by": "NARA crowd transcription beside the page image; page captured at native resolution 4 Sep 2026",
 "reading_id": "E0230-audrain-1865-p00329"})

# ---------------------------------------------------------------- readings (rule 22 + verification gate)
for rid, num, txt in [
  ("E0228-bureau-summary-p00303", 279,
   "Bureau summary, W.8184 p.00303: 'He gave his age then as sixty-nine years … In April 1834, he moved to live in "
   "Monroe County, Missouri. He died in November 1841 in that county.' Crowd transcription read beside the "
   "native-resolution page image; page itself registered as the crop evidence."),
  ("E0230-audrain-1865-p00329", 285,
   "Audrain County replacement application, W.8184 p.00329: certificate 5636 lost March 1865 near Mexico, Audrain "
   "Co.; Mildred Bybee x her mark; witnesses McRoberts & Wilson; sworn 8 Jul 1865 before John P. Clark, Cir. "
   "Court Clerk. Crowd transcription read beside the native-resolution page image.")]:
    R.append({"reading_id": rid, "image": media(num), "image_sha256": M[str(num)]["sha16"],
     "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1, "text_read": txt,
     "note": "Full-page box: the reading is of the transcription displayed beside this page by NARA's catalog "
             "(contributor attribution in the source entry); the page image is in the record for an engine read "
             "whenever a detail is disputed."})

# ---------------------------------------------------------------- conflicts
for c in C:
    if c["conflict_id"] == "C043":
        c["status"] = "CLOSED"
        c["closed"] = "2026-09-04"
        c["evidence"] = list(dict.fromkeys((c.get("evidence") or []) + ["media/249_NARA_W8184_Neilly_Bybee_pension_page_00302.jpg", media(279)]))
        c["resolution"] = ("DISSOLVED — the two positions describe two DIFFERENT men, not one man two ways. The VA "
            "letter of 6 Mar 1940 (page 00302, media/249) reports the enquirer's description — 'Cornelius (or "
            "Benjamin) Bybee, from Culpeper County, Virginia, who received a pension in 1832, aged seventy-one "
            "years, Montgomery County, Kentucky' — and immediately answers that 'no claim for pension [was] found "
            "based upon service of a Benjamin or Cornelius Bybee.' The seventy-one-year-old is the man ASKED ABOUT, "
            "who never had a claim. The Bureau's summary of Neilly himself (page 00303, media/279, captured 4 Sep "
            "2026) states: 'He gave his age then as sixty-nine years.' Sixty-nine (born 1762/63, E0194) stands, "
            "now on two agreeing routes: his own 1832 oath and the Bureau's summary. E0183's note that leaned on "
            "'seventy-one' has been corrected in the same pass.")
    if c["conflict_id"] == "C046":
        c["evidence"] = list(dict.fromkeys((c.get("evidence") or []) + [media(277), media(278), media(280)]))
        c["positions"].append({
            "claim": "Berry Tally and Martha H. Tally (x her mark)",
            "support": "THREE further renderings, none by this record's engine: (a) NARA's crowd transcription of page 00296 itself — the SAME image the engine read — gives 'We Berry Gally and Martha H. Gally … Martha H. X Gally' (contributor BelleB, June 2026); (b) the bounty-land affidavit of 1 Oct 1855 (page 00301, media/278): 'Martha H Tally x her mark'; (c) the Bureau's 1940 letter (pages 00304/00303): 'Berry Tally and Martha H. Tally of Andrain County.'",
            "type": "record"})
        c["note"] = str(c.get("note") or "") + (" || 4 SEP 2026 — the 'Martin' reading now stands ALONE against "
            "every other rendering of the name, including the crowd transcription of the very page the engine read "
            "(which however gives the surname 'Gally'). NOTE: the surname itself varies by reader (Talby engine / "
            "Gally BelleB / Tally taweisenburger / Tally court copy) on a hand that evidently blurs T/G. The "
            "GIVEN-NAME question (Martin vs Martha) is the load-bearing one. The pages that would settle it "
            "comparatively are now ALL imaged: 00296 (media/247), 00297 (media/277), 00301 (media/278).")
        c["resolves_if"] = ("A tight-crop controlled engine read of the witness lines on page 00296 — both the body "
            "text ('We Berry … and Martha/Martin H. …') and the signature block — beside same-page exemplars, is "
            "the named route (rule 26c: new evidence = sharper crop + exemplars, one vote). If the re-read "
            "sustains 'Martin', the engine reading of the original outweighs three derivative renderings and the "
            "conflict is restated as original-vs-copies; if it reads 'Martha', the 3 Sep read was a misread and "
            "the conflict closes.")
    if c["conflict_id"] == "L018":
        c["status"] = "TRIAGED — OPEN (bounded by W.8184)"
        c["block"] = 1
        c["text"] = ("GENERATION IX — A GENUINE DISPUTE, DELIBERATELY UNRESOLVED. Cornelius “Neilly” Bybee's father "
            "is claimed two ways, by sources of comparable weight, and this chart refuses to pick: (A) DAVID BYBEE "
            "(1735–1816) × Nancy Ann Giles — per Cornelius's own memorial and a Bybee DNA project, noting he came "
            "to Kentucky with or about the time his father David emigrated. (B) JOHN BYBEE JR (1739–1821) × "
            "Elizabeth McCann — per several independent compilations; John Jr. holds his own DAR number, A017929. "
            "David and John Jr. were BROTHERS, both sons of John Bybee Sr. × Jane Giles of Ballenger's Creek, "
            "Fluvanna County — so the grandfather is the same either way, but the father is not. Choosing one "
            "would be guessing, and guessing is the one thing forbidden here. || BOUNDED 4 SEP 2026 BY THE FILE "
            "ITSELF: NARA W.8184 (all 64 pages transcribed; 24 imaged in this record) NOWHERE names Neilly's "
            "parents or children, and expressly records that no relationship between the witnesses (Hargrove, "
            "Sims, the Tallys) and the soldier's family was stated (pages 00302-00304). The pension file CANNOT "
            "resolve this. The named lead inside the file: a SISTER living in Fluvanna County, Virginia in 1783, "
            "deceased by 1832, name never given — a Fluvanna record naming her could discriminate the two "
            "brothers' households.")
        c["resolves_if"] = ("Fluvanna and Clark County deeds/probate naming Neilly (or his unnamed Fluvanna sister, "
            "1783–1832) in a household of David or of John Jr.; alternatively a Biby/Bybee family record. The "
            "pension file is exhausted as a route (bounded 4 Sep 2026).")

# ---------------------------------------------------------------- negatives
for n in N:
    if n.get("negative_id") == "N021":
        n["resolved"] = ("2026-09-04: FOUND — the affidavit occupies pages 00316-00317 of the scan (object pages "
            "33-34), beyond 00306 exactly as this search's 'any beyond 00306' clause predicted; captured at "
            "native resolution as media/281-282, with the second affidavit of 11 Dec 1855 on 00331-00332 "
            "(media/286-287). The 'helped to berry' phrase is restored to E0188's quote.")

# ---------------------------------------------------------------- persons
for p_ in P:
    if p_.get("id") == NEILLY:
        p_["source_ids"] = list(dict.fromkeys((p_.get("source_ids") or []) + [media(279), media(281)]))
        p_["notes"] = (p_.get("notes") or []) + [
            "4 SEP 2026 — W.8184 FULLY MINED (24 of 64 pages now imaged in this record): the 1837 marriage and "
            "November-1841 Missouri death are each now corroborated by five agreeing documents (E0187, E0188 "
            "raised to CONFIRMED); the file's own Bureau summary gives his age as sixty-nine in 1832 (E0194 "
            "corroborated; C043 dissolved — the rival 'seventy-one' described a man the VA found NO claim for); "
            "he moved Clark Co. Ky. → Monroe Co. Mo. in April 1834 (E0228); his widow drew $60/annum under "
            "certificate 5636 plus 160 acres on warrant 35827 (E0185, E0229) and was alive 8 Jul 1865 in Audrain "
            "County (E0230). THE FILE NAMES NO PARENTS AND NO CHILDREN — the father dispute (L018) is bounded by "
            "this and moves to Fluvanna/Clark deeds; the one kin-lead inside the file is an unnamed sister in "
            "Fluvanna, 1783–1832. Witness-name spellings (Talby/Gally/Tally, Martin/Martha) remain C046."]
    if p_.get("name") == "Mildred Bybee, née Wright":
        p_["source_ids"] = list(dict.fromkeys((p_.get("source_ids") or []) + [media(285)]))
        p_["notes"] = (p_.get("notes") or []) + [
            "4 SEP 2026 — her certificate 5636 (issued 16 Jan 1856, $60/annum, Missouri Agency) was lost near "
            "Mexico, Audrain County in March 1865; she swore a replacement application on 8 July 1865 before "
            "Circuit Court clerk John P. Clark, identity witnessed by John W. McRoberts Jr. and Edward C. Wilson, "
            "signing by mark (E0230, media/285). ALIVE AT ABOUT 75, twenty-four years a widow."]

# ---------------------------------------------------------------- write
for path, obj in [(r"\record\sources.json", S), (r"\record\events.json", E),
                  (r"\record\conflicts.json", C), (r"\record\negatives.json", N),
                  (r"\record\readings.json", R), (r"\record\persons.json", P)]:
    json.dump(obj, io.open(WS + path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S), "| events:", len(E), "| conflicts:", len(C),
      "| negatives:", len(N), "| readings:", len(R))
print("DONE register batch 1 (NARA W.8184)")
