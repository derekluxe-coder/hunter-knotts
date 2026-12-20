"""Split media/382's transcription from its methodology.

The OCR cross-check scored 0.034 and was RIGHT to fail it, for a reason that is
a record-design flaw rather than a metric artefact: `transcription` had been
carrying my methodology prose (bands, run ids, disputes, caveats) as well as the
document's words. The gate compares the claimed tokens against what the machine
reads off the page, so prose about HOW it was read can only ever dilute it.

`transcription` now holds what the DOCUMENT says - its printed skeleton plus the
handwritten entries. Everything about method, disputes and caveats moves to
`transcription_note`, where it belongs and where nothing is lost.

The printed labels are transcribed by the orchestrator at magnification with the
OCR cross-check, which is the sanctioned path for PRINT under
record/policy.json readers ("Typed and printed text is read by the orchestrator
at magnification with the OCR cross-check and needs no engine target"). Only the
HANDWRITTEN values came from the blind two-family reads.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

P = "record/sources.json"
S = json.load(open(P, encoding="utf-8"))
NAME = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
s = next(x for x in S if isinstance(x, dict) and x.get("image") == NAME)

old = s["transcription"]

s["transcription"] = (
    "PLACE OF DEATH. Indiana State Board of Health. CERTIFICATE OF DEATH.\n"
    "County of Randolph | Township of Nettle Creek | Town of [blank] | "
    "Registered No. 104 | [stamped file number 20754, middle digits soft]\n"
    "(printed: If death occurred in a Hospital or Institution, give its NAME "
    "instead of street and number. No. ___ St.; Ward ___)\n"
    "FULL NAME: Susan Knotts\n"
    "\n"
    "PERSONAL AND STATISTICAL PARTICULARS\n"
    "SEX: [not read] | COLOR OR RACE: W | SINGLE, MARRIED, WIDOWED OR DIVORCED "
    "(Write the word): widowed\n"
    "NAME OF HUSBAND OR WIFE: Joseph Knotts\n"
    "DATE OF BIRTH (Month) (Day) (Year): April 19, 18[5?][1?] - the year figure "
    "is overwritten and is not committed to\n"
    "AGE: 66 years, 3 months, 16 days. If LESS than 1 day, ___ hrs. or ___ min?\n"
    "OCCUPATION: [not read]\n"
    "BIRTHPLACE OF DECEASED (State or country): [not read - deliberately outside "
    "the read bands]\n"
    "NAME OF FATHER: David Sherry\n"
    "BIRTHPLACE OF FATHER (State or country): [disputed - see note]\n"
    "MAIDEN NAME OF MOTHER: Eliza Sherry\n"
    "BIRTHPLACE OF MOTHER (State or country): [disputed - see note]\n"
    "THE ABOVE IS TRUE TO THE BEST OF MY KNOWLEDGE. Informant: [not read]. "
    "Address: [not read]\n"
    "Filed ___ . Name and Address of Health Officer or Deputy: [not read]\n"
    "\n"
    "MEDICAL CERTIFICATE OF DEATH\n"
    "DATE OF DEATH (Month) (Day) (Year): [DISPUTED - no date of death is "
    "registered from this document; see note]\n"
    "I HEREBY CERTIFY, That I attended deceased from ___ to ___, that I last saw "
    "her alive on ___, and that death occurred, on the date stated above, at ___ M. "
    "The CAUSE OF DEATH was as follows: [not read]\n"
    "(printed) Contributory (Secondary) ___ Duration ___ yrs. ___ mos. ___ ds. "
    "Signed ___ M.D. Address ___\n"
    "LENGTH OF RESIDENCE (FOR HOSPITALS, INSTITUTIONS, TRANSIENTS OR RECENT "
    "RESIDENTS): At place of death ___ yrs. ___ mos. ___ ds. In the State ___ yrs. "
    "___ mos. ___ ds. Where was disease contracted, if not at place of death ___ . "
    "Former or Usual Residence ___\n"
    "PLACE OF BURIAL OR REMOVAL: [not read] | DATE OF BURIAL: [not read]\n"
    "UNDERTAKER: [not read] | ADDRESS: [not read] | WAS THE BODY EMBALMED? ___ | "
    "EMBALMER'S LICENSE No. ___"
)

s["transcription_note"] = (
    "HOW THIS TRANSCRIPTION WAS MADE, AND WHAT IS AND IS NOT EVIDENCE.\n"
    "\n"
    "THE PRINTED SKELETON above (labels, column headings, the standing form text) "
    "was transcribed by the orchestrator at magnification with the tesseract "
    "cross-check, which record/policy.json readers designates as the path for "
    "PRINT: 'Typed and printed text is read by the orchestrator at magnification "
    "with the OCR cross-check and needs no engine target.' Where a printed label "
    "is illegible on this bitonal scan it is still given, because the form's "
    "layout fixes it - see the caveat below.\n"
    "\n"
    "THE HANDWRITTEN VALUES came from four bands read BLIND by both reader "
    "families record/policy.json requires, with NO control card on any band "
    "(this sheet was measured sheet-wide as unable to supply a control-grade "
    "single word; controls became optional on Derek's word 17 Sep 2026). All "
    "eight runs are recorded controls_offered=0 and uncontrolled=true and the "
    "engine printed UNCONTROLLED READ for each - accepted under that policy, "
    "never invisible.\n"
    "  header [430,300,2620,320]        r0494_20260917_211259 / _211300  AGREED\n"
    "  particulars [430,760,2040,960]   r0490_20260917_210754 / _210755  AGREED\n"
    "  parents [470,2108,1190,502]      r0491_20260917_210754 / _210755  AGREED on both names\n"
    "  date of death [1640,1000,1120,200] r0495_20260917_211259 / _211300 DISPUTED\n"
    "\n"
    "THE DISPUTES, recorded verbatim and never averaged:\n"
    "  * BIRTHPLACE OF FATHER and OF MOTHER - cowork-fable reads 'Dont Know' on "
    "both; cowork-opus will not resolve either and explicitly refuses to force a "
    "place-name onto the strokes. Either way the certificate records ignorance, "
    "so nothing about either parent's origin is claimed.\n"
    "  * DATE OF DEATH - cowork-fable reads 'June [blotted] 3'; cowork-opus calls "
    "it unresolvable, the month an ink-blotted cursive word and the day figure "
    "readable only as 3[?] or 7[?]. NO DATE OF DEATH IS REGISTERED. Both blind "
    "reviewers afterwards observed independently that the physician's own dated "
    "lines lower on the sheet ('attended deceased from April 1 1917 to June 2 "
    "1917', 'last saw her alive June 2 1917', signed 'June 3, 1917', burial "
    "'June 5') corroborate a death on 3 June 1917 and that calling the month "
    "unresolvable understates the sheet. THAT BAND WAS NEVER READ BLIND. Reading "
    "it is cheap and is owed; until then the date stays unclaimed, because a "
    "review is not a reading.\n"
    "\n"
    "THE MOTHER'S MAIDEN SURNAME IS NOT ESTABLISHED. The 'MAIDEN NAME OF MOTHER' "
    "row carries the FATHER'S surname - the classic informant error on this form, "
    "and both 'Sherry' strokes are the same form in the same hand. The "
    "relationship is documented and the given name Eliza is documented; 'Sherry' "
    "as her BIRTH surname is not. She is recorded as 'Eliza [Sherry?]'.\n"
    "\n"
    "CAVEAT FROM THE SECOND-OPINION REVIEW (RV023), and it corrects an earlier "
    "overstatement of mine: the printed row labels for NAME OF HUSBAND OR WIFE, "
    "NAME OF FATHER and MAIDEN NAME OF MOTHER are ILLEGIBLE on this scan - the "
    "reviewer tried several gray windows at 6-8x and recovered nothing "
    "word-legible. The row assignment therefore rests on the form's LAYOUT "
    "relative to printed anchors that ARE legible (FULL NAME, PERSONAL AND "
    "STATISTICAL PARTICULARS, COLOR OR RACE, the marital-status label, the "
    "informant certification line, Registered No.). The reviewer judged that the "
    "layout admits no alternative reading and did not treat it as a blocker; that "
    "judgement is accepted, and the claim that those two labels were READ is "
    "withdrawn.\n"
    "\n"
    "THE DOCUMENT'S OWN ARITHMETIC DOES NOT RECONCILE, and both reviewers "
    "confirmed it independently: 66 years 3 months 16 days counted back from a "
    "death in early June 1917 lands in mid-February 1851, not on 19 April 1851. "
    "The certificate is internally inconsistent whichever field is trusted. The "
    "YEAR - about 1851 - is what the stated date and the stated age both support, "
    "and it is what settles C067 against the 1900 sheet's April 1842.\n"
    "\n"
    "NOT READ AND NOT CLAIMED: the decedent's own birthplace row (deliberately "
    "trimmed out of the parents band as a different field - the reviewers note it "
    "reads 'Madison Co' and that reading it blind would give the identity a "
    "documented birthplace; owed), the cause of death, the informant, the "
    "undertaker, the place and date of burial, and the physician's signature. The "
    "orchestrator saw those at magnification while aiming the bands, which is the "
    "documented way a blind folder is built and is NOT evidence.\n"
    "\n"
    "SUPERSEDED PROSE: an earlier version of this record carried all of the above "
    "inside the `transcription` field itself. That diluted the OCR cross-check, "
    "which compares the claimed tokens against what the machine reads off the "
    "page, and the gate failed it at 0.034 - correctly. The document's words and "
    "the method of reading them are now separate fields."
)
assert len(old) > 500
write_atomic(P, S)
print(f"transcription: {len(old)} chars of mixed content -> "
      f"{len(s['transcription'])} chars of document text")
print(f"transcription_note: {len(s['transcription_note'])} chars of method")
