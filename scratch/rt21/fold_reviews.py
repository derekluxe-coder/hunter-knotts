# -*- coding: utf-8 -*-
"""Folding in what the two blind reviewers found. Both caught their decoy (RV009 fable
on E0326, RV010 opus on E0327). Both independently disclosed the same start-up-context
leak, which is a third and fourth confirmation of the harness defect. Everything below
is a correction to MY write-up, not to a reader's transcription, and each is named on
the record it touches.

  1. THE STREET. Both reviewers read a letter the orchestrator never saw: the margin
     label over these rows carries a B. THEY DISAGREE ON THE COMPASS WORD - fable read
     "East South B Street", opus read "East North B Street" - and Ancestry's index gives
     "East South Street" with no letter. Carried as "East [South/North] B Street", and
     C065 opened. Not smoothed to whichever is convenient.
  2. DWELLING AND FAMILY NUMBERS. Both reviewers found the same thing: the enumerator's
     INK gives dwelling 275, family 308, and a lighter PENCIL renumbering over it gives
     80 and 311, which is what the index carries. opus fixed the pencil family number
     from its neighbours in the same series (line 63 = 310, line 74 = 81/312). I had
     quoted the pencil as though it were the enumerator's.
  3. THE YEAR DIGITS ON LINES 68 AND 71 ARE GENUINELY DISPUTED and the disagreement is
     with the page's own arithmetic, not among careless readers. C065.
  4. "Monroe Township" is nowhere on the certificate. Removed from E0316.
  5. "Tipton County" is supplied to "Windfall, Ind." from geography. Said so.
  6. E0323 named her "Mary J. Miser" while citing only the sheet, which calls her by a
     ditto for Leer. The certificate is added to its sources.
  7. Two occupations were missing from the transcription: Edward Leer "Lamp flue
     gatherer", Joseph Kilgore "Plate opener (Tin Mill)".
  8. The "2 living" figure was dropped from the quote of her line.
  9. "The Kilgore boys are hers" and "Kilgore widow" are inferences, not the schedule's
     words.
"""
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M376 = ("media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_"
        "Alexandria_Madison.jpg")
M377 = ("media/377_1900_census_Pipe_Creek_Madison_IN_ED106_sheet13_Leer_household_"
        "Kilgore_stepsons.jpg")
PLACE = ("2316 East [South/North] B Street, Elwood City ward 2, Pipe Creek Township, "
         "Madison County, Indiana")

REV = (
 " || CORRECTED AFTER TWO BLIND REVIEWS (RV009 second opinion, RV010 verifier; both "
 "caught their decoy). THE ORCHESTRATOR'S ERRORS, NAMED: (a) THE STREET CARRIES A "
 "LETTER I NEVER SAW. Both reviewers rotated the margin label and read a B - 'East "
 "South B Street' (fable) and 'East North B Street' (opus) - the next block of lines "
 "being the C street either way. They DISAGREE on the compass word and Ancestry's index "
 "gives 'East South Street' with no letter at all, so it is carried as East "
 "[South/North] B Street and opened as C065 rather than settled by picking one. (b) "
 "DWELLING 80 AND FAMILY 311 ARE A CLERK'S PENCIL RENUMBERING, not the enumerator's "
 "ink, which reads dwelling 275 and family 308; both reviewers found this independently "
 "and the verifier fixed the pencil family number from its neighbours in the same series. "
 "My quote presented the pencil figures as read off the schedule. Both numbering systems "
 "are now stated. (c) 'the Kilgore boys are hers' and 'a Kilgore widow' are INFERENCES: "
 "the schedule says step-sons OF THE HEAD, which is a statement about their relation to "
 "Charles M. Leer, and no document here says widow. The words are withdrawn from the "
 "basis text and the inference is labelled as one.")

