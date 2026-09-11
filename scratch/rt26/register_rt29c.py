# -*- coding: utf-8 -*-
"""RT0029 part 3 - write the source, readings, events, identity blocks and settle C038."""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
sys.path.insert(0, os.path.join(WS, "scratch", "rt26"))
REC = os.path.join(WS, "record")
import crop
import look
from register_rt29 import M379, M351, M352, SRCFILE, CAPTURED, W, H, add_media
from register_rt29b import READINGS, OFFICIANT, GROVER51, jload, jsave

CAP = (
 "CAPTURED 10 Sep 2026 20:13 ET at NATIVE resolution (4908x4119, 340 of 340 DeepZoom tiles, "
 "research browser, scratch/rt26/fs_tiles.py) from FamilySearch, 'Indiana, Marriages, "
 "1811-2019' (collection 1410397), ark 3:1:S3HY-6FMQ-PQR - under route RT0029, written 10 "
 "Sep 2026 20:10:13 ET, BEFORE the image was opened (check P). RUSH COUNTY, INDIANA "
 "MARRIAGE RECORD, the fourth entry of an opening of four: margin index 'Joseph Knotts TO "
 "Susannah Sherry'; 'Be it Remembered, That on this 25th day of September, 1871, the "
 "following MARRIAGE LICENSE was issued'; the licence authorising any person empowered by "
 "law to join together as husband and wife JOSEPH KNOTTS and SUSANNAH SHERRY, attested by "
 "Benjamin F. Tingley, Clerk of the Rush Circuit Court, at Rushville, 25 September 1871; "
 "and, filed 30 September 1871, the minister's return - 'This Certifies, That I joined in "
 "marriage as Husband and Wife, Joseph Knotts and Susannah Sherry, on the 27th day of "
 "September 1871' - signed Samuel D. Harlan. "
 "HOW IT WAS FOUND, because the method is new and reusable: FamilySearch's FULL-TEXT search "
 "OCRs whole county volumes, and its response carries the entire page's OCR text on every "
 "hit (scratch/rt26/ft.py, sweep.py, probe.py, built this session). A surname sweep of Rush "
 "County surfaced this page without a single image being opened. "
 "WHY IT MATTERS: ahn 49 had NO event of her own, no dates and no maiden name - one of the "
 "31 undocumented chart persons - and C038 had stood open since 31 August asking whether "
 "she was SUSANNA SHERRY or SARAH SHEERY, naming as its own resolution 'find Joseph and "
 "Susanna's own marriage record, which would state her maiden name at the time it mattered "
 "most'. This is that record. "
 "WHAT IT DOES NOT DO: an 1871 Indiana county marriage record does not name the parents of "
 "either party - that begins in 1882 - so it fills NEITHER slot 96/97 NOR slot 98/99, and "
 "no such claim is made from it. "
 "Four regions were put BLIND to cowork-opus AND cowork-fable with three same-hand "
 "single-word controls each (empowered, authorized, marriage), every crop cut by hand from "
 "native coordinates placed on a column ink profile and proved by eye before dispatch - "
 "three rounds of proving, because rounds one and two were clipped or multi-word. The "
 "injected five-commit window was grepped token by token before dispatch: it contains "
 "'Joseph Knotts' and 'Rush County' (commit f358fef), so the GROOM's name was NOT put to "
 "any reader and is the orchestrator's read; the bride's surname, the dates and the "
 "officiant appear nowhere in that window.")

