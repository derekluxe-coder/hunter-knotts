# -*- coding: utf-8 -*-
"""Fold in RV007 (verifier, opus) and RV008 (second opinion, fable), 8 Sep 2026.

Both reviews are VALID - each caught its planted decoy (E0316 'Kaotts', E0321 'Corolyn').
Neither disputed a transcription. Both attacked the WRITE-UP, and both were right:

  1. The 363 caption said the two sheets 'corroborate each other' and 'independently confirm
     the sibling set (Jerry Lee, Sandra Ann, William Dale)'. They do not. Neither sheet names
     the other's people; the census gives middle INITIALS only, never the full middle names,
     and Carolyn is not on sheet 22 at all. WITHDRAWN.
  2. The 363 caption named ahn 15 as MARGARET HATTON as though the sheet said so. It does not:
     no maiden name, no initial, and a second Margaret (Magee, 'Mother', line 12) sits on the
     same page. WITHDRAWN.
  3. E0312's basis called the inversion of Cecil Duane -> Duane C. 'ordinary'. That is a claim
     about naming habits, not about this document, and the page never says Cecil. WITHDRAWN.
  4. E0313's basis did not say, as E0315's did, that 'Kilgore' and 'Sue' appear nowhere on the
     page. ADDED.
  5. The reading labelled E0315-line21 carried the whole eight-row box. Renamed to match what
     was actually read, rather than inventing a tighter box.
  6. E0314's quote stated the street initial flat while the note carried it disputed. The
     verifier resolved it FROM THE SHEET (the enumerator's other addresses: W. Jefferson,
     716 and 724 W. Adams) - recorded as the reviewer's evidence, not as the glyph's own.

Facts the reviewers read off the sheets and the orchestrator had not: the enumerators and
enumeration dates, the ages, and the occupations. Recorded as reviewer-supplied.
"""
import json, os
REC = r"C:\Users\derek\hunter-knotts\record"
M362 = "media/362_1950_census_Monroe_Twp_Madison_IN_ED48-84_sheet32_Knotts_household.jpg"
M363 = "media/363_1950_census_Alexandria_Madison_IN_ED48-77_sheet22_Kilgore_household.jpg"

WITHDRAWN = ["corroborate each other and independently confirm the sibling set",
             "MARGARET HATTON", "which is ordinary", "the two sheets corroborate"]

