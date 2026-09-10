# -*- coding: utf-8 -*-
"""10 Sep 2026 - RT0021 and RT0023 registered; slots 56 and 57 resolved on evidence.

  376  INDIANA STANDARD CERTIFICATE OF DEATH no. 16925 - ELMER LA FAYETTE KILGORE of
       R.R. #1 Alexandria, Madison County, died 26 May 1937 aged 54 years 6 months.
       Born WINDFALL, IND.  Father [G/H]ILBERT KILGORE born Indiana; mother's full
       maiden name MARY MISER born Indiana; wife LAURA KILGORE; occupation Farmer;
       informant IMOGENE FLEEN[E/O]R of Alexandria.        route RT0021, 9 Sep 20:42:47
  377  1900 U.S. census, Pipe Creek Twp, Madison Co., Indiana, E.D. 106, sheet 13,
       dwelling 80, family 311 - LEER, CHARLES M. Head (m. 10 yrs); Mary J. Wife
       (b. Aug 1851, 4 children born, 2 living); Edward and Sumner Leer, Sons;
       KILGORE, JOSEPH and ELMER, STEP-SONS; Leer, David M., Father.
                                                            route RT0023, 9 Sep 23:51:56

WHAT THE TWO DOCUMENTS TOGETHER SETTLE, and it is the question sections 12, 14 and 18 of
NEXT_SESSION.md handed to Derek to decide: the chart carried ahn 56 as CHARLES KILGORE and
ahn 57 as MARY J. LEER, both sourced to nothing but the Slevin Tipton marriage index of
9 Sept 1889 (images 140/141), whose entry reads LEER, Charles M. x KILGORE, Mary J. - which
the record had been calling a transposition.  IT IS NOT A TRANSPOSITION.  In 1900 Charles M.
Leer and Mary J. Leer have been married ten years and her two KILGORE sons live with them as
his STEP-SONS.  So Mary J. was a Kilgore WIDOW who married Charles M. LEER in 1889; Charles
Leer is her second husband and is nobody's ancestor; and Elmer's own father is the Kilgore
named on his death certificate.  Derek's word of 7 Sep - that the direct line is KILGORE -
stands and is confirmed by both documents; what fails is the person the chart put at ahn 56.

TWO TARGETS ON 376 ARE NOT REGISTERED AS READINGS, and the reason is a harness defect, not a
bad read: Claude Code injects the last five commit messages into every subagent's start-up
context, and commit bcb9e9e contains "RT0021 (Elmer La Fayette Kilgore, d. 26 May 1937
Alexandria)".  Six readers disclosed it unprompted.  rt21-fullname and rt21-deathdate had
their whole answer in front of the reader; those four runs are quarantined in
out/_tmp/abandoned_rt21_leak and never entered the ledger.  Three further targets had ONE
token of their answer in that sentence ("Kilgore", "Alexandria"); the leak is declared on
each of those readings and the deciding element of each was not leaked.
"""
import hashlib
import json
import os
import shutil
import sys

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None
import look
import crop

M376 = ("media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_"
        "Alexandria_Madison.jpg")
M377 = ("media/377_1900_census_Pipe_Creek_Madison_IN_ED106_sheet13_Leer_household_"
        "Kilgore_stepsons.jpg")

SRCFILE = {M376: r"scratch\rt21\elmer_dc1937.jpg",
           M377: r"scratch\rt23\cen1900_pipecreek_leer.jpg"}
CAPTURED = {M376: "2026-09-09T23:37:00", M377: "2026-09-09T23:57:30"}
ROUTE = {M376: "RT0021", M377: "RT0023"}

LEAK = ("CONTEXT LEAK DECLARED: the Claude Code harness injects the repository's last five "
        "commit messages into every subagent's start-up context, and commit bcb9e9e names "
        "%s. Readers disclosed this unprompted. %s")