SRC = {
 "id": M379, "image": M379, "thumb": "mediacat/379_t.jpg", "on_server": True,
 "route_id": "RT0029", "captured": CAPTURED, "caption": CAP,
 "repository": ("Rush County Clerk, Rushville, Indiana; marriage record 1869-1876; digitised "
   "by FamilySearch, collection 1410397 'Indiana, Marriages, 1811-2019', image ark "
   "3:1:S3HY-6FMQ-PQR"),
 "citation": ("Rush County, Indiana, marriage record 1869-1876, licence issued 25 September "
   "1871 and minister's return filed 30 September 1871, Joseph Knotts and Susannah Sherry; "
   "FamilySearch collection 1410397, ark 3:1:S3HY-6FMQ-PQR; captured 10 September 2026 at "
   "native resolution after the route line was written."),
 "transcription": (
   "[margin] Joseph Knotts TO Susannah Sherry | Be it Remembered, That on this 25th day of "
   "September, 1871, the following MARRIAGE LICENSE was issued, to-wit: | Indiana, to-wit, "
   "Rush County, ss: | TO ALL WHO SHALL SEE THESE PRESENTS, GREETING: | Know Ye, That any "
   "person empowered by law to solemnize marriages, is hereby authorized to join together "
   "as Husband and Wife, Joseph Knotts and Susannah Sherry, and for so doing this shall be "
   "his sufficient authority. | In Testimony Whereof, I, Benjamin F. Tingley, Clerk of the "
   "Rush Circuit Court, hereunto subscribe my name, and affix the seal of said Court, at "
   "Rushville, this 25th day of Sept, 1871. [seal] Benj. F. Tingley clk | Be it further "
   "Remembered, That on this 30th day of Sept, 1871, the following Certificate was filed in "
   "my office, to-wit: | Indiana, to-wit, Rush County: | This Certifies, That I joined in "
   "marriage as Husband and Wife, Joseph Knotts and Susannah Sherry, on the 27th day of "
   "September 1871. Samuel D. Harlan  "
   "[The printed form headings are transcribed together with the handwriting because they "
   "are on the page and are what tells a reader which blank each written value answers. The "
   "bride's name and the return's date carry two strong blind readers each; the groom's "
   "name, the clerk's name and the licence date are the orchestrator's read at "
   "magnification, corroborated by FamilySearch's own OCR of the page, and are marked so "
   "rather than counted as readings. The page is one of four entries on the opening; the "
   "other three concern Wiley x Murray, Smelser x Hinchman and Ayers x Kiser and are no "
   "part of this record.]"),
 "transcription_note": ("Printed form headings are transcribed together with the handwritten "
   "entries, per the 5 Sep 2026 practice: on a printed register almost all the "
   "machine-readable text IS the printed form."),
 "people": [{"id": "P0044", "basis": "named as the groom"},
            {"id": "P0045", "basis": "named as the bride, with her maiden name"}],
}

