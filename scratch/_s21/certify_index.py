#!/usr/bin/env python3
"""Certify the surname block on the five General Index pages, media/346-350.

WHY THIS WAS OWED. Every book-and-page target in the standing dig on this
surname was taken from one orchestrator read of these five pages on 6 Sep 2026.
All five carried transcription: null and no blind engine read of any kind, and
one of the cites taken from them is already known to be wrong. A dig aimed by an
uncertified read is a dig aimed by one pair of eyes.

HOW IT WAS DONE, 18 Sep 2026. Sixteen bands, each read blind and independently
by both reader families required by record/policy.json (cowork-opus and
cowork-fable), one vote each, thirty-two runs, every one recorded
uncontrolled=true. No control card was offered and the reason is specific rather
than convenient: a control's expected value must be known independently of
reading the page, and every word on these sheets is either the pre-printed
column heading - which is exactly the typography a clearance sweep wrongly
selects, the measured failure that made controls optional on 17 Sep - or a
typed entry whose value is the thing being certified.

TWO QUESTION SHAPES, neither naming the surname being certified:
  ROWS  - a band wide enough to carry the name column beside the book/page
          pairs. EVERY row was transcribed, not a chosen one.
  CHAIN - one book/page column pair, cut so it runs from a line carrying an
          explicit book letter down past the lines carrying ditto marks, with
          the reader told NOT to resolve a ditto. Resolving the ditto is the
          record's job; a reader that resolves it destroys the evidence, and
          resolving a ditto by eye is exactly how the wrong cite was written.

WHAT THE CROPS DO NOT COVER, said here so absence is never mistaken for
coverage: the bands were cut around this surname's entries and their ditto
chains. They are NOT a read of all five pages. The standing claim that no
person of this surname with the given name Thomas appears on these pages is
therefore still an ORCHESTRATOR read and is NOT certified by this work. The
right-hand leaf of each spread is covered only on media/349, where two of its
columns carry entries for this surname.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

MEDIA = os.path.join("deploy", "main", "media")
PAGE = {
    "346": "346_Jessamine_KY_General_Index_Wills_H_p1_frame038_Hunter_Henry.jpg",
    "347": "347_Jessamine_KY_General_Index_Wills_H_p2_frame039_Hunter_John_F.jpg",
    "348": "348_Jessamine_KY_General_Index_Wills_H_p3_frame040_Hunter_Jno_Saml.jpg",
    "349": "349_Jessamine_KY_General_Index_Wills_H_p4_frame041_Hunter_Nathl_Moses.jpg",
    "350": "350_Jessamine_KY_General_Index_Wills_H_p5_frame042_Hunter_JtoL.jpg",
}

METHOD = ("Read BLIND and independently by both reader families required by "
          "record/policy.json - cowork-opus and cowork-fable, one vote each - "
          "through tools/reader_isolation.py on 18 Sep 2026. NO CONTROL CARD "
          "WAS OFFERED and both runs are recorded uncontrolled=true; the engine "
          "printed UNCONTROLLED READ. The reason is specific: a control's "
          "expected value must be known independently of reading the page, and "
          "every word on this sheet is either a pre-printed column heading - the "
          "typography a clearance sweep wrongly selects - or a typed entry whose "
          "value is the thing being certified. The two answers were compared "
          "cell by cell by the orchestrator against both transcripts in full; "
          "tools/agree.py reports these multi-field bands as PARTIAL or DISAGREE "
          "on the whole answer string, which on a band of this shape means "
          "nothing about the cells and must not be read as a conflict.")

# reading_id -> (page, region, scale, text_read, note)
R = {}

R["GI349-rows-a"] = ("349", [680, 1230, 1560, 920], 1,
  "Ten rows, top to bottom, name then Wills / Appraisements / Sale Bills / "
  "Settlements of Ex'ors & Ad'rs as BOOK,PAGE (\" = ditto mark, - = empty): "
  "Hunter, Nath'l [-,- | \",380 | \",382 | I/H stacked]; "
  "Horine, Henry [-,- | \",417 | \",404 | \"]; "
  "Hunter, Mary E. [all empty]; "
  "Hunter, Henry's Children [all empty]; "
  "Harris, Rice [-,- | \",568 | film smear | I]; "
  "Horine, Easter [-,- | \",598 | H,599 | \"]; "
  "Hampton, Andrew [I/H,18/637 | I,74 | I,78 | \"]; "
  "Hoover, David S. [H,639 | \",191 | -,- | -]; "
  "Hunter, Athy [-,- | \",31 | \",37 | \"]; "
  "Hagar, Wm. [-,- | \",114 | \",192 | \"]",
  "BOTH FAMILIES GIVE THE SAME TEN NAMES IN THE SAME ORDER and the same cell "
  "contents. THE DITTO RESOLUTIONS THIS BAND SUPPORTS, each read off an "
  "explicit letter visible inside this same crop: Hunter, Athy's Appraisements "
  "and Sale Bills dittos both resolve to I, from Hampton, Andrew's explicit "
  "I,74 and I,78 two rows above. The film smear across Harris, Rice's Sale "
  "Bills cell is called damage, not typing, by both families. " + METHOD)

R["GI349-rows-b"] = ("349", [680, 2080, 1560, 980], 1,
  "Twelve rows, top to bottom: Hagar, Wm. / Hoover, Sam'l / Hunter, Moses / "
  "Hiter, Nathan / Hawkins, Thos. / Harris, Mary / Hill, Jas. D. / Haydon, "
  "Thos. C / Hunter, Mary / Haydon, David W. / Hunter, Jos. / Hughes, Jno. B. "
  "Cells for the rows of this surname: "
  "Hunter, Moses [Wills I,192/185 stacked | Appraisements \",205 | Sale Bills "
  "\",409/210 stacked | Settlements of Ex'ors K]; "
  "Hunter, Mary [Wills \",469; the rest empty]; "
  "Hunter, Jos. [-,- | Appraisements \",511 | Sale Bills \",510 | \"]",
  "BOTH FAMILIES GIVE THE SAME TWELVE NAMES IN THE SAME ORDER. " + METHOD)

R["GI349-right-a"] = ("349", [1930, 1230, 990, 920], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, ten ruled rows "
  "top to bottom, no name column in this crop (BOOK/PAGE, \" = ditto): "
  "(1) \"/382, I over H / 237 over 575, empty; "
  "(2) \"/404, \"/576, I/194-432; (3) empty; (4) empty; "
  "(5) empty, I/238, J/102; (6) H/599, \"/195-432, I/783; "
  "(7) I/78, \"/350, k over J / 435 over 239; (8) empty; "
  "(9) (cut)/37, \"/534, \"/236; (10) (cut)/192, \"/535, empty",
  "THIS IS THE BAND THAT CORRECTS THE RECORD'S OWN CITE, and the two "
  "transcripts agree cell for cell across all ten rows. Row 9 is the row of "
  "this surname carrying the given name Athy; its Settlements cell is a DITTO "
  "against page 236. Reading UP that same column from it: row 8 empty, row 7 "
  "holds a stacked pair read by BOTH families as lower-case k against 435 on "
  "the upper line and upper-case J against 239 on the lower line, row 6 I/783, "
  "row 5 J/102. THE LAST EXPLICIT LETTER TYPED ABOVE THE DITTO IS THEREFORE J, "
  "and I IS EXCLUDED - the record's caption for this page says [I] 236 and that "
  "is wrong. THE ALTERNATIVE THAT IS NOT EXCLUDED is lower-case k: if a ditto "
  "repeats the FIRST line of the cell above rather than the last line typed, "
  "the answer is k 236. Both families independently read that cell as k over J, "
  "so the ambiguity is in what a ditto means here, not in the ink. Nothing on "
  "this page states the convention. Row 7's letter being lower case where every "
  "other letter in the column is upper case is itself unexplained and is "
  "recorded rather than smoothed. "
  "The Settlements of Ex'ors ditto on row 9 resolves to I without ambiguity "
  "(row 8 empty, row 7 ditto, row 6 ditto, row 5 explicit I/238). " + METHOD)

R["GI349-right-b"] = ("349", [1930, 2080, 990, 980], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, thirteen ruled "
  "rows, no name column in this crop. The row of this surname carrying the "
  "given name Moses is row 3: Sale Bills page 409 over 210; Settlements of "
  "Ex'ors holds TWO stacked page entries, 538 and 77-145, with ONE explicit "
  "book letter K; Settlements L/102-223 over J/20-233.",
  "DISAGREEMENT, RECORDED VERBATIM AND NOT RESOLVED. The two families place "
  "the single explicit K on different lines of the Settlements of Ex'ors cell. "
  "cowork-opus: 'K77-145/538' - the K against the lower line 77-145, leaving "
  "the upper line 538 with an empty book cell. cowork-fable: 'K 538/77-145' - "
  "the K covering both stacked pages, 538 upper. CONSEQUENCE, stated because "
  "it is a live question and not a quibble: if opus is right, the page entry "
  "538 has NO book letter of its own and would have to be resolved from the "
  "ditto chain above it, which is a different book from K. The record's "
  "caption for this page carries only 'Settlements of Ex'ors K 77-145' and "
  "DROPS 538 entirely; 538 is a real page entry for this person under one "
  "reading or the other and must not stay dropped. The Settlements pair "
  "L 102-223 and J 20-233 is agreed by both families. " + METHOD)

R["GI349-chain-1"] = ("349", [2860, 760, 360, 1040], 2,
  "Guardians' Settlements column pair, right-hand leaf, top to bottom: "
  "H/172, then ditto/263, ditto/347, ditto/347, ditto/353, then blank rows, "
  "then ditto/413, ditto/422.",
  "BOTH FAMILIES AGREE on every letter and number, including that the only "
  "explicit letter in the column is the H at its head. EVERY entry below it is "
  "a ditto, so all of them resolve to H. WHAT THIS ADDS TO THE RECORD: the row "
  "of this surname carrying the given name Nath'l holds Guardians' Settlements "
  "[H] 353, an entry the page's caption OMITS ALTOGETHER. WHAT IT CORRECTS: the "
  "caption states 'Hunter, Mary E. - Guardians' Settlements H 413' as though H "
  "were typed on that line. It is not - the cell holds a ditto mark, and H is a "
  "resolution, not a reading. The caption's bracketed '[H] 422' for Henry's "
  "Children is correctly marked. Row assignment to names was made by following "
  "the ruled lines across the gutter at reduced scale and reading the cells at "
  "native resolution, never by arithmetic on row pitch. " + METHOD)

R["GI349-chain-2"] = ("349", [3780, 1130, 380, 1040], 2,
  "Divisions & Dowers column pair, right-hand leaf, top to bottom: blank, "
  "blank, H/410, blank, blank, blank, I/614, blank, ditto/47, blank, ditto/95.",
  "BOTH FAMILIES AGREE on every cell, including the case of both letters. THE "
  "ENTRY THIS ADDS: the last line, ditto/95, falls in the row of this surname "
  "carrying the given name Athy, and its ditto resolves to I from the explicit "
  "I/614 three entries above. DIVISIONS & DOWERS [I] 95 IS ABSENT FROM THE "
  "PAGE'S CAPTION ENTIRELY. It matters more than an ordinary omission because a "
  "division or dower proceeding divides an estate AMONG NAMED HEIRS, which is "
  "the record class that states relationships in words. Row assignment was made "
  "by following the ruled lines across the gutter at reduced scale and reading "
  "the cells at native resolution, never by arithmetic on row pitch. " + METHOD)

R["GI346-rows-a"] = ("346", [620, 680, 1460, 860], 1,
  "Nine rows, name then Wills / Appraisements / Sale Bills as BOOK PAGE: "
  "Haydon, John [A 13 | B 256 over A 20 | -]; Howard, Spencer [- | \" 39 | -]; "
  "Hulse, Daniel [\" 80 | \" 212 over \" 83 | -]; "
  "Higbee, Elizabeth [- | \" 213 | A 217]; Higbee, Elishua [- | \" 228 | -]; "
  "Hockersmith, Edward [\" 241 | \" 277 | -]; Hampton, John [- | \" 256 | B 17]; "
  "Hunter, Henry [A 304 | \" 347 | A 345]; Hamby, Rich'd [- | \" 377 | -]",
  "BOTH FAMILIES GIVE THE SAME NINE NAMES IN THE SAME ORDER and the same cells. "
  "THE CAPTION FOR THIS PAGE IS CONFIRMED: Wills A 304 explicit, Appraisements "
  "a ditto, Sale Bills A 345 explicit. The Appraisements ditto resolves to A - "
  "the chain runs unbroken up through seven ditto marks to the head row of the "
  "crop, where both families read a stacked B 256 over A 20, and A is the last "
  "line typed. HEDGE RECORDED: both families hedge the head row's surname "
  "(cowork-opus 'Heydon[?]', cowork-fable 'Haydon[a/e?]'); it is not this "
  "surname and nothing here depends on it. " + METHOD)

R["GI346-right-a"] = ("346", [1880, 680, 940, 860], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, nine ruled rows, "
  "no name column in this crop: (1) B over A / 338 over 379; (2) empty; "
  "(3) ditto/343; (4) 217 in the left page column only; (5) empty; (6) B/237; "
  "(7) 17 in the left page column, B/14; (8) 345 in the left page column only; "
  "(9) empty.",
  "BOTH FAMILIES AGREE row for row. Row 8 is the row of this surname carrying "
  "the given name Henry: it holds the Sale Bills page 345 and NOTHING in "
  "Settlements of Ex'ors, in Settlements, or in any column to their right. That "
  "is a positive absence read from the pixels, and it confirms the caption, "
  "which lists no entry for him beyond Sale Bills. " + METHOD)

R["GI347-rows-a"] = ("347", [700, 2880, 1500, 1040], 1,
  "Twelve rows, name then Wills / Appraisements / Sale Bills as BOOK PAGE: "
  "Howard, Mildred [cut at the top edge | \" 247 | -]; "
  "Hawkins, Geo. [- | F 24 | \" 331]; Hearne, Minor [E 368 | - | -]; "
  "Hockensmith, H. [all empty]; Hoover, Elizabeth [- | - | \" 396]; "
  "Higbee, Elisha [\" 398 | - | -]; Hughes, Mary H [all empty]; "
  "Hogan, Chas. [all empty]; Hickman, Jacob (col) [F 87 | - | -]; "
  "Hunter, John [- | F 115 | F 116]; "
  "Haydon, Wm. [\" 128 | \" 195 | \" 226]; Hughes, Jno. B. [all empty]",
  "BOTH FAMILIES GIVE THE SAME NAMES IN THE SAME ORDER and the same cells. THE "
  "CAPTION FOR THIS PAGE IS CONFIRMED, including the part that is a negative: "
  "the Wills cell for the row of this surname is EMPTY in both readings, which "
  "is what 'no will column entry' rests on. Appraisements F 115 and Sale Bills "
  "F 116 are both explicit letters, not dittos. HEDGE RECORDED: cowork-fable "
  "reads the page figure on the Hickman row 'F/8[?]7'; it is not this surname. "
  + METHOD)

R["GI347-right-a"] = ("347", [1930, 2880, 990, 1040], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, no name column in "
  "this crop. Entries top to bottom: ditto/331 with F/166-551; then blanks; "
  "ditto/396; then blanks; [book cut by the crop edge]/116 with ditto/290; "
  "ditto/226, ditto/262, H/33; G/43-276.",
  "BOTH FAMILIES AGREE. The row carrying page 116 is the row of this surname; "
  "its Settlements of Ex'ors cell is a DITTO against page 290, and the chain "
  "runs up past blanks to the explicit F/166-551 at the head of this crop, so "
  "it resolves to F. THE CAPTION IS CONFIRMED. Both families note that this "
  "row's Sale Bills BOOK cell is clipped by the left edge of the crop and "
  "neither claims to read it here; the same cell is read as an explicit F in "
  "GI347-rows-a, where it is not clipped, by both families. " + METHOD)

R["GI348-rows-a"] = ("348", [660, 2030, 1520, 1340], 1,
  "Fifteen rows, name then Wills / Appraisements / Sale Bills as BOOK,PAGE: "
  "Hines, Martha [-,- | G,24 | G,25]; Hines, Alex'd [-,- | \",23 | -,-]; "
  "Harris, W [G,31 | G,154 | \",156]; Hopkins, N (col) [all empty]; "
  "Hughes, Jos. M [all empty]; Hawkins, Jas [G,55 | \",98 | \",96]; "
  "Hunter, Jno. [-,- | \",98 | -,-]; Harbaugh, Jno [-,- | \",103 | \",105]; "
  "Hiter, Jas [\",310 | \",350 | \",383]; Harbaugh, Henry [\",274 | \",298 | \",301]; "
  "Hawkins, Jno [\",273 | \",267/271 | -,-]; Hicks, Mary [\",375 | \",428 | \",433]; "
  "Hughes, Jos. T [all empty]; Hunter, Sam'l [\",526 | \",529 | \",544]; "
  "Hopkins, Theodore (col) [-,- | H,2 | H,39]",
  "BOTH FAMILIES GIVE THE SAME FIFTEEN NAMES IN THE SAME ORDER and the same "
  "cells. THE CAPTION FOR THIS PAGE IS CONFIRMED, and every ditto it resolves "
  "to G is resolved off an explicit letter inside this one crop: Wills from "
  "Hawkins, Jas G,55; Appraisements from Harris, W G,154; Sale Bills from "
  "Hines, Martha G,25. Both rows of this surname are empty in the Wills column "
  "for the given name Jno. and carry a ditto for Sam'l. " + METHOD)

R["GI348-right-a"] = ("348", [1930, 2030, 990, 1340], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, fifteen ruled "
  "rows, no name column in this crop. The two rows of this surname: row 7 - "
  "Settlements of Ex'ors DITTO/217, everything else empty; row 14 - Sale Bills "
  "DITTO/544, Settlements of Ex'ors H/108-328, everything else empty.",
  "BOTH FAMILIES AGREE. The Settlements of Ex'ors ditto on row 7 resolves to G: "
  "reading up that column the chain is blank, blank, ditto/39, ditto/169, "
  "ditto/393, then the explicit G/213 on row 1. Row 14's H/108-328 is an "
  "EXPLICIT letter, not a ditto. THE CAPTION IS CONFIRMED on both. HEDGES "
  "RECORDED VERBATIM: cowork-fable cannot fully resolve the final digit of "
  "108-328 ('sits on the ruled line - reads 8, not fully resolvable') and "
  "cowork-opus flags the 8s in 383, 583, 81 and 328 with [?]. So the terminal "
  "digit of this surname's Settlements of Ex'ors page range on row 14 is a "
  "HEDGED agreement and wants an eye before anything leans on it. " + METHOD)

R["GI350-rows-a"] = ("350", [660, 600, 1520, 1340], 1,
  "Fourteen rows, name then Wills / Appraisements / Sale Bills as BOOK PAGE: "
  "Hunter, Henry [J 140 | J 142 | K over J / 70 over 143]; "
  "Hunter, Squire [- | \" 190 | -]; Huggins, Wm. H. [- | \" 220 | -]; "
  "Hoover, Rich'd W. [- | \" 277 | \" 342]; "
  "Hunter, Jacob M. [- | \" 430 | \" 431]; Hunter, Chas. [\" 479 | \" 508 | -]; "
  "Holbert, Lucy [- | \" 491 | \" 493]; Hoover, Jonas [all empty]; "
  "Hemphill, Andrew [- | \" 682 | \" 684]; Harris, Jno [- | \" 744 | \" 746]; "
  "Hunter, G. B. [- | \" 793 | \" 794]; "
  "Horine, Catharine [K 55 | K 56 | K 59]; "
  "Hunter, Jno. P [- | H 179 | K 338]; Headley, Margaret [all empty]",
  "BOTH FAMILIES GIVE THE SAME FOURTEEN NAMES IN THE SAME ORDER and the same "
  "cells. THE CAPTION FOR THIS PAGE IS CONFIRMED. The Wills and Appraisements "
  "ditto chains on this page resolve to J off the explicit J 140 and J 142 in "
  "the head row, which is itself a row of this surname. NOTE, because it looks "
  "like an error and is not: the row for the given name Jno. P carries an "
  "explicit H in the Appraisements book cell, several books earlier than the J "
  "and K around it. Both families read H, upper case. " + METHOD)

R["GI350-right-a"] = ("350", [1930, 600, 990, 1340], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, no name column in "
  "this crop. Rows of this surname: Henry - K over J / 70 over 143, J/349, "
  "K/131; Squire - ditto/538, ditto/268; Jacob M. - ditto/431, ditto/654; "
  "Chas. - K/262; G. B. - ditto/794, ditto/443; Jno. P - K/338, K/387, L/35.",
  "BOTH FAMILIES AGREE on every cell of every row of this surname. They do NOT "
  "agree on how many ruled rows the band holds - cowork-opus counts fifteen and "
  "separates the entries 746 and 272, cowork-fable counts fewer and pairs them "
  "on one row - so ROW COUNT IS NOT ESTABLISHED for this band and no row here "
  "was matched to a name by counting. The rows of this surname are matched "
  "instead through the page figures they share with GI350-rows-a, which does "
  "carry the name column. THE CAPTION IS CONFIRMED on each of the six. The "
  "ditto resolutions: Squire's Settlements of Ex'ors to J and his Settlements "
  "to K, both off the head row of this crop; Jacob M.'s Settlements of Ex'ors "
  "to J; G. B.'s Settlements of Ex'ors to K off Hemphill, Andrew's explicit "
  "K/324. NOT COVERED BY THIS CROP: the Divisions & Dowers K 101 the caption "
  "records for the given name Henry lies further right than this band and is "
  "NOT certified. " + METHOD)

R["GI350-rows-c"] = ("350", [660, 3180, 1520, 600], 1,
  "Seven rows, name then Wills / Appraisements as BOOK PAGE: "
  "Horine, Susan & Betsy Trs. [all empty]; Hoover, Peter [L 229 | \" 247]; "
  "Hawkins, Jerry [- | \" 330]; Headley, C. W. Trustee [- | \" 337, \" 369]; "
  "Hutchison, Achilles [- | \" 349]; Hunter, Jas. [\" 504 | -]; "
  "Hoover, Thos & others [all empty]",
  "BOTH FAMILIES GIVE THE SAME SEVEN NAMES IN THE SAME ORDER and the same "
  "cells; tools/agree.py reports outright AGREE on six of them, which is rare "
  "on a band this wide. THE CAPTION IS CONFIRMED: the Wills cell for the row of "
  "this surname is a DITTO against page 504, and the last explicit letter typed "
  "above it in that column is the L on Hoover, Peter's row, five rows up and "
  "inside this same crop. HEDGE RECORDED: both families hedge the first row's "
  "surname 'Horine[?]'; it is not this surname. " + METHOD)

R["GI350-right-c"] = ("350", [1930, 3180, 990, 600], 1,
  "Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements, eight ruled rows, "
  "no name column in this crop: row 1 ditto/228; row 2 ditto/446; row 3 empty; "
  "row 4 page 369 with its book cell cut by the crop edge; rows 5 to 8 empty.",
  "BOTH FAMILIES AGREE. What this establishes is a NEGATIVE and it is the "
  "reason the band was cut: the row of this surname carrying the given name "
  "Jas. - row 6 of the seven named in GI350-rows-c - is EMPTY in Sale Bills, in "
  "Settlements of Ex'ors and in Settlements. His only entry on this page is the "
  "Wills ditto against 504, exactly as the caption says. " + METHOD)


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def main():
    from PIL import Image
    path = os.path.join("record", "readings.json")
    doc = json.load(open(path, encoding="utf-8"))
    items = doc["readings"] if isinstance(doc, dict) and "readings" in doc else doc
    have = {str(r.get("reading_id")) for r in items}
    added = 0
    for rid, (page, region, scale, text, note) in R.items():
        if rid in have:
            print("SKIP (already registered)", rid)
            continue
        src = os.path.join(MEDIA, PAGE[page])
        with Image.open(src) as im:
            W, H = im.size
        x, y, w, h = region
        items.append({
            "reading_id": rid,
            "image": "media/" + PAGE[page],
            "image_sha256": sha16(src),
            "box_fractional": [x / W, y / H, w / W, h / H],
            "scale": scale,
            "text_read": text,
            "note": note,
            "engine_targets": [rid.lower()],
            "readers": ["cowork-opus", "cowork-fable"],
            "uncontrolled": True,
            "hand": "typewritten",
            "machine_agreement": ("cell-by-cell agreement established by the "
                                  "orchestrator against both full transcripts; "
                                  "tools/agree.py's whole-string verdict on a "
                                  "band of this shape is not a cell comparison "
                                  "and is not used as one"),
        })
        added += 1
        print("registered", rid)
    write_atomic(path, doc)
    print("added %d readings" % added)


if __name__ == "__main__":
    main()