# reading_id -> (media, native [x,y,w,h], text_read, note, [engine target ids])
READINGS = {
 "RT21-376-father-name": (M376, [580, 1488, 840, 96], "[G/H]ilbert Kilgore",
   "DISPUTED ON THE CAPITAL, and the dispute is recorded rather than decided. cowork-opus "
   "read 'Gilbert Kilgore' and named the initial capital as its own least secure letter "
   "('the ink is heavy where the top arc closes'); cowork-fable read 'Hilbert Kilgore' from "
   "a two-staff capital with a below-baseline hook. Both read the body '-ilbert' identically "
   "and both read the surname body '-ilgore' identically; both controls sets passed. "
   "Ancestry's own index of this certificate gives GILBERT. Carried bracketed; neither form "
   "adopted from the ink. " + LEAK % ("the surname", "The given name, which is the disputed "
   "element, was not in that sentence."), ["rt21-father-name"]),
 "RT21-376-mother-maiden": (M376, [640, 1626, 780, 90], "Mary Miser",
   "Both strong readers, controls passed, exact agreement, each arguing every letter "
   "independently; cowork-opus re-read the s and the y at 9x and gave high confidence, and "
   "said outright that it had not matched the surname against any index and that a longer "
   "form such as Misener or Meiser is simply not on the paper. Neither token was in the "
   "readers' injected context. Ancestry's index agrees: Mary Miser.", ["rt21-mother-maiden"]),
 "RT21-376-birthplace": (M376, [660, 1420, 780, 84], "Windfall, Ind.",
   "Both strong readers, controls passed, exact agreement including the comma and the "
   "abbreviation point, each resolving the f by its loops both above AND below the baseline "
   "and each saying so before considering any place name. WINDFALL IS IN TIPTON COUNTY, "
   "INDIANA - the county his son Fred's 1908 birth certificate (image 360) gives as Elmer's "
   "birthplace, read at another sitting from another document by another clerk. Neither "
   "token was in the readers' injected context.", ["rt21-birthplace"]),
 "RT21-376-spouse": (M376, [600, 950, 805, 112], "Laura Kilgore",
   "Both strong readers, controls passed, agreed; both named the surname's capital (K "
   "against H) as the one soft glyph and both resolved it on the below-baseline leg. THIS IS "
   "NOT HAZEL M. WALKER (ahn 29), who died in 1920: Laura is a second wife, which is what "
   "the certificate's 'Married' means in 1937. " + LEAK % ("the surname", "'Laura' was not."),
   ["rt21-spouse"]),
 "RT21-376-informant": (M376, [595, 1776, 905, 96], "Imogene Fleen[e/o]r",
   "Both strong readers, controls passed. cowork-opus 'Imogene Fleen[e]r', cowork-fable "
   "'Imogene Fleenor'; the sixth letter of the surname is an ink-filled bowl neither could "
   "separate between e and o, and both said so rather than choose. THE ORCHESTRATOR HAD READ "
   "THIS LINE 'Imogene Freeman' at overview scale and was wrong; the blind readers corrected "
   "it. Neither token was in the readers' injected context. Imogene is the daughter aged 5 "
   "in Elmer's own 1910 household (image 361), so the informant on this certificate is his "
   "own child - which is what ties the certificate to this Elmer and not to another.",
   ["rt21-informant"]),
 "RT21-376-age": (M376, [376, 1085, 1044, 105], "AGE 54 Years | 6 Months | 0 Days",
   "Both strong readers, controls passed, agreed on the row; both offered 6 as the "
   "alternative for the Days figure and cowork-opus offered 8 as the alternative for the "
   "first digit of the Years figure. 54 years and 6 months before 26 May 1937 puts his birth "
   "at about 26 November 1882 - which the 1900 census (image 377) states outright as "
   "Nov 1882, a different clerk on an independent record thirty-seven years earlier.",
   ["rt21-age"]),
 "RT21-376-burial": (M376, [335, 1898, 1165, 94],
   "alexandria ; [unresolved] View Cemetery ; Date May 29 19[37]",
   "Both strong readers, controls passed, agreed - AND BOTH REFUSED THE CEMETERY'S FIRST "
   "WORD. Its ascender zone lies under the printed label 'PLACE OF BURIAL OR REMOVAL' and "
   "neither would separate ink from type: cowork-fable pushed the crop to 8x and reported "
   "that the limit is the near-bi-level scan and not magnification, and cowork-opus said "
   "outright that several familiar cemetery names would fit and it would not choose. The "
   "word is left unresolved on this image. Find a Grave has this family at Park View "
   "Cemetery, Alexandria (memorials 96796430, 184319066) - a LEAD, not a reading. "
   + LEAK % ("the town", "The date and the cemetery name were not."), ["rt21-burial"]),
 "RT23-377-line67-head": (M377, [440, 1763, 1140, 57],
   "Leer, Charles M | Head | W | M | Oct | 1848 | 51 | M | 10",
   "Line 67, the head of family 311. Read blind by both strong readers, controls passed. "
   "The surname is WRITTEN OUT on this line (it is the ditto that the two lines below carry). "
   "'M 10' is the marital column and the number of years of the present marriage: married "
   "about 1890, which the Tipton index of 9 Sept 1889 (images 140/141) matches.",
   ["rt23-line67-head"]),
 "RT23-377-line68-wife": (M377, [440, 1816, 1140, 56],
   "[ditto rule for the surname], Mary J. | Wife | W | F | Aug | 185[1/7] | 48 | M | 10 | 4",
   "Line 68. Both strong readers, controls passed, agreed; both reported that the surname "
   "position is a DITTO RULE and neither would supply a surname from anywhere. cowork-fable "
   "bracketed the final digit of the birth year (the stroke leans 7, the age 48 against a "
   "1 June 1900 census day requires 1) and cowork-opus read 1851 outright; 1851 is carried "
   "with the alternative shown. The last figure is the 'mother of how many children' column: "
   "FOUR children born. Its neighbour (how many living) is past the right edge of the crop "
   "and is not claimed here; Ancestry's index of this sheet gives 2.",
   ["rt23-line68-wife"]),
 "RT23-377-line71-joseph": (M377, [440, 1966, 1140, 56],
   "Kil[g/c]ore Joseph | Step-son | W | M | June | 18[9/7]8 | 21 | S",
   "Line 71. Both strong readers, controls passed. The surname is written out here (it is "
   "the line that establishes the ditto for line 72). cowork-fable bracketed the fourth "
   "letter and the third digit and declined to promote either on context - the age 21 "
   "against a June birth and a 1 June 1900 census day requires 1878, and it said so. A "
   "SECOND KILGORE STEP-SON: Elmer is not an only child of that first marriage.",
   ["rt23-line71-joseph"]),
 "RT23-377-line72-elmer": (M377, [440, 2018, 1140, 55],
   "[ditto rule for the surname] Elmer | Step-son | W | M | Nov. | 1882 | 17 | S",
   "Line 72, and the line the whole finding turns on. Both strong readers, controls passed, "
   "both at high confidence, both reporting that the surname position is a ditto rule and "
   "both declining to write a surname into it. STEP-SON of the head: the printed column is "
   "'Relationship of this person to the head of the family', so the schedule states FOR "
   "ELMER HIMSELF that the head of this house is not his father. " + LEAK %
   ("this person's given name", "'Step-son', 'Nov. 1882' and the whole of the rest of the "
    "line were not in that sentence, and both readers argued the given name stroke by "
    "stroke against the controls and flagged the exposure themselves."),
   ["rt23-line72-elmer"]),
}


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def add_media(mid):
    name = mid.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE[mid])
    dst = os.path.join(WS, "snap", "main", "media", name)
    assert os.path.exists(src), src
    shutil.copyfile(src, dst)
    assert sha16(src) == sha16(dst), "copy differs from the capture the readers saw"
    im = Image.open(dst)
    t = im.copy()
    t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"),
           quality=82)
    return sha16(dst), im.size
