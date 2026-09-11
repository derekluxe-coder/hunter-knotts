# -*- coding: utf-8 -*-
"""10 Sep 2026 - RT0029 registered.

  379  RUSH COUNTY, INDIANA MARRIAGE RECORD, licence issued 25 September 1871 by
       Benjamin F. Tingley, Clerk of the Rush Circuit Court, joining JOSEPH KNOTTS and
       SUSANNAH SHERRY, with the minister's return of the solemnisation filed 30
       September 1871.                                     route RT0029, 10 Sep 20:10:13

WHY THIS RECORD. ahn 49, Susanna Knott(s), has stood on the chart with NO event of her
own, no dates, no confidence value and no maiden name - one of the 31 undocumented chart
persons. Section 20 named her husband's Rush County years as the place to look and named
"the marriage record c. 1872" as the route. It exists, it is imaged, and it gives her a
surname the record has never had: SHERRY.

WHAT IT DOES NOT DO, said plainly: an 1871 Indiana county marriage record does not name
the parents of either party - that begins in 1882 - so this does NOT fill slots 96/97 or
98/99, and no such claim is made from it. Its value is that it puts ahn 49 on a primary
document for the first time and makes slots 98/99 searchable at all.

THE IDENTIFICATION IS NOT CLAIMED AS CERTAIN. Same name is not same person. The events
below are PROBABLE, and the reason is written on them: the Rush County residence that
links this couple to ours rests on an index lookup that is not a registered source. The
1880 Union Township household - Joseph Knotts, wife Sue, and the children Pearl, Lela F.,
Flora and Cora who reappear with them in Madison County - is the document that would make
it CONFIRMED, and it is named as the next route rather than assumed here.

CONTEXT LEAK, DECLARED (section 19's rule). Commit f358fef carries "Joseph Knotts was in
Rush County before ...", so the GROOM's name and the county were in every subagent's
injected context. No blind target asked for the groom's name; it is the orchestrator's
read plus FamilySearch's own OCR, and is marked as such. The bride's surname, the dates
and the officiant were checked token by token against the whole five-commit window and
appear nowhere in it, so those reads are blind in fact and not only in form. Every reader
was asked to disclose contamination and all of them did so unprompted.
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
import crop
import look

M379 = "media/379_1871_Rush_County_Indiana_marriage_record_Knotts_Sherry.jpg"
M351 = "media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
M352 = "media/352_Vannatter_Lelia_Knotts_1900_Indiana_death_certificate_Delaware_Co.jpg"
SRCFILE = r"scratch\rt26\rush_marriage_1871.jpg"
CAPTURED = "2026-09-10T20:13:25"
W, H = 4908, 4119

# reading_id -> (native [x,y,w,h], text, note, [engine target ids])
READINGS = {
 "RT29-379-index-bride": ([2540, 2404, 570, 104], "Susannah Sherry",
   "THE MARGIN INDEX LINE, the bride's name as the clerk entered it in the book's own "
   "index. Read BLIND by cowork-opus AND cowork-fable, three same-hand single-word "
   "controls each (empowered, authorized, marriage), all controls passed. Both read "
   "Susannah Sherry. cowork-opus traced the terminal descender row by row below the "
   "baseline and showed its two limbs CONVERGE and merge into a single run before leaving "
   "the crop - a closed y-loop, not the two separate strokes of a terminal double-s, which "
   "was the reading it was testing against. cowork-fable named 'Sherrey' as a live "
   "alternative if the letter before the descender is an e rather than part of a flourished "
   "y, and declined to decide it on the ink; that alternative is carried and not smoothed "
   "away. BOTH readers flagged that the interior minims of the GIVEN name (Susannah / "
   "Susanah / Susanna) are not separable in this hand and refused to claim them.",
   ["m1871-index-second-name"]),
 "RT29-379-return-bride": ([2565, 3492, 615, 112], "and Susannah Sherry",
   "THE MINISTER'S RETURN, a second and independent instance of the bride's name in the "
   "same entry, in the clerk's hand. Read BLIND by cowork-opus AND cowork-fable, three "
   "same-hand single-word controls each, all passed; both read 'and Susannah Sherry'. "
   "cowork-opus measured the surname's ascender loop at 60 px against the known h-loop of "
   "Susannah at 57 px and the first-name capital's plain stem at 25 px, and on that "
   "measurement - not on impression - reported an ascender letter standing between the "
   "capital and the body, i.e. Sh- and not a bare capital. It ALSO named the one stroke it "
   "would not resolve: whether the middle is 'rr' or 'nr', which it said differs by a "
   "single baseline contact this scan does not deliver. cowork-fable compared the doubled "
   "letter at 8x against this writer's own s in Susannah (tall pointed loop, closed bowl, "
   "twice the height) and excluded a doubled s on that comparison. The surname is recorded "
   "as Sherry with those two reservations named on it.",
   ["m1871-return-second-name"]),
 "RT29-379-return-date": ([3270, 3496, 1150, 88], None,
   None, ["m1871-return-date"]),
 "RT29-379-officiant": ([3680, 3594, 590, 100], None,
   None, ["m1871-officiant"]),
}


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def add_media():
    name = M379.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE)
    dst = os.path.join(WS, "snap", "main", "media", name)
    shutil.copyfile(src, dst)
    assert sha16(src) == sha16(dst)
    im = Image.open(dst)
    t = im.copy()
    t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"),
           quality=82)
    return sha16(dst), im.size