IDENT = [
 {"identity_id": "ID011", "person_ahn": 49,
  "source_ids": [M379, M351, GROVER51],
  "by": "E0327",
  "facts": [
   {"type": "name", "claim": ("the bride of this record is named SUSANNAH SHERRY; ahn 49 is "
     "carried on the chart as Susanna Knott(s), given name Susanna, and is entered as "
     "'Susanna - Wife' in Joseph Knotts's household on the 1900 census"),
    "from": [M379, M351]},
   {"type": "name", "claim": ("GROVER KNOTTS, a son of ahn 48 x 49 (he is on the same 1900 "
     "sheet as 'Grover - Son'), named his own parents on his marriage licence of 17 "
     "February 1951 in Wells County as JOSEPH KNOTTS and SUSANNA SHERRY - an independent "
     "statement, eighty years later, by a child of the couple, in a different county and a "
     "different clerk's hand, and a source already in the record"),
    "from": [GROVER51, M351]},
   {"type": "duration", "claim": ("NOT A NAME: the 1900 census gives Joseph and Susanna as "
     "MARRIED 28 YEARS at the enumeration of 15 June 1900, which places their marriage in "
     "1871-72. This record is dated 27 September 1871 - twenty-eight years and nine months "
     "before that enumeration, which is exactly what a census taker rounds to 28. The "
     "orchestrator's read of that census figure is '2[8?]' and the uncertainty is stated"),
    "from": [M351, M379]},
   {"type": "place", "claim": ("NOT A NAME: the marriage is in RUSH COUNTY, and Joseph "
     "Knotts's household is in Rush County through 1880 - the 1880 Union Township household "
     "recorded in C038/C066's evidence has Joseph Knotts with wife Sue and daughters Pearl, "
     "Lela F., Flora and Cora, of whom Pearl and Lelia reappear with the family in Madison "
     "County (images 351 and 352). This fact rests on an INDEX lookup, not on a registered "
     "image, and is therefore supporting and not load-bearing"),
    "from": [M351, M352]},
  ],
  "note": ("Same name is not same person, so the identification is argued rather than "
           "assumed. The load-bearing facts are the two independent statements of the "
           "bride's maiden name (this record, and the couple's own son in 1951) and the "
           "census's marriage duration, which is not a name and which computes to this "
           "record's own year. The Rush County residence is corroboration and is labelled "
           "as index-only. WHAT WOULD OVERTURN IT: a second Joseph Knotts marrying a second "
           "Susannah Sherry in Rush County in the same years. None was found - the "
           "full-text sweep of the whole corpus for 'Susannah Sherry' was paged to "
           "exhaustion (58 of 58 matching pages) and this is the only Indiana hit.")},
 {"identity_id": "ID012", "person_ahn": 48,
  "source_ids": [M379, M351, GROVER51],
  "by": "E0326",
  "facts": [
   {"type": "name", "claim": ("the groom of this record is named JOSEPH KNOTTS; ahn 48 is "
     "Joseph Knott(s), head of the household on the 1900 census of Monroe Township"),
    "from": [M379, M351]},
   {"type": "name", "claim": ("his son Grover named him JOSEPH KNOTTS, husband of Susanna "
     "Sherry, on his own 1951 marriage licence"),
    "from": [GROVER51]},
   {"type": "duration", "claim": ("NOT A NAME: married 28 years at 15 June 1900 on the "
     "census, which computes to 1871-72; this record is 27 September 1871"),
    "from": [M351, M379]},
   {"type": "age", "claim": ("NOT A NAME: the 1900 census gives him born about 1841, which "
     "makes him about thirty at this marriage, and all of his known children post-date it"),
    "from": [M351, M352]},
  ],
  "note": ("THE GROOM'S NAME WAS NOT PUT TO A BLIND READER, and the reason is on the record: "
           "commit f358fef carries the sentence 'Joseph Knotts was in Rush County before "
           "Madison', so his name and the county were already inside every subagent's "
           "injected start-up context. Asking a reader for an answer it had been handed "
           "would have produced a reading worth nothing. It is the orchestrator's read at "
           "magnification, corroborated by FamilySearch's own OCR of the page and by the "
           "margin index, and it is marked as such rather than counted as a controlled "
           "reading. A clean re-ask is owed once five neutral commits have pushed f358fef "
           "out of the window.")},
]

