"""Record each load-bearing reading with the coordinates of its own evidence.

Rule 22: the claim carries the crop box, so anyone can run
`python crop.py --check <id>` and rebuild the exact pixels. Every reading here
is handwritten and therefore names the engine targets whose blind, controlled,
two-family runs read it (check Q).
"""
import sys

sys.path.insert(0, ".")
import crop

P304 = "media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P305 = "media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"
P306 = ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
        "_p306_heirs_signature_probate.jpg")

SIZES = {P304: (2152, 3421), P305: (2100, 3421), P306: (2170, 3448)}


def frac(image, x, y, w, h):
    W, H = SIZES[image]
    return [x / W, y / H, (x + w) / W, (y + h) / H]


READINGS = [
    dict(
        reading_id="HH1810-p306-threechildren",
        image=P306, box=frac(P306, 300, 370, 1800, 640), scale=2,
        text=("Item it is my will and Desire. that neither of my three children by my "
              "first wife (to wit) William Hunter Charles Hunter and peggey Bartlet - "
              "shall not have any part of my present small Estate - my Reason for it is "
              "that I have Give Each of them more than my preasent small Estate amount "
              "to which I have willed to my two sons by my present wife Nathan and Henry"),
        hand="handwritten",
        engine_targets=["hh1810-p306-firstwife-children"],
        note=("THE DECISIVE CLAUSE OF THE WILL for ahn 64. The testator states the "
              "COUNT IN WORDS ('three children'), follows it with '(to wit)', and then "
              "names exactly three - so the enumeration checks itself and cannot turn "
              "on a misread digit, which is the weakness of the typescript abstract "
              "(images 130 and 131) that stood in for this will until today. Both "
              "required reader families read this band blind with a same-hand "
              "single-word control ('Roberts', from the witness list lower on the same "
              "page); both controls passed and the two families returned word-for-word "
              "identical text, differing only in dash glyph. NO THOMAS is named."),
    ),
    dict(
        reading_id="HH1810-p306-executor-is-a-friend",
        image=P306, box=frac(P306, 290, 1380, 1810, 800), scale=2,
        text=("and lastly I be[?] constitute and appoint my well beloved and trusty "
              "friend Samuel Hunter. my sole Executor of this my last will and "
              "Testament. in wittness whereof. I have hereunt[?] set my hand and seal "
              "this fifteenth Day of october in the year of our lord one thousand "
              "Eight hundred and ten."),
        hand="handwritten",
        engine_targets=["hh1810-p306-executor"],
        note=("LOAD-BEARING FOR A SEPARATE LINE OF WORK: the will calls Samuel Hunter "
              "a FRIEND, not a son, brother or kinsman. The project holds four images "
              "of a Samuel Hunter estate (364 to 367) worked as a possible Hunter "
              "kinsman of ahn 64; this will gives no kin relationship between the two "
              "men, and that absence is the will's own wording rather than a silence. "
              "Both families passed a control cut from a DIFFERENT page (page 304) so "
              "the control could not sit inside the target band. Both hedge the word "
              "before 'constitute'; nothing turns on it."),
    ),
    dict(
        reading_id="HH1810-p306-signature-by-mark",
        image=P306, box=frac(P306, 290, 2140, 1810, 1250), scale=2,
        text=("wittnesses present / Jacob Hunter / Phillip Roberts / Cle[?] [GIVEN NAME "
              "UNRESOLVED] his + mark Hutcheson / Henry his + mark Hunter / Jessamine "
              "county sct January court 1811 / The within last will and testament of "
              "Henry Hunter deceased was this day produced in court proven by two of "
              "the subscribeing witnesses thereto and ordered to be recorded. / Test "
              "Samuel H. Woodson"),
        hand="handwritten",
        engine_targets=["hh1810-p306-signature-probate"],
        note=("THE TESTATOR SIGNED BY MARK - both families read 'Henry [his X mark] "
              "Hunter' - so Henry Hunter could not write, which is a fact about the man "
              "and not about the clerk. Two of the three witnesses signed in their own "
              "hand; the third, surnamed Hutcheson, also made a mark. THE THIRD "
              "WITNESS'S GIVEN NAME DOES NOT RESOLVE and is not supplied: cowork-opus "
              "read 'Cleaim[?]', cowork-fable read 'Clea[?]n', and the 20th-century "
              "abstract compiler typed 'Clem?' with his own question mark. The probate "
              "clause mentions NO CODICIL."),
    ),
    dict(
        reading_id="HH1810-p305-two-sons-nathan-henry",
        image=P305, box=frac(P305, 120, 1740, 1940, 1660), scale=2,
        text=("untill my two sons nathan Hunter Henry Hunte[r] shall come of age and "
              "when they become of age; it is my will & desire that the mony so Loand "
              "out and the Interest shall be collected and Equally divided between my "
              "two sons nathan Hunter & Henry Hunter"),
        hand="handwritten",
        engine_targets=["hh1810-p305-lower"],
        note=("The only two children named anywhere on page 305, and they are named "
              "four times over in this band alone. Letters in [] at a line end are cut "
              "by the FORE-EDGE OF THE LEAF, not by the capture: this is a right-hand "
              "page and several lines run into the edge of the paper. Each such word is "
              "fixed by its own repetition elsewhere in the same sentence."),
    ),
    dict(
        reading_id="HH1810-p304-testator-named",
        image=P304, box=frac(P304, 300, 2200, 1780, 1190), scale=2,
        text=("In the name of God aman I Henry Hunter of Jessamine county and state of "
              "Kentucky - being weak in boddy but of perfect mind and memory - thanks be "
              "given to God - there fore knowing that that it is appointed for all men "
              "once to Die - Do make and ordain this my last will and Testament."),
        hand="handwritten",
        engine_targets=["hh1810-p304-will-opening"],
        note=("Establishes the testator, his county and his state in his own will's "
              "first clause. Both families read 'aman' for 'amen'; the record follows "
              "the readers rather than the expected spelling. This band's padding also "
              "caught the tail of the PRECEDING will's probate on the same page "
              "('Test Leslie Z Combs D C'), which belongs to Martin Dickinson and is "
              "not part of this document."),
    ),
]

for r in READINGS:
    out = crop.record(r["image"], r["box"], r["scale"], r["text"],
                      r["reading_id"], note=r["note"], hand=r["hand"],
                      engine_targets=r["engine_targets"])
    print(f"recorded {out['reading_id']:36s} box={[round(v,4) for v in out['box_fractional']]}")