EV = {
 "E0322": {"place": PLACE,
   "quote": ("[ditto rule for the surname] Elmer - Step-son - w m Nov. 1882 17 S  "
             "[line 72; the head of the family on line 67 is 'Leer, Charles M - Head - w m "
             "Oct 1848 51 M 10'. The dwelling and family are numbered TWICE on this sheet: "
             "the enumerator's ink gives dwelling 275, family 308, and a lighter clerk's "
             "pencil over it gives 80 and 311, which is what the index carries.]"),
   "add": REV},
 "E0323": {"place": PLACE,
   "quote": ("[ditto rule for the surname], Mary J. - Wife - w f Aug 185[1/7] 48 M 10 - "
             "4 [children born] - 2 [of these children living]"),
   "add": REV + (" (d) the quote carried '4 children born' and dropped '2 LIVING'; the "
                 "second figure is restored and it is the one doing half the identifying "
                 "work, because the two children in this house who are not the head's own "
                 "sons are the two Kilgore boys. (e) THE VERIFIER READS THE YEAR AS 1857 "
                 "OUTRIGHT, against one blind reader's 1851 and the other's bracketed "
                 "[1/7]; the age 48 on the same line requires 1851 and 1857 would give 42. "
                 "The disagreement is on the page and is recorded as C065, not resolved "
                 "into whichever digit makes the arithmetic work. (f) the verifier is "
                 "right that this event named her 'Mary J. Miser' while citing only a "
                 "sheet that calls her by a ditto rule for Leer; her son's death "
                 "certificate, which is where MISER comes from, is added to its sources.")},
 "E0318": {"add": (" || AFTER THE BLIND REVIEWS: the certificate's ink says 'Windfall, "
                   "Ind.' and nothing more. TIPTON COUNTY IS SUPPLIED - Windfall town lies "
                   "in Tipton County - and is independently what his son Fred's 1908 birth "
                   "certificate (image 360) gives as Elmer's birthplace. It is not read off "
                   "this document and is not claimed to be. Both reviewers verified the "
                   "date lock itself: 54 y 6 m 0 d back from 26 May 1937 is 26 Nov 1882 and "
                   "the census says Nov. 1882.")},
 "E0316": {"place": "R.R. #1, Alexandria, Madison County, Indiana",
   "add": (" || AFTER THE BLIND REVIEWS: 'Monroe Township' is REMOVED from the place. The "
           "verifier is right that the certificate has no township blank at all - PLACE OF "
           "DEATH offers county, incorporated town or city, and street - and I had supplied "
           "the township from his other records. Both reviewers also disclosed that the day "
           "of death was in their own injected context and both said their confirmation of "
           "it should be discounted for that reason; that is why the clean re-ask is owed.")},
 "E0319": {"add": (" || THE VERIFIER SAYS THIS UNDERSTATES THE EVIDENCE: 'Farmer' is "
                   "written large, clean and unbroken and nothing about it is merely "
                   "probable. It stays PROBABLE anyway, because the reason is a rule and "
                   "not a doubt - the word was a CONTROL on this document, never a target, "
                   "and a control is not a reading. The target read that would raise it is "
                   "owed and is one crop.")},
 "E0317": {"add": (" || AFTER THE BLIND REVIEWS, both of which AGREE with this event: the "
                   "verifier notes that image 377 carries none of the parentage text and "
                   "bears on it only through the 'Step-son' relation. That is exactly what "
                   "it is cited for and the basis now says so. Both reviewers independently "
                   "endorsed the [G/H] bracket and one wrote: 'do not let anyone quietly "
                   "resolve it to Gilbert without a better image.'")},
}


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