EVENTS = [
 {"event_id": "E0326", "type": "marriage", "person_ahn": 48,
  "person_name": "Joseph Knott(s)", "date": "1871-09-27", "date_precision": "day",
  "place": "Rush County, Indiana", "source_ids": [M379, M351], "spouse_ahn": 49,
  "confidence": "CONFIRMED", "reading_id": "RT29-379-return-date",
  "identity_id": "ID012",
  "quote": ("This Certifies, That I joined in marriage as Husband and Wife, Joseph Knotts "
            "and Susannah Sherry, on the 27th day of September 1871. Samuel D. Harlan"),
  "basis": ("HIS OWN MARRIAGE, on the county's own record of it. The minister's return "
            "states the marriage FOR HIM BY NAME, which is the CONFIDENCE_POLICY standard, "
            "and the identity of this Joseph Knotts as ahn 48 is argued in ID012 on his "
            "son's 1951 statement of his parents and on the 1900 census's marriage "
            "duration, which is not a name and which computes to this record's own year. "
            "The licence was issued 25 September 1871 and the return filed 30 September; "
            "the marriage itself is the 27th."),
  "read_by": ("Blind engine reading m1871-return-date (cowork-opus and cowork-fable, "
              "controls passed, both agreeing on 27 September). THE GROOM'S NAME IS NOT AN "
              "ENGINE READING - see ID012: it was already in the readers' injected context "
              "and was deliberately not asked."),
  "note": ("Section 20 named this record as the route for slots 96/97. It does NOT fill "
           "them: an 1871 Indiana marriage record names no parents. What it fills is a "
           "different gap - the couple's own marriage had never been on a document.")},

 {"event_id": "E0327", "type": "marriage", "person_ahn": 49,
  "person_name": "Susanna Knott(s)", "date": "1871-09-27", "date_precision": "day",
  "place": "Rush County, Indiana", "source_ids": [M379, M351, GROVER51], "spouse_ahn": 48,
  "confidence": "CONFIRMED", "reading_id": "RT29-379-return-bride",
  "identity_id": "ID011",
  "quote": ("[margin] Joseph Knotts TO Susannah Sherry  ||  This Certifies, That I joined "
            "in marriage as Husband and Wife, Joseph Knotts and Susannah Sherry, on the "
            "27th day of September 1871."),
  "basis": ("THE FIRST DOCUMENT OF HER LIFE. ahn 49 has stood on the chart with no event of "
            "her own, no birth or death, no confidence value and no maiden name - one of "
            "the 31 chart persons with nothing sourced. Her marriage is now on the county's "
            "own record of it, which names her personally as one of the two parties joined. "
            "Her name appears three times in the entry in the clerk's hand; two of the "
            "three were cut as separate crops and read blind by cowork-opus and "
            "cowork-fable, all four readings agreeing. The identification of this bride as "
            "ahn 49 is argued in ID011."),
  "read_by": ("Blind engine readings m1871-index-second-name and m1871-return-second-name, "
              "each with cowork-opus and cowork-fable passing their controls - four "
              "independent readings of her name on two separate crops, all four agreeing."),
  "note": ("HER MAIDEN NAME IS SHERRY, and that is what this record adds to the chart. The "
           "readers' own reservations are kept on the readings and are not smoothed away: "
           "cowork-fable offered 'Sherrey' as a live alternative on the terminal letter, "
           "cowork-opus named 'rr' versus 'nr' as a distinction this scan does not deliver, "
           "and both said the interior minims of the given name will not separate, so "
           "Susanah and Susanna cannot be excluded from the strokes alone.")},

 {"event_id": "E0328", "type": "attribute", "person_ahn": 49,
  "person_name": "Susanna Knott(s)", "date": "1871-09-27", "date_precision": "day",
  "place": "Rush County, Indiana", "source_ids": [M379, GROVER51],
  "confidence": "CONFIRMED", "reading_id": "RT29-379-index-bride",
  "identity_id": "ID011",
  "quote": "[margin] Joseph Knotts TO Susannah Sherry",
  "basis": ("HER MAIDEN NAME, stated at the moment it mattered most - on her own marriage "
            "record, before she was a Knotts. Two independent sources now give it: this "
            "record, and her son Grover's own 1951 marriage licence naming his parents as "
            "Joseph Knotts and Susanna Sherry. C038, open since 31 August, asked whether "
            "she was SUSANNA SHERRY or SARAH SHEERY and named finding this very record as "
            "its resolution; it is settled in her favour on the given name and on the "
            "spelling SHERRY."),
  "read_by": ("Blind engine readings m1871-index-second-name and m1871-return-second-name, "
              "four passing readings across two crops, all agreeing on Sherry."),
  "note": ("The person's NAME FIELD on the chart is not rewritten by this event. persons.json "
           "still reads 'Susanna Knott(s)'; a name change to the chart is a separate act and "
           "is left for a session that wants to make it deliberately.")},
]