src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
for s in src:
    if s.get("id") == M362:
        s["caption"] = (
          "CAPTURED 7 Sep 2026: the route line RT0011 was written at 05:33:37 ET and the capture "
          "followed at 05:34:19 ET, in that order (check P). Taken from the NARA 1950 census IIIF "
          "service (free, no login). Banked unregistered through two runs because the enumerator's "
          "hand owed two strong readers. 1950 UNITED STATES CENSUS, Indiana, Madison County, Monroe "
          "Township, Enumeration District 48-84, sheet 32, enumeration begun 19 April 1950 by Gladys "
          "H. Edgell (header read by the verifier RV007), lines 10 and 11. Line 10: serial 294, "
          "agriculture questionnaire 83, 'Knotts, Duane C.', HEAD. Line 11: the surname repeated as a "
          "ditto rule, 'Carolyn S', WIFE. This is the FIRST DOCUMENT OF ANY KIND for ahn 6 CECIL "
          "DUANE KNOTTS and ahn 7 CAROLYN SUE KILGORE, whose only events until now (E0140, E0157) "
          "cited the family card narrative and no record. The names, the relationship words and the "
          "household numbers were read blind by cowork-opus and cowork-fable with padded controls; "
          "both readers passed all four controls and agreed. The serial 294 was confirmed by the "
          "verifier against its neighbours 293 and 295 on the same sheet. WHAT THIS SHEET DOES NOT "
          "SAY, both reviewers insisting on the point: it never writes 'Cecil', never writes "
          "'Kilgore' and never writes 'Sue'. It gives a Duane C. Knotts, 19, head, and a Carolyn S, "
          "18, his wife. Their equation with ahn 6 and ahn 7 rests on the name pair, the county and "
          "the year set beside the family card's 1950 marriage - not on this page. NOT blind-read, "
          "and supplied by the reviewers from the columns outside the read crop: he is W M 19, "
          "married, born Indiana, a farmer on his own farm working 48 hours; she is W F 18, married, "
          "born Indiana, in office work at a tire and accessory store.")
    if s.get("id") == M363:
        s["caption"] = (
          "CAPTURED 7 Sep 2026: the route line RT0012 was written at 05:33:37 ET and the capture "
          "followed at 05:34:19 ET, in that order (check P). Taken from the NARA 1950 census IIIF "
          "service (free, no login). 1950 UNITED STATES CENSUS, Indiana, Madison County, city of "
          "ALEXANDRIA, Enumeration District 48-77, sheet 22, enumeration begun 11 April 1950 by "
          "Madonna Florence Smock (header read by the second-opinion reviewer RV008), lines 20-24: "
          "720 W. Adams, serial 187, the household of 'Kilgore, Frederick E.', HEAD, with 'Margaret' "
          "WIFE, 'Jerry L.' SON, 'Sandra A.' DAUGHTER and 'William D.' SON. The household is bounded "
          "by the serial numbers - 187 at line 20, 188 at line 25 (Keltner) - and line 19 belongs to "
          "the Collins household above. Read blind by cowork-opus and cowork-fable; both passed every "
          "control, both recorded CONFIDENCE high, and both reported unprompted that the crop held "
          "eight rows rather than the four the orchestrator intended - they read all eight and agree "
          "row for row. WHAT THIS SHEET DOES NOT SAY, both reviewers insisting: it gives the "
          "children's middle INITIALS only, never their full middle names; it names no Carolyn "
          "anywhere; and it gives the wife's given name only, with no maiden name and no initial - "
          "another Margaret (Magee, 'Mother') sits on the same sheet at line 12. So this sheet does "
          "NOT confirm that the three children are the siblings of ahn 7, and it does not identify "
          "the wife as ahn 15 beyond her being Frederick E. Kilgore's wife at Alexandria in April "
          "1950. Those identifications rest on name matching against a memorial page and the family "
          "card, and are named as such. NOT blind-read, supplied by the reviewers: Frederick E. 42, "
          "Margaret 38, Jerry L. 16, Sandra A. 13, William D. 12, all born Indiana.")
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("captions rewritten for 362 and 363")

ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
for e in ev:
    if e["event_id"] == "E0312":
        e["basis"] = (
          "1950 census, Monroe Township, Madison County, Indiana, E.D. 48-84, sheet 32, line 10 "
          "(image 362). The surname, the given name and initial, and the relationship word HEAD were "
          "read blind by cowork-opus and cowork-fable with padded controls; both passed all four "
          "controls and agreed. The verifier (RV007) independently confirmed the serial 294 against "
          "the neighbouring 293 and 295. His wife on line 11 is Carolyn S (E0313). This is his first "
          "record of any kind: E0140 rests on the family card narrative. THE PAGE NEVER WRITES "
          "'CECIL' - the second-opinion reviewer (RV008) is explicit that the earlier basis's remark "
          "that the inversion of Cecil Duane to Duane C. is 'ordinary' was an assertion about naming "
          "habits, not a fact of this document; it is WITHDRAWN. The identification as ahn 6 rests on "
          "the name pair, the county and the year set beside the family card's 1950 marriage. NOT "
          "blind-read, and supplied by the reviewers from columns outside the read crop: W M 19, "
          "married, born Indiana, farmer on his own farm, 48 hours.")
    if e["event_id"] == "E0313":
        e["basis"] = (
          "1950 census, Monroe Township, Madison County, Indiana, E.D. 48-84, sheet 32, line 11 "
          "(image 362), the line below Duane C. Knotts, with the surname carried down as a ditto "
          "rule. The given name Carolyn, the middle initial and the relationship word wife were read "
          "blind by cowork-opus and cowork-fable; both passed all four controls and agreed on Carolyn "
          "and on wife. THE MIDDLE INITIAL IS OVER-INKED: both readers read S, and one records that a "
          "blotted L cannot be excluded from the strokes; the second-opinion reviewer (RV008) "
          "examined it at 8x and concurred that S is the better fit and L cannot be excluded - "
          "carried as read, not smoothed. WHAT THE PAGE DOES NOT SAY, added on RV008's insistence: "
          "'Kilgore' and 'Sue' appear nowhere on it. She is a Carolyn S, 18, wife of Duane C. Knotts. "
          "Her equation with ahn 7 rests on the name pair, the county and the year beside the family "
          "card's 1950 marriage, exactly as E0315's does for Margaret; her absence from her father's "
          "Alexandria household on image 363 is consistent with a marriage that year but identifies "
          "nobody by itself. This is her first record of any kind: E0157 rests on the family card "
          "narrative. NOT blind-read, supplied by the reviewers: W F 18, married, born Indiana, "
          "office work at a tire and accessory store.")
    if e["event_id"] == "E0314":
        e["quote"] = ("720 W. Adams | 187- | No. | Kilgore, Frederick E. | Head // [ditto], Margaret | "
                      "Wife // [ditto], Jerry L. | Son // [ditto], Sandra A. | Daughter // [ditto], "
                      "William D. | Son")
        e["basis"] = (
          "1950 census, Alexandria, Madison County, Indiana, E.D. 48-77, sheet 22, lines 20-24 (image "
          "363). Read blind by cowork-opus and cowork-fable; both passed every control, both recorded "
          "CONFIDENCE high, and both reported unprompted that the crop held eight rows rather than the "
          "four the orchestrator had intended - they read all eight and agree row for row. The "
          "household is bounded by the serial numbers: 187 at line 20 and 188 at line 25 (Keltner). "
          "THE STREET INITIAL: the glyph before 'Adams' is blotted and was carried disputed by the "
          "blind readers (W or N for one, W or a looped H for the other). The verifier (RV007) settled "
          "it from the sheet itself - its skeleton matches this enumerator's capital W in the race "
          "column and every other address she wrote on the page (W. Jefferson, 716 and 724 W. Adams) - "
          "so W stands on the enumerator's own hand elsewhere, not on this glyph alone. WITHDRAWN "
          "after review: the earlier basis said this sheet and image 362 'corroborate each other' and "
          "'independently confirm the sibling set (Jerry Lee, Sandra Ann, William Dale)'. Both "
          "reviewers rejected that and they are right - neither sheet names the other's people, the "
          "census gives middle INITIALS only and never the full middle names, and Carolyn is not on "
          "this sheet at all. What the page carries is that this Frederick E. Kilgore was the husband "
          "of Margaret and the father of Jerry L., Sandra A. and William D. in April 1950; that those "
          "three are the siblings of ahn 7 is an inference from name matching against a memorial page. "
          "The tie to image 360 (his own 1908 birth certificate) is stated in ID005 and was NOT "
          "checkable inside this review package, which did not carry that image; his age of 42 here is "
          "consistent with a birth in February 1908 and no more than consistent. NOT blind-read, "
          "supplied by the reviewers: Frederick E. 42, Margaret 38, Jerry L. 16, Sandra A. 13, "
          "William D. 12, all born Indiana.")
    if e["event_id"] == "E0315":
        e["basis"] = (
          "1950 census, Alexandria, Madison County, Indiana, E.D. 48-77, sheet 22, line 21 (image "
          "363), the line below Frederick E. Kilgore, surname carried as a ditto rule. Read blind by "
          "cowork-opus and cowork-fable, both controls passed, both CONFIDENCE high, agreed; both "
          "reviewers confirmed the line verbatim. THE SHEET GIVES NO MAIDEN NAME AND NO INITIAL, and "
          "the second-opinion reviewer notes that a second Margaret (Magee, entered as 'Mother') sits "
          "on the same sheet at line 12, so the given name alone locates nobody. What the document "
          "carries is the marriage link: she was the wife of Frederick E. Kilgore at Alexandria in "
          "April 1950. That she is ahn 15 Margaret Hatton is the chart's claim, resting on the "
          "marriage, and is not on this page - both reviewers made the point unprompted and ID006 "
          "states it. NOT blind-read, supplied by the reviewers: W F 38, married, born Indiana.")
