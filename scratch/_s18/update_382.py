"""Record on media/382 what was certified, what was disputed, and what is not claimed."""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

P = "record/sources.json"
S = json.load(open(P, encoding="utf-8"))
NAME = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
s = next(x for x in S if isinstance(x, dict) and x.get("image") == NAME)

s["hand"] = "mixed"
s["transcription"] = (
    "READ BLIND BY BOTH REQUIRED READER FAMILIES, 17 Sep 2026, in four bands, "
    "with NO control card on any of them (this sheet was measured sheet-wide as "
    "unable to supply one; controls became optional the same day and every run "
    "is recorded uncontrolled=true). Where the two families differ, BOTH "
    "readings are given and neither is averaged.\n"
    "\n"
    "HEADER [430,300,2620,320] - runs r0494_20260917_211259 / _211300, AGREED:\n"
    "  County of Randolph | Township of Nettle Creek | Town of [blank] |\n"
    "  Registered No. 104 | stamped number 20754 (middle digits doubtful)\n"
    "\n"
    "PERSONAL AND STATISTICAL PARTICULARS [430,760,2040,960] - runs "
    "r0490_20260917_210754 / _210755, AGREED:\n"
    "  FULL NAME .................. Susan Knotts\n"
    "  COLOR OR RACE .............. W\n"
    "  SINGLE/MARRIED/WIDOWED ..... Widowed\n"
    "  NAME OF HUSBAND OR WIFE .... Joseph Knotts\n"
    "  DATE OF BIRTH .............. April 19, year OVERWRITTEN - fable reads\n"
    "                               '18[5?][1?]' and declines to commit; opus\n"
    "                               reports the figure as written over\n"
    "  AGE ........................ 66 years 3 months 16 days\n"
    "  (surname: both families note a tt/ll and final-letter ambiguity in the\n"
    "   Knotts flourish and both read Knotts)\n"
    "\n"
    "PARENTS [470,2108,1190,502] - runs r0491_20260917_210754 / _210755:\n"
    "  NAME OF FATHER ............. David Sherry            <-- AGREED\n"
    "  BIRTHPLACE OF FATHER ....... DISPUTED: fable 'Dont Know';\n"
    "                               opus unresolved and refuses to force a place\n"
    "  MAIDEN NAME OF MOTHER ...... Eliza Sherry            <-- AGREED\n"
    "  BIRTHPLACE OF MOTHER ....... DISPUTED: as above\n"
    "\n"
    "DATE OF DEATH [1640,1000,1120,200] - runs r0495_20260917_211259 / _211300, "
    "DISPUTED AND THEREFORE NOT CLAIMED:\n"
    "  fable reads 'June [blotted] 3'; opus calls it unresolvable - the month is "
    "an ink-blotted cursive word and the day figure is readable only as 3[?] or "
    "7[?]. NO DATE OF DEATH IS REGISTERED FROM THIS DOCUMENT.\n"
    "\n"
    "NOT READ AND NOT CLAIMED: the decedent's own birthplace line (trimmed out "
    "of the parents band deliberately, as a different field), the cause of "
    "death, the informant, the undertaker, the place and date of burial, and the "
    "physician's signature. The orchestrator saw those at magnification while "
    "aiming the bands, which is the documented way a blind folder is built and "
    "is NOT evidence.\n"
    "\n"
    "THE MOTHER'S MAIDEN SURNAME IS NOT ESTABLISHED. The 'MAIDEN NAME OF MOTHER' "
    "field carries the FATHER'S surname, which is the classic informant error on "
    "this form. The relationship is documented and the given name Eliza is "
    "documented; 'Sherry' as her BIRTH surname is not. She is recorded as "
    "'Eliza [Sherry?]'.\n"
    "\n"
    "THE DOCUMENT'S OWN ARITHMETIC DOES NOT RECONCILE: 19 April 1851 to a death "
    "in early June 1917 is 66 years 1 month, not the 66 years 3 months 16 days "
    "written. The YEAR - about 1851 - is what the stated date and the stated age "
    "both support, and it is what settles C067 against the 1900 sheet's "
    "April 1842."
)
s["verified_against_image"] = (
    "Six passing blind runs across four bands, both required reader families on "
    "every band, 17 Sep 2026: identity r0490_20260917_210754 (cowork-opus) + "
    "r0490_20260917_210755 (cowork-fable); parents r0491_20260917_210754 + "
    "r0491_20260917_210755; header r0494_20260917_211259 + r0494_20260917_211300; "
    "date of death r0495_20260917_211259 + r0495_20260917_211300. All eight runs "
    "recorded controls_offered=0 and uncontrolled=true, and the engine printed "
    "UNCONTROLLED READ for each - accepted under the 17 Sep policy, never "
    "invisible. The date-of-death band is the one the families disputed and "
    "nothing is registered from it."
)
s["transcription_omitted_reason"] = None
s["people"] = [
    {"id": "I0B32616EFD", "basis": "event"},
]
S = [x if x is not s else s for x in S]
write_atomic(P, S)
print("media/382 updated: transcription, verification and people recorded")