def main():
    eng = os.path.join(WS, "scratch", "vision_test", "engine", "runs.json")
    runs = json.load(open(eng, encoding="utf-8"))

    reads = dict(READINGS)
    rid, reg, text, note, targets, exh = OFFICIANT
    readers = set()
    for t in targets:
        readers |= {r["reader"] for r in runs if r.get("target_id") == t
                    and r.get("status") == "OK" and r.get("controls_ok")}
    if {"cowork-opus", "cowork-fable"} <= readers:
        reads[rid] = (reg, text, note, targets, exh)
        print("officiant: both strong readers in, registering")
    else:
        print("officiant NOT REGISTERED (check Q), second vote owed. have:", sorted(readers))

    src = jload("sources.json")
    assert not any(s.get("id") == M379 for s in src), "media/379 already registered"
    sha, dims = add_media()
    print("media 379", sha, dims)
    assert dims == (W, H), dims

    for r_id, (reg, text, note, targets, exh) in reads.items():
        look.note(os.path.join(WS, SRCFILE), r_id,
                  "blind-read region, shown to two strong readers at 3x native",
                  shown_px=reg[2] * 3)

    src.append(SRC)
    jsave("sources.json", src)
    print("sources.json: +1")

    for r_id, (reg, text, note, targets, exh) in reads.items():
        x, y, w, h = reg
        crop.record(M379, (x / W, y / H, (x + w) / W, (y + h) / H), 3, text, r_id,
                    note=note, hand="handwritten", engine_targets=targets)
    # crop.record has no `exhausted` parameter; the block is written straight onto the row
    rows = jload("readings.json")
    for row in rows:
        if row.get("reading_id") in reads:
            row["exhausted"] = reads[row["reading_id"]][4]
    jsave("readings.json", rows)
    print("readings: +%d (each with an exhaustion block)" % len(reads))

    ids = jload("identities.json")
    have = {i.get("identity_id") for i in ids}
    ids.extend([i for i in IDENT if i["identity_id"] not in have])
    jsave("identities.json", ids)
    print("identities.json: +%d" % len([i for i in IDENT if i["identity_id"] not in have]))

    ev = jload("events.json")
    have = {e["event_id"] for e in ev}
    add = [e for e in EVENTS if e["event_id"] not in have]
    ev.extend(add)
    jsave("events.json", ev)
    print("events.json: +%d" % len(add))

    con = jload("conflicts.json")
    for c in con:
        if c.get("conflict_id") == "C038":
            c["status"] = "SETTLED"
            c["settled"] = "2026-09-10"
            c["resolution"] = (
              "SETTLED on the record C038 itself named as its resolution: 'find Joseph and "
              "Susanna's own marriage record, which would state her maiden name at the time "
              "it mattered most.' That record is image 379 - Rush County, Indiana, the "
              "licence of 25 September 1871 and the minister's return of the marriage on "
              "27 September 1871, joining JOSEPH KNOTTS and SUSANNAH SHERRY. Her name "
              "appears three times in the clerk's hand; two of those instances were cut as "
              "separate crops and read blind by cowork-opus and cowork-fable with three "
              "same-hand single-word controls each, all controls passing, and ALL FOUR "
              "readings give SHERRY. SUSANNA(H), not Sarah: the contemporaneous record and "
              "her son Grover's own 1951 marriage licence agree, and the 'Sarah Sheery' "
              "position rested on a standing project note derived from a death certificate "
              "that was never imaged and never re-read - it is not preferred over a primary "
              "record made at the marriage itself. WHAT IS STILL NOT CLAIMED: both readers "
              "said the interior minims of the given name do not separate in this hand, so "
              "Susanah and Susanna cannot be excluded from the strokes; the form Susannah "
              "is taken from the length of the minim run and from Grover's 1951 statement. "
              "cowork-fable also offered 'Sherrey' as a live alternative on the terminal "
              "letter and that is carried on the readings.")
    jsave("conflicts.json", con)
    print("C038: SETTLED")


if __name__ == "__main__":
    main()