def main():
    ev = jload("events.json")
    n = 0
    for e in ev:
        f = EV.get(e.get("event_id"))
        if not f:
            continue
        if "place" in f:
            e["place"] = f["place"]
        if "quote" in f:
            e["quote"] = f["quote"]
        e["basis"] = (e["basis"]
                      .replace("so the Kilgore boys in the house are hers",
                               "and the inference - it is an inference and not a statement "
                               "of the schedule - is that the Kilgore boys in the house are "
                               "hers")
                      .replace("Mary J. was a Kilgore widow who married",
                               "Mary J. had been married to a Kilgore before she married")
                      .replace("a Kilgore WIDOW who married", "married to a Kilgore before "
                               "she married"))
        e["note"] = str(e.get("note") or "") + f["add"]
        n += 1
    for e in ev:
        if e.get("event_id") == "E0323" and M376 not in e["source_ids"]:
            e["source_ids"].append(M376)
            e.pop("single_source_reason", None)
    jsave("events.json", ev)
    print("events.json: %d events corrected after RV009 and RV010" % n)

    src = jload("sources.json")
    for s in src:
        if s.get("id") != M377:
            continue
        s["caption"] = (s["caption"]
            .replace("East South Street no. 2316",
                     "East [South/North] B Street no. 2316 - both blind reviewers read a "
                     "letter B on the rotated margin label that the orchestrator had "
                     "missed, and they disagree on the compass word (fable South, opus "
                     "North) while Ancestry's index gives East South Street with no letter; "
                     "see C065")
            .replace("Dwelling 80, family 311,",
                     "Dwelling and family numbered TWICE - the enumerator's INK gives "
                     "dwelling 275, family 308, and a lighter clerk's PENCIL over it gives "
                     "80 and 311, which is what the index carries -")
            .replace("Mary J. Wife (b. Aug 1851, 4 children born, 2 living)",
                     "Mary J. Wife (b. Aug 185[1/7], 4 children born, 2 living; the "
                     "verifier reads the final digit 7 outright and the age 48 requires 1 - "
                     "C065)")
            .replace("KILGORE, JOSEPH and ELMER, STEP-SONS",
                     "KILGORE, JOSEPH (b. June 18[7/9]8 - the same disputed digit, C065) "
                     "and ELMER, STEP-SONS"))
        s["transcription"] = (s["transcription"]
            .replace("East South Street, 2316, dwelling 80, family 311:",
                     "East [South/North] B Street, 2316; dwelling 275 in ink (80 in pencil "
                     "over it), family 308 in ink (311 in pencil over it):")
            .replace("48 M 10, 4 [children born]", "48 M 10, 4 [children born] 2 [living]")
            .replace("Edward - Son - w m July 1874 25 S - Indiana |",
                     "Edward - Son - w m July 1874 25 S - Indiana - Lamp flue gatherer "
                     "[reviewer-read] |")
            .replace("Joseph - Step-son - w m June 18[9/7]8 21 S - Indiana |",
                     "Joseph - Step-son - w m June 18[7/9]8 21 S - Indiana - Plate opener "
                     "(Tin Mill) [reviewer-read] |"))
        s["caption"] += (
            " AFTER TWO BLIND REVIEWS (RV009 fable, RV010 opus, both decoys caught): the "
            "street letter, the two numbering systems and two occupations (Edward Leer "
            "'Lamp flue gatherer', Joseph Kilgore 'Plate opener (Tin Mill)') are the "
            "reviewers' readings, not the orchestrator's. Both reviewers also disclosed "
            "that this repository's recent commit messages were injected into their own "
            "start-up context and named the decedent and his death date - the same defect "
            "the blind readers found, independently confirmed twice more.")
    jsave("sources.json", src)
    print("sources.json: media/377 corrected")

    cf = jload("conflicts.json")
    assert not any(c.get("conflict_id") == "C065" for c in cf)
    cf.append({
        "conflict_id": "C065", "status": "OPEN", "severity": "low",
        "subject_ahn": 57, "subject_name": "Mary J. Miser",
        "question": ("On the 1900 Pipe Creek sheet (image 377), two year digits and the "
                     "street name do not settle. Is Mary J. born Aug 1851 or Aug 1857, is "
                     "Joseph born June 1878 or June 1898, and does the margin label read "
                     "East SOUTH B Street or East NORTH B Street?"),
        "positions": [
            {"claim": "1851 / 1878, and the ages are right",
             "type": "the page's own arithmetic, and one blind reader on each line",
             "support": ("The age column on Mary J.'s line reads 48 and on Joseph's reads "
                         "21, against a census day of 1 June 1900; an August birth gives "
                         "1851 and a June birth gives 1878. cowork-opus read 1851 outright "
                         "on line 68, and on line 71 overturned its own first impression of "
                         "1898 by measuring per-digit ink-width profiles - digits 2 and 4 "
                         "show the hourglass waist of an 8, digit 3 tapers monotonically to "
                         "a point with no waist, i.e. a 7.")},
            {"claim": "1857 / 1898, as the ink stands",
             "type": "the blind verifier, and one blind reader hedging each line",
             "support": ("RV010 (opus verifier, at magnification) reads the fourth digit of "
                         "line 68 as this hand's 7 - a horizontal head-bar and a long "
                         "diagonal descender, drawn the same way in 1874 and 1879 on the "
                         "lines below - and the third digit of line 71 as this hand's 9, "
                         "closed top loop and straight open descender, drawn the same way "
                         "in the 1879 directly above. cowork-fable bracketed both digits "
                         "rather than choose.")},
            {"claim": "the street", "type": "two blind reviewers and an index",
             "support": ("RV009 reads 'East South B Street', RV010 reads 'East North B "
                         "Street', Ancestry's index gives 'East South Street'. All three "
                         "sources for the compass word cannot be right; two of the three "
                         "agree on a letter B that the orchestrator never saw at all.")}],
        "evidence": [M377],
        "resolves_if": ("A single crop of each disputed digit and of the margin label, put "
                        "to two strong readers as its own target with a same-hand figure "
                        "control - the sheet has a 7, an 8, a 9 and a 1 within four lines "
                        "of each other, so the exemplars are on the page. The street also "
                        "settles from the Elwood City ward 2 enumeration district's other "
                        "sheets."),
        "note": ("Nothing on the chart turns on any of it: Mary J.'s birth year is carried "
                 "from her own line either way and is not used to identify her, Joseph is "
                 "not on the chart, and the street is an address. It is recorded because a "
                 "blind verifier and a blind reader read the same digit differently, on the "
                 "same page, and a record that quietly took whichever digit made the "
                 "arithmetic work would be smoothing itself."),
        "opened": "2026-09-10"})
    jsave("conflicts.json", cf)
    print("conflicts.json: +C065 (the two year digits and the street)")


if __name__ == "__main__":
    main()
