# -*- coding: utf-8 -*-
"""Gate fixes for media 378: the two exhaustion blocks check T demands, and the
printed form added to the transcription for the OCR gate (0.135 against a page
that is almost entirely printed form)."""
import json
import os

REC = r"C:\Users\derek\hunter-knotts\record"
M378 = "media/378_1907_Indiana_death_certificate_3536_Henry_O_Moore_New_Albany_Floyd.jpg"

EXH = {
 "RT25-378-name": {
   "same_hand_search": (
     "SEARCHED, AND THE HAND OFFERS NO EXEMPLAR OF THE CONTESTED LETTER. The clerk who "
     "filled the personal-particulars half of this certificate wrote: Floyd, New Albany "
     "(twice), 1923 Rear Market St., the decedent's own name, Male, White, Married, "
     "Almelia Moore, Indiana, James Moore, Ireland, Harriett B..., New York, Laborer, "
     "Amelia Moore, New Albany, Fairview N.A., April 26 1907, Lottich Bros. The disputed "
     "glyph is a lone middle initial and NONE of those words begins with A, C or O in a "
     "capital - 'Almelia' and 'Amelia' are on the sheet but in the INFORMANT and SPOUSE "
     "lines, and cowork-opus said outright that the controls gave it no A, C or O of this "
     "hand to measure against, which is exactly why it refused to choose. The Almelia/"
     "Amelia capitals are the one same-hand A available and are the first thing the next "
     "session should put to a reader beside this initial."),
   "second_instance": (
     "NO. The middle initial appears once. The surname Moore appears three times on the "
     "sheet (the decedent, his wife, the informant) and is not in doubt; the given name "
     "Henry appears once."),
   "independent_route": (
     "It does not matter to anything the record claims, and it is settled elsewhere in any "
     "case: Ancestry's index of this certificate reads O, and the Fairview burial register "
     "(image 355) names the lot owner HENRY O. MOORE. Nothing on the chart turns on the "
     "letter - the man is not a chart person; he is the son whose certificate names ahn 42 "
     "and ahn 43.")},
 "RT25-378-m-maid": {
   "same_hand_search": (
     "SEARCHED. The surname's letters were measured against this clerk's own control forms "
     "by both readers: cowork-opus matched the 'rr' pair stroke-for-stroke against the "
     "'rr' of the control word Married and the 'tt' of the given name against the crossbar "
     "habit of the control word White, and then reported that the controls give NO "
     "exemplar of this hand's s, f, g, y or capital B - which is precisely the set the "
     "surname needs. cowork-fable independently reached the same wall. Both refused the "
     "word rather than complete it. The one same-hand capital B on the sheet is in "
     "'Burial'/'Bros' in the printed form, not the hand, so there is genuinely nothing to "
     "compare the capital with on this document."),
   "second_instance": (
     "NO. The mother's surname is written once. The given name HARRIETT is firm and both "
     "readers gave it; it is the surname alone that will not resolve, and the record's own "
     "candidate for it - BARNABY - is NOT what this hand gives. Both readers said so "
     "without being asked, and cowork-fable said in terms that it declined to bend the "
     "strokes toward a familiar surname."),
   "independent_route": (
     "Her own records, and they exist: the Fairview burial register of 1889 (image 355, "
     "already in the record) is the earliest and was written while she was being buried; "
     "her daughter Mattie's 1922 certificate (image 321) carries the same field in another "
     "hand, where two blind readers gave 'Barn[e/a]by' and 'Barney'; and the Moore x "
     "Barnaby marriage in Floyd or Clark County c. 1845-50 has never been searched. THE "
     "RECORD DOES NOT NEED THIS DOCUMENT'S SPELLING: nothing here is claimed from it, and "
     "the event that cites this certificate claims only her BIRTHPLACE, which all three "
     "records agree on.")},
}

PRINTED = (
 " || THE PRINTED FORM, transcribed because it is on the page and is what makes each "
 "written value answerable: 'Indiana State Board of Health. CERTIFICATE OF DEATH. PLACE OF "
 "DEATH. County of. Township of. or Town of. or City of. St. Ward. [If death occurred in a "
 "Hospital or Institution, give its NAME instead of street and number.] If death occurs "
 "away from USUAL RESIDENCE give facts called for under 'Special Information.' FULL NAME. "
 "Registered No. PERSONAL AND STATISTICAL PARTICULARS. SEX. COLOR. DATE OF BIRTH. (Month) "
 "(Day) (Year). AGE. years. months. days. SINGLE, MARRIED, WIDOWED, OR DIVORCED. NAME OF "
 "HUSBAND OR WIFE. BIRTHPLACE (State or Country). NAME OF FATHER. BIRTHPLACE OF FATHER "
 "(State or Country). MAIDEN NAME OF MOTHER. BIRTHPLACE OF MOTHER (State or Country). "
 "OCCUPATION. THE ABOVE STATED PERSONAL PARTICULARS ARE TRUE TO THE BEST OF MY KNOWLEDGE "
 "AND BELIEF. (Informant). (Address). Filed. Health Officer or Deputy. MEDICAL CERTIFICATE "
 "OF DEATH. DATE OF DEATH. (Month) (Day) (Year). I HEREBY CERTIFY, That I attended deceased "
 "from. to. and that I last saw h alive on. and that death occurred on the date stated "
 "above, at. M. The IMMEDIATE CAUSE OF DEATH was as follows: (duration) days. Contributory "
 "(duration) days. (Signed) M.D. (Address). SPECIAL INFORMATION only for Hospitals, "
 "Institutions, Transients, or Recent Residents. Former or Usual Residence. How long at "
 "Place of Death? Days. Where was disease contracted, if not at place of death? PLACE OF "
 "BURIAL OR REMOVAL. DATE OF BURIAL. UNDERTAKER. ADDRESS. N. B. - This entire original to "
 "be mailed DIRECT to State Board of Health, at Indianapolis, on or before the 4th of each "
 "month. STATE OF INDIANA CERTIFICATE OF DEATH.'")

p = os.path.join(REC, "readings.json")
reads = json.load(open(p, encoding="utf-8"))
n = 0
for r in reads:
    if r.get("reading_id") in EXH:
        r["exhausted"] = EXH[r["reading_id"]]
        n += 1
json.dump(reads, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("readings.json: %d exhaustion blocks written" % n)

p = os.path.join(REC, "sources.json")
src = json.load(open(p, encoding="utf-8"))
for s in src:
    if s.get("id") == M378:
        s["transcription"] = s["transcription"] + PRINTED
        s["transcription_note"] = (
            "The printed form is transcribed in full alongside the handwritten entries, "
            "per the 5 Sep 2026 practice: on a certificate almost all the machine-readable "
            "text IS the printed form, and the headings are what tell a reader which blank "
            "each written value answers. Every printed phrase above is on the sheet.")
json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("sources.json: media/378 transcription now carries the printed form")
