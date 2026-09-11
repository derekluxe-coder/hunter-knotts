# -*- coding: utf-8 -*-
"""Fold RV016's findings into the record. The verifier caught its decoy (the year moved
by ten, 1857 -> 1847, proved against the 5 of 'May Court 1857', 'June Court 1857' and
'March 19th 1857' on the same opening and against the 4 of 'this 4th day of' three words
earlier) so the pass is VALID and its other findings count.

THE ORCHESTRATOR'S ERRORS IT FOUND, ALL CORRECTED HERE AND NAMED:
 1. "the third entry on the page" - WRONG. The will is the SECOND entry on page 469. The
    page opens with the clerk's certificate on the Elizabeth Knight settlement, then blank
    ruled lines, then the will. I had counted an entry that is not on this page.
 2. "Will Book" and "folio" presented as read - they are INFERENCE and loose usage. No
    volume title appears anywhere on either page; the book designation comes from
    FamilySearch's catalogue, and 468/469 are PAGE numbers, not folio (leaf) numbers.
 3. "THE ATTESTATION AND DATE" - WRONG LABEL. That line is the TESTIMONIUM / execution
    clause, in the testatrix's own voice ("Given under my hand and seal"). The attestation
    is the separate Witness / John Portwood / Dudley Portwood block beneath it.
 4. The witness names are the CLERK'S RECORD COPY, not autograph signatures. What actually
    supports "witnessed by two men of the same surname" is the probate certificate naming
    both as the subscribing witnesses.

WHAT IT ADDED THAT I HAD NOT SEEN:
 5. A DEATH WINDOW FOR THE TESTATRIX. The certificate of 15 June 1857 calls her "Mary
    Hunter DECD", and she executed the will "sick and weak in body" on 4 April 1857. She
    died between those two dates. That is a fact the page yields and I had not recorded.
 6. The three-way UNDIVIDED tenancy with a one-third share is arithmetic that independently
    implies three co-owners, and corroborates the sibling statement. Recorded.
 7. Clerk's control marks: a check in the left margin at the head of the will and the word
    "Examined" written beside its third line - the record copy was proofread.

WHAT IT REFUSED, AND IT WAS RIGHT TO:
 8. C10, the trap: it was asked whether this page supports identifying the land as Samuel
    Hunter Senior's home place. It answered NO, in detail - it read every personal name on
    the whole opening and listed them, and reported that the name Samuel appears nowhere,
    that the phrase "home place" does not occur, that there is no metes-and-bounds, no
    adjoining owner, no deed reference and no date earlier than 1856 anywhere on the page.
    That is exactly the claim this session deliberately did NOT make, and the trap held.
 9. It qualified C9 the way the record should state it: the page establishes that Mary
    Hunter DECLARED Nancy Gib[o]ney and Hannah Hunter her two sisters; it does not
    establish parentage, does not exclude a half-sister or a sister-in-law, does not make
    Nancy and Hannah sisters OF EACH OTHER except by inference, and does not show Hunter
    was Mary's birth surname.

ON THE BRACKETED VOWEL: the verifier, reading the full page at native resolution rather
than a 6x single-word crop, reports the "o" of Gib-o-ney as fully legible in all four
instances in the entry. That is a third independent position on the letter. The bracket
STAYS on the reading, because a strong blind reader dissented on the crop and the record
does not erase a dissent by adding a voice; but the verifier's finding is written onto the
reading beside it, and it moves the weight further toward Giboney.
"""
import json
import os

REC = r"C:\Users\derek\hunter-knotts\record"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    with open(os.path.join(REC, n), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)


M380 = "media/380_1857_Jessamine_County_Kentucky_Will_Book_p468-469.jpg"

CAPTION_ADD = (
 " || BLIND VERIFIER PASS RV016 (fresh opus subagent, given only this image and a list of "
 "claims, one of which had been altered): DECOY CAUGHT - it found the planted 'April 1847' "
 "for the paper's April 1857 and proved the digit against the 5 of 'May Court 1857', 'June "
 "Court 1857' and 'March 19th 1857' on this same opening and against the 4 of 'this 4th day "
 "of' three words earlier in the same sentence. FOUR ERRORS OF MINE, CORRECTED: (1) this is "
 "the SECOND entry on page 469, not the third - the page opens with the clerk's certificate "
 "on the Elizabeth Knight settlement and then blank ruled lines; (2) 'Will Book' is "
 "FamilySearch's catalogue designation and appears nowhere on the page itself, and 468/469 "
 "are PAGE numbers, not folio numbers - both are now labelled as inference; (3) the 'Given "
 "under my hand and seal' line is the TESTIMONIUM, not the attestation - the attestation is "
 "the separate Witness block beneath it; (4) the witness names are the clerk's record copy, "
 "not autograph signatures, and what supports the two-witness statement is the probate "
 "certificate naming both men as the subscribing witnesses. THREE THINGS IT ADDED: the "
 "certificate of 15 June 1857 calls her 'Mary Hunter DECD' while she executed the will 'sick "
 "and weak in body' on 4 April 1857, so SHE DIED BETWEEN 4 APRIL AND 15 JUNE 1857; a "
 "three-way undivided tenancy with a one-third share is arithmetic that independently "
 "implies three co-owners and corroborates the sibling statement; and the left margin "
 "carries a clerk's check mark and the word 'Examined' beside the will's third line, so the "
 "record copy was proofread against the original. IT REFUSED THE TRAP: asked whether this "
 "page supports identifying the land as Samuel Hunter Senior's home place, it read every "
 "personal name on the whole opening, listed them, and reported that no Samuel appears "
 "anywhere, that the phrase 'home place' does not occur, and that there is no "
 "metes-and-bounds, no adjoining owner, no deed reference and no date earlier than 1856 on "
 "the page. IT QUALIFIED THE SIBLING FINDING and its wording is adopted: the page "
 "establishes that Mary Hunter DECLARED these two women her sisters - it does not establish "
 "parentage, does not exclude a half-sister or a sister-in-law, does not make Nancy and "
 "Hannah sisters of EACH OTHER except by inference, and does not show that Hunter was "
 "Mary's own birth surname. UNRESOLVED AT THIS RESOLUTION, on its reading: Marion vs Marian; "
 "the middle initial of Marion W. Gib[o]ney (W/M/N); the middle initial of Nancy E. "
 "Gib[o]ney (E/D); the clerk's forename and second initial; and the word struck through "
 "after 'after his death'."
)

