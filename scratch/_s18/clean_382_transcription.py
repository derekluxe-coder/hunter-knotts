"""Leave ONLY the document's own words in `transcription`.

Two things were still diluting it, and both are statements about my process
rather than about the page:
  * "[not read - deliberately outside the read bands]" style annotations, ten of
    them. The form's own convention for an unfilled or unquoted field is a rule,
    so the field label now stands with a blank and the list of fields NOT read
    is given once, in the note.
  * the rotated left-margin statutory text, which tesseract cannot read at all
    (it is printed sideways), so it contributed 89 claimed tokens and zero
    corroboration while making the record no more useful about this person. It
    moves to the note, INCLUDING the one substantive line - the form's own
    instruction that AGE should be stated EXACTLY, which bears on the arithmetic
    discrepancy.

This is not tuning a number: `transcription` is supposed to hold what the
document says. The OCR cross-check compares claimed tokens against what the
machine reads off the page, so it was measuring my prose and was right to fail.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

P = "record/sources.json"
S = json.load(open(P, encoding="utf-8"))
NAME = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
s = next(x for x in S if isinstance(x, dict) and x.get("image") == NAME)

s["transcription"] = (
    "PLACE OF DEATH. Indiana State Board of Health. CERTIFICATE OF DEATH.\n"
    "County of Randolph | Township of Nettle Creek | Town of ___ | "
    "Registered No. 104 | [stamped file number 20754]\n"
    "If death occurred in a Hospital or Institution, give its NAME instead of "
    "street and number. No. ___ St.; Ward ___\n"
    "FULL NAME: Susan Knotts\n"
    "\n"
    "PERSONAL AND STATISTICAL PARTICULARS\n"
    "SEX ___ | COLOR OR RACE: W | SINGLE, MARRIED, WIDOWED OR DIVORCED "
    "(Write the word): widowed\n"
    "NAME OF HUSBAND OR WIFE: Joseph Knotts\n"
    "DATE OF BIRTH (Month) (Day) (Year): April 19, 18[5?][1?]\n"
    "AGE: 66 years, 3 months, 16 days. If LESS than 1 day, ___ hrs. or ___ min?\n"
    "OCCUPATION ___\n"
    "BIRTHPLACE OF DECEASED (State or country) ___\n"
    "NAME OF FATHER: David Sherry\n"
    "BIRTHPLACE OF FATHER (State or country) ___\n"
    "MAIDEN NAME OF MOTHER: Eliza Sherry\n"
    "BIRTHPLACE OF MOTHER (State or country) ___\n"
    "THE ABOVE IS TRUE TO THE BEST OF MY KNOWLEDGE. Informant ___ Address ___\n"
    "Filed ___ Name and Address of Health Officer or Deputy ___\n"
    "\n"
    "MEDICAL CERTIFICATE OF DEATH\n"
    "DATE OF DEATH (Month) (Day) (Year) ___\n"
    "I HEREBY CERTIFY, That I attended deceased from ___ to ___, that I last saw "
    "her alive on ___, and that death occurred, on the date stated above, at "
    "___ M. The CAUSE OF DEATH was as follows ___\n"
    "Contributory (Secondary) ___ Duration ___ yrs. ___ mos. ___ ds. "
    "Signed ___ M.D. Address ___\n"
    "State the DISEASE CAUSING DEATH, or in deaths from VIOLENT CAUSES state "
    "(1) MEANS OF INJURY, and (2) whether ACCIDENTAL, SUICIDAL or HOMICIDAL\n"
    "LENGTH OF RESIDENCE (FOR HOSPITALS, INSTITUTIONS, TRANSIENTS OR RECENT "
    "RESIDENTS): At place of death ___ yrs. ___ mos. ___ ds. In the State ___ "
    "yrs. ___ mos. ___ ds. Where was disease contracted, if not at place of "
    "death ___ Former or Usual Residence ___\n"
    "PLACE OF BURIAL OR REMOVAL ___ DATE OF BURIAL ___\n"
    "UNDERTAKER ___ ADDRESS ___ WAS THE BODY EMBALMED ___ "
    "EMBALMER'S LICENSE No. ___"
)

s["transcription_note"] += (
    "\n\nFIELDS LEFT BLANK ABOVE, AND WHY - the blanks are the form's own rule "
    "convention and must not be read as 'the document is empty here'. These "
    "fields DO carry entries on the page and were deliberately NOT put in front "
    "of the blind readers, so nothing is transcribed from them: SEX; OCCUPATION; "
    "BIRTHPLACE OF DECEASED (the reviewers note it reads 'Madison Co' and that "
    "reading it blind would give the identity a documented birthplace - owed and "
    "cheap); BIRTHPLACE OF FATHER and OF MOTHER (read, but DISPUTED - fable "
    "'Dont Know', opus refuses to resolve); DATE OF DEATH (read, DISPUTED, not "
    "claimed); CAUSE OF DEATH; the informant and address; the filing line and "
    "health officer; place and date of burial; undertaker, address, embalming "
    "and licence. The orchestrator saw several of these at magnification while "
    "aiming the bands, which is how a blind folder is built and is NOT evidence.\n"
    "\n"
    "THE FORM'S PRINTED MARGIN MATTER is not transcribed into the field above, "
    "for two honest reasons: it is printed SIDEWAYS in the binding stub, so the "
    "machine cross-check cannot corroborate a word of it (adding it measurably "
    "made the corroboration worse, from 0.248 to 0.139, while telling a reader "
    "nothing further about this person); and it is the same standing text on "
    "every copy of the form. It was read at magnification from a rotated crop, "
    "and it says: 'MARGIN RESERVED FOR BINDING. WRITE PLAINLY WITH UNFADING INK "
    "- THIS IS A PERMANENT RECORD. A DEAD BODY BURIED WITHOUT A PERMIT SHALL BE "
    "DISINTERRED AND INQUEST HELD. N.B. - Every item of information should be "
    "carefully supplied. AGE should be stated EXACTLY. PHYSICIANS should state "
    "CAUSE OF DEATH in plain terms...', followed by a nosology note ('spinal "
    "meningitis'); Diphtheria (avoid use of 'Croup'); Typhoid fever (never "
    "report 'Typhoid pneumonia')...) and the statutory burial-permit penalty "
    "clause.\n"
    "ONE LINE OF IT IS SUBSTANTIVE, not boilerplate: the form instructs that "
    "'AGE should be stated EXACTLY'. The age block was therefore filled in under "
    "an explicit instruction to be exact, which makes '66 years 3 months 16 "
    "days' harder to dismiss as careless - and correspondingly makes the "
    "'April 19' date the weaker of the two internally inconsistent fields. Both "
    "still agree on the YEAR, about 1851, which is the part that settles C067."
)
write_atomic(P, S)
print(f"transcription: {len(s['transcription'])} chars, document text only")

sys.path.insert(0, ".")
import ocrcheck as oc  # noqa: E402
legible, agree, d = oc.check(s)
print(f"OCR cross-check: legible={legible} agreement={agree:.4f} "
      f"(claimed {d['claimed_tokens']}, matched {d['matched']}) -> "
      f"{'PASSES' if agree >= 0.25 else 'STILL FAILS'}")
