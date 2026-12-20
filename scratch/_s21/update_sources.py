#!/usr/bin/env python3
"""Fill the transcription field on the five General Index pages and correct the
caption of the fourth, which carries a cite this session has proved wrong.

All five have carried transcription: null since 6 Sep 2026 while every
book-and-page target in the standing dig was taken from their captions. The
captions were one orchestrator's read. Sixteen bands have now been read blind by
both required reader families (readings GI346-* to GI350-*), and the captions
are corrected against those readings, not against a memory of them.

The caption of the fourth page is edited in four places and the ORIGINAL WORDING
IS KEPT INSIDE IT rather than overwritten, because a cite that has been used to
aim a dig must stay findable by whoever goes looking for why a page held no
Hunter.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

CERT = (" *** CERTIFIED 18 Sep 2026. Every entry below for this surname, and "
        "every ditto mark it rests on, was read blind and independently by both "
        "reader families required by policy (cowork-opus and cowork-fable), one "
        "vote each, uncontrolled - see readings %s. Before today this page "
        "carried no blind read of any kind.")

T = {}

T["346"] = (
    "JESSAMINE COUNTY COURT, GENERAL INDEX TO WILLS, ETC., letter H, first page. "
    "CERTIFIED TRANSCRIPTION of the band holding this surname (readings "
    "GI346-rows-a and GI346-right-a), nine rows, name then Wills / Appraisements "
    "/ Sale Bills / Settlements of Ex'ors & Ad'rs / Settlements as BOOK PAGE, "
    "with \" for a ditto mark and - for an empty cell: "
    "Haydon, John [A 13 | B 256 over A 20 | - | B 338 over A 379 | -]; "
    "Howard, Spencer [- | \" 39 | - | - | -]; "
    "Hulse, Daniel [\" 80 | \" 212 over \" 83 | - | \" 343 | -]; "
    "Higbee, Elizabeth [- | \" 213 | A 217 | - | -]; "
    "Higbee, Elishua [- | \" 228 | - | - | -]; "
    "Hockersmith, Edward [\" 241 | \" 277 | - | B 237 | -]; "
    "Hampton, John [- | \" 256 | B 17 | B 14 | -]; "
    "HUNTER, HENRY [Wills A 304 | Appraisements \" 347 | Sale Bills A 345 | "
    "Settlements of Ex'ors - | Settlements -]; "
    "Hamby, Rich'd [- | \" 377 | - | - | -]. "
    "THE ONE DITTO RESOLVED: Hunter, Henry's Appraisements ditto resolves to A. "
    "The chain runs up through seven ditto marks to Haydon, John's stacked "
    "B 256 over A 20, and A is the last line typed in that column above it. "
    "Both explicit A's on his row, Wills A 304 and Sale Bills A 345, are typed "
    "letters and not dittos. HE HAS NO ENTRY in Settlements of Ex'ors, in "
    "Settlements, or in any column to their right; that is read from the pixels, "
    "not inferred from the caption.")

T["347"] = (
    "JESSAMINE COUNTY COURT, GENERAL INDEX TO WILLS, ETC., letter H, second "
    "page. CERTIFIED TRANSCRIPTION of the band holding this surname (readings "
    "GI347-rows-a and GI347-right-a): "
    "HUNTER, JOHN [Wills EMPTY | Appraisements F 115 | Sale Bills F 116 | "
    "Settlements of Ex'ors & Ad'rs \" 290 | Settlements -]. "
    "THE EMPTY WILLS CELL IS A POSITIVE READING, not an omission: both families "
    "read that cell as empty, which is what the description of this as an "
    "intestate estate rests on. Appraisements F and Sale Bills F are explicit "
    "typed letters. THE ONE DITTO RESOLVED: the Settlements of Ex'ors ditto "
    "resolves to F, off Hawkins, Geo.'s explicit F 166-551 further up the same "
    "column and inside the same crop. Rows read in the same band, in order: "
    "Howard, Mildred / Hawkins, Geo. / Hearne, Minor / Hockensmith, H. / "
    "Hoover, Elizabeth / Higbee, Elisha / Hughes, Mary H / Hogan, Chas. / "
    "Hickman, Jacob (col) / Hunter, John / Haydon, Wm. / Hughes, Jno. B.")

T["348"] = (
    "JESSAMINE COUNTY COURT, GENERAL INDEX TO WILLS, ETC., letter H, third page. "
    "CERTIFIED TRANSCRIPTION of the band holding this surname (readings "
    "GI348-rows-a and GI348-right-a): "
    "HUNTER, JNO. [Wills EMPTY | Appraisements \" 98 | Sale Bills EMPTY | "
    "Settlements of Ex'ors & Ad'rs \" 217 | Settlements -]; "
    "HUNTER, SAM'L [Wills \" 526 | Appraisements \" 529 | Sale Bills \" 544 | "
    "Settlements of Ex'ors & Ad'rs H 108-328 | Settlements -]. "
    "THE DITTOS RESOLVED, each off an explicit letter inside the same crop: "
    "Wills to G (Hawkins, Jas G 55); Appraisements to G (Harris, W G 154); "
    "Sale Bills to G (Hines, Martha G 25); Settlements of Ex'ors to G for Jno. "
    "(the chain runs up past three dittos to Hines, Martha's explicit G 213). "
    "Sam'l's H 108-328 is an EXPLICIT letter, not a ditto. "
    "HEDGE CARRIED FORWARD: the terminal digit of 108-328 is hedged by both "
    "families - it sits on a ruled line - so that page range is a HEDGED "
    "agreement and wants an eye before anything leans on the end of it. "
    "Also on this page, and not this surname: Hunt, Wilson H [Wills G 447].")

T["349"] = (
    "JESSAMINE COUNTY COURT, GENERAL INDEX TO WILLS, ETC., letter H, fourth "
    "page. CERTIFIED TRANSCRIPTION of the bands holding this surname (readings "
    "GI349-rows-a, GI349-rows-b, GI349-right-a, GI349-right-b, GI349-chain-1 and "
    "GI349-chain-2). THIS PAGE'S ENTRIES WERE THE ONES THAT HELD AN ERROR, and "
    "three of the six items below were wrong or missing in the uncertified "
    "caption. "
    "HUNTER, NATH'L [Appraisements \" 380 | Sale Bills \" 382 | Settlements of "
    "Ex'ors & Ad'rs I 237 over H 575 | GUARDIANS' SETTLEMENTS \" 353, resolving "
    "to H]. The Guardians' Settlements entry was ABSENT from the earlier caption. "
    "HUNTER, MARY E. [GUARDIANS' SETTLEMENTS \" 413, resolving to H; every other "
    "column empty]. The earlier caption gave this as 'H 413' as though H were "
    "typed on that line; it is a ditto mark, and H is a resolution. "
    "HUNTER, HENRY'S CHILDREN [GUARDIANS' SETTLEMENTS \" 422, resolving to H]. "
    "HUNTER, ATHY [Appraisements \" 31 resolving to I | Sale Bills \" 37 "
    "resolving to I | Settlements of Ex'ors & Ad'rs \" 534 resolving to I | "
    "SETTLEMENTS \" 236 RESOLVING TO J | DIVISIONS & DOWERS \" 95 resolving to I]. "
    "TWO CORRECTIONS HERE. (1) THE EARLIER CAPTION SAID 'Settlements [I] 236' "
    "AND THAT IS WRONG. Both families read the cell immediately above in that "
    "column, on Hampton, Andrew's row, as a stacked pair: lower-case k against "
    "435 on the upper line, upper-case J against 239 on the lower line. The last "
    "explicit letter typed above the ditto is therefore J. I is excluded - the "
    "nearest I in that column, Horine, Easter's I 783, has the k/J pair between "
    "it and this ditto. THE ALTERNATIVE NOT EXCLUDED is lower-case k, if a ditto "
    "repeats the first line of the cell above rather than the last line typed; "
    "nothing on the page states the convention. So the cite is J 236, with k 236 "
    "live and I 236 dead. (2) DIVISIONS & DOWERS \" 95 WAS ABSENT from the "
    "earlier caption altogether. It matters more than an ordinary omission "
    "because a division or dower proceeding divides an estate among NAMED HEIRS. "
    "HUNTER, MOSES [Wills I 192 over 185 | Appraisements \" 205 | Sale Bills "
    "\" 409 over 210 | Settlements of Ex'ors & Ad'rs: TWO stacked page entries, "
    "538 and K 77-145, WITH THE TWO FAMILIES DISAGREEING ON WHICH LINE THE K "
    "SITS ON - cowork-opus puts it against 77-145, leaving 538 with an empty "
    "book cell; cowork-fable reads it as covering both with 538 upper | "
    "Settlements L 102-223 over J 20-233]. The earlier caption carried only "
    "'K 77-145' and DROPPED 538, which is a real page entry under either "
    "reading. "
    "HUNTER, MARY [Wills \" 469 resolving to I; every other column empty]. "
    "HUNTER, JOS. [Appraisements \" 511 | Sale Bills \" 510 | Settlements of "
    "Ex'ors \" 753 - all resolving to I]. "
    "HOW THE RIGHT-HAND LEAF WAS MATCHED TO THE NAMES: by following the ruled "
    "lines across the gutter at reduced scale and reading the cells at native "
    "resolution. NEVER by arithmetic on row pitch - the scan curves at the "
    "gutter and the right leaf's rows sit lower than the left leaf's, which is "
    "exactly how a figure gets attached to the wrong name.")

T["350"] = (
    "JESSAMINE COUNTY COURT, GENERAL INDEX TO WILLS, ETC., letter H, fifth page. "
    "CERTIFIED TRANSCRIPTION of the bands holding this surname (readings "
    "GI350-rows-a, GI350-right-a, GI350-rows-c and GI350-right-c), name then "
    "Wills / Appraisements / Sale Bills / Settlements of Ex'ors & Ad'rs / "
    "Settlements: "
    "HUNTER, HENRY [J 140 | J 142 | K 70 over J 143 | J 349 | K 131]; "
    "HUNTER, SQUIRE [- | \" 190 | - | \" 538 resolving to J | \" 268 resolving "
    "to K]; "
    "HUNTER, JACOB M. [- | \" 430 | \" 431 | \" 654 resolving to J | -]; "
    "HUNTER, CHAS. [\" 479 resolving to J | \" 508 | - | K 262 | -]; "
    "HUNTER, G. B. [- | \" 793 | \" 794 | \" 443 resolving to K | -]; "
    "HUNTER, JNO. P [- | H 179 | K 338 | K 387 | L 35]; "
    "HUNTER, JAS. [\" 504 resolving to L | every other column EMPTY]. "
    "THE WILLS AND APPRAISEMENTS DITTO CHAINS on the upper part of this page "
    "resolve to J off the explicit J 140 and J 142 in the head row, which is "
    "itself a row of this surname. Jas.'s Wills ditto resolves to L off Hoover, "
    "Peter's explicit L 229 five rows above it. "
    "NOT AN ERROR THOUGH IT LOOKS LIKE ONE: Jno. P's Appraisements book is an "
    "explicit H, several books earlier than the J and K around it. Both families "
    "read H, upper case. "
    "NOT CERTIFIED BY THIS WORK: the Divisions & Dowers K 101 recorded for Henry "
    "lies further right than any band read here.")

COVERAGE = (
    " *** WHAT IS NOT CERTIFIED, so absence is never mistaken for coverage: the "
    "bands read on 18 Sep were cut around this surname's entries and the ditto "
    "chains they depend on. They are NOT a read of the whole page. The standing "
    "claim that no person of this surname with the given name Thomas appears on "
    "these five pages remains ONE ORCHESTRATOR'S READ and is not certified here. "
    "Nor is it known whether these five frames are the whole of the letter H in "
    "this volume - the frame after the fifth has never been opened, and until it "
    "is, 'not in the index' means 'not on the five frames captured'.")


def main():
    path = "record/sources.json"
    doc = json.load(open(path, encoding="utf-8"))
    items = doc["sources"] if isinstance(doc, dict) and "sources" in doc else doc
    hit = 0
    for s in items:
        sid = str(s.get("id", ""))
        for page, text in T.items():
            if sid.startswith("media/" + page + "_Jessamine"):
                if s.get("transcription"):
                    print("SKIP (already transcribed)", sid[:40]); break
                s["transcription"] = text + COVERAGE
                if page == "349":
                    s["caption"] = (s["caption"] +
                        " *** SUPERSEDED IN THREE PLACES BY THE CERTIFIED READ OF "
                        "18 Sep 2026, AND THE ORIGINAL WORDING ABOVE IS KEPT ON "
                        "PURPOSE because it was used to aim a dig and whoever "
                        "goes looking for why a cited page held no entry of this "
                        "surname must be able to find what they were sent by. "
                        "(1) 'Hunter, Athy ... Settlements [I] 236' IS WRONG: the "
                        "last explicit book letter typed above that ditto is J, "
                        "with lower-case k live as an alternative and I excluded. "
                        "(2) 'Hunter, Mary E. - Guardians' Settlements H 413' "
                        "states H as though it were typed; the cell holds a ditto "
                        "mark. (3) TWO ENTRIES WERE MISSING ALTOGETHER - Hunter, "
                        "Nath'l's Guardians' Settlements [H] 353, and Hunter, "
                        "Athy's Divisions & Dowers [I] 95 - and one page entry "
                        "was dropped, the 538 stacked above K 77-145 in Hunter, "
                        "Moses's Settlements of Ex'ors cell. The full certified "
                        "text is in the transcription field.")
                hit += 1
                print("transcription written for", page)
                break
    write_atomic(path, doc)
    print("updated %d sources" % hit)


if __name__ == "__main__":
    main()