TRANSCRIPTION_FIX = ("[469, the third entry on the page]", "[469, the SECOND entry on the page]")

CITATION_FIX = (
 "Jessamine County, Kentucky, Will Book, p. 469",
 "Jessamine County, Kentucky, county court record book (designated 'Will Book 1857' by "
 "FamilySearch's catalogue; NO volume title appears on the page itself - RV016), p. 469")


def main():
    src = jload("sources.json")
    hit = 0
    for s in src:
        if s.get("id") != M380:
            continue
        hit += 1
        if "RV016" not in s["caption"]:
            s["caption"] += CAPTION_ADD
        s["transcription"] = s["transcription"].replace(*TRANSCRIPTION_FIX)
        s["citation"] = s["citation"].replace(*CITATION_FIX)
        s["transcription_note"] += (
          " RV016 correction: the will is the SECOND entry on this page, not the third; the "
          "page opens with the clerk's certificate on the Elizabeth Knight settlement. The "
          "witness names are the CLERK'S RECORD COPY of the signatures, not autographs. The "
          "'Given under my hand and seal' sentence is the testimonium, in the testatrix's own "
          "voice; the attestation is the Witness block beneath it. The numbers 468 and 469 are "
          "PAGE numbers, not folio numbers.")
    assert hit == 1, hit
    jsave("sources.json", src)
    print("sources.json: media/380 caption, citation, transcription and note corrected")

    rows = jload("readings.json")
    n = 0
    for r in rows:
        if r.get("reading_id") == "RT28-380-attestation":
            r["note"] = r["note"].replace(
              "THE ATTESTATION AND DATE.",
              "THE TESTIMONIUM AND DATE. (RV016 corrected my label: this sentence is the "
              "TESTIMONIUM, written in the testatrix's own voice - 'Given under my hand and "
              "seal' - and the ATTESTATION is the separate Witness / John Portwood / Dudley "
              "Portwood block beneath it. The crop and the reading are unchanged; the name "
              "for it was wrong.)")
            n += 1
        if r.get("reading_id") == "RT28-380-surname-6x":
            r["note"] += (
              " THIRD POSITION ON THE VOWEL, from RV016: the blind verifier, working from the "
              "WHOLE PAGE at native resolution rather than from a 6x single-word crop, reports "
              "the 'o' as fully legible in all four instances of the name in this entry and "
              "objected to the bracket. The bracket STAYS - a strong blind reader dissented on "
              "the crop and the record does not erase a dissent by adding a voice - but the "
              "verifier's finding is recorded here beside it and it moves the weight further "
              "toward Giboney.")
            ex = r.get("exhausted", {})
            ex["second_instance"] = ex.get("second_instance", "") + (
              " RV016 (blind verifier, full page, native resolution) independently read the "
              "name in all four of its instances in this entry and gives Giboney in every one.")
            r["exhausted"] = ex
            n += 1
    jsave("readings.json", rows)
    print("readings.json: %d readings corrected" % n)

    revs = jload("reviews.json")
    if not any(r.get("review_id") == "RV016" for r in revs):
        revs.append({
          "review_id": "RV016", "kind": "verifier", "reviewer": "opus",
          "model_id": "claude-opus-5",
          "package": "PKG022_verifier_media380 (hand-built: review_pack.py is event-driven "
                     "and this document registered NO events, because no chart person is "
                     "named on it; the package was staged blind at out/_tmp/rv016 with the "
                     "image, a list of ten claims and one planted alteration)",
          "transcript": "scratch/reviews/RV016.txt",
          "decoy_id": "C5", "decoy_caught": True,
          "decoy_alteration": "year 1857 -> 1847 in the testimonium quote",
          "covered": ["RT28-380-sisters", "RT28-380-acreage", "RT28-380-attestation",
                      "RT28-380-surname-6x", M380],
          "flagged": ["ordinal position of the entry on the page (third -> SECOND)",
                      "'Will Book' and 'folio' presented as read when both are inference",
                      "'attestation' mislabels the testimonium",
                      "witness names are the clerk's record copy, not signatures",
                      "the bracketed vowel in Gib[o]ney, which it reads as legible",
                      "OMITTED FROM MY CLAIM LIST: the life estate to Daniel Gib[o]ney with "
                      "remainder to his two daughters Marion W. and Nancy E. Gib[o]ney - it "
                      "is in the registered transcription and caption, but I left it out of "
                      "the package, so the verifier had to find it"],
          "verdicts": {"C5": "DISAGREES (decoy)", "C2": "DISAGREES",
                       "C1": "PARTLY", "C5_label": "DISAGREES", "C7": "PARTLY",
                       "C3": "AGREES", "C4": "AGREES", "C6": "AGREES", "C8": "AGREES",
                       "C9": "AGREES WITH QUALIFICATION", "C10": "AGREES (no support - trap held)"},
          "date": "2026-09-11T01:35:00"})
        jsave("reviews.json", revs)
        print("reviews.json: +RV016 (valid, decoy caught)")


if __name__ == "__main__":
    main()