json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("bases rewritten for E0312-E0315")

rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
for r in rd:
    if r["reading_id"] == "E0315-line21":
        r["reading_id"] = "E0315-household-line21"
        r["note"] = ("Line 21 of the eight-row crop that was actually read, and the box below is that "
                     "eight-row crop - not a line-21 box. The verifier (RV007) caught the earlier id "
                     "'E0315-line21' as implying a tighter crop than the one the readers saw; renamed "
                     "rather than given an invented box. cowork-opus and cowork-fable, four padded "
                     "controls each, all passed, both CONFIDENCE high, agreed.")
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("reading renamed")

ids = json.load(open(os.path.join(REC, "identities.json"), encoding="utf-8"))
for i in ids:
    if i["identity_id"] == "ID005":
        i["note"] = ("One man across two records forty-two years apart: Frederick Earle Kilgore, born "
          "14 Feb 1908 at Alexandria, Madison County, on the birth certificate registered as image "
          "360, and Frederick E. Kilgore, head of a household at Alexandria in the same county in "
          "April 1950 on image 363, aged 42, which is consistent with that birth. CORRECTED after "
          "review: this block previously said the 1950 household's three children 'match the three "
          "siblings independently attributed to his daughter'. The sheet gives middle initials only "
          "and names no Carolyn, so that match is name matching against a memorial page, not "
          "independent confirmation, and it is not part of what identifies this man.")
    if i["identity_id"] == "ID003":
        i["note"] = ("A Duane C. Knotts heading a household in Monroe Township, Madison County, "
          "Indiana in April 1950 with a wife named Carolyn S. The chart's Cecil Duane Knotts married "
          "Carolyn Sue Kilgore in 1950 and lived at Alexandria in that county. THE PAGE NEVER WRITES "
          "'CECIL': the identification is the name pair, the county and the year set beside the "
          "family card, and both reviewers required that to be said plainly rather than carried by a "
          "remark that inverting the given names is ordinary.")
json.dump(ids, open(os.path.join(REC, "identities.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("identity notes corrected")

# THE 5 SEP LESSON: scan the WHOLE record for the withdrawn strings
import glob
hits = 0
for f in glob.glob(os.path.join(REC, "*.json")) + glob.glob(os.path.join(REC, "*.md")):
    t = open(f, encoding="utf-8").read()
    for w in WITHDRAWN:
        if w in t:
            print("  LEFTOVER", w, "in", os.path.basename(f)); hits += 1
print("withdrawn-string scan:", hits, "leftover(s)")
