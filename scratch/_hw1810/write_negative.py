"""Register N050 - the 1810 Henry Hunter will names no Thomas Hunter.

This CLOSES A ROUTE, NOT A SLOT. Slots 128/129 (the parents of ahn 64) stay open:
the will excludes its own testator as Thomas's father, but it names four other
adult Hunter men and says nothing about their children. closes_slot is null and
the untried roads are listed.
"""
import json
import os
import tempfile

SRC = "record/negatives.json"

P304 = "media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P305 = "media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"
P306 = ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
        "_p306_heirs_signature_probate.jpg")

NEG = {
    "negative_id": "N050",
    "date": "2026-09-20",
    "person_id": "P0056",
    "ahn": 64,
    "name": "Thomas Hunter",
    "searched_for": (
        "A THOMAS HUNTER (ahn 64, b. c. 1800 Kentucky) among the legatees, children, "
        "executor or witnesses named in the LAST WILL AND TESTAMENT OF HENRY HUNTER of "
        "Jessamine County, Kentucky - written 15 October 1810, proven January Court "
        "1811, recorded in Will Book A at pages 304, 305 and 306. This is the will the "
        "county's own General Index to Wills cites as 'Hunter, Henry - Wills A 304' "
        "(image 346, certified read 18 Sep 2026), and the earliest Hunter will in the "
        "county."
    ),
    "where": (
        "Ancestry collection 9066 ('Kentucky, U.S., Wills and Probate Records, "
        "1774-1989'), browse Jessamine County > Probate Records, Vol A-C, 1799-1826, "
        "media 004818849, frames 167 (pages 304-305) and 168 (page 306), captured "
        "20 Sep 2026 at native resolution (14.8 and 14.5 megapixels) under route RT0042, "
        "which was written at 16:49 ET BEFORE either capture (check P). Registered as "
        "images 390, 391 and 392. Seven regions are enumerated in coverage below; each "
        "was read blind by BOTH required reader families with a same-hand single-word "
        "control, and every control passed."
    ),
    "result": (
        "(leave empty - tools/negative.py stamp writes the computed header)"
    ),
    "source_ids": [P304, P305, P306],
    "route_id": "RT0042",
    "reopen_when": [
        "the loose ESTATE PAPERS for this testator are found and name a Thomas Hunter - "
        "the 1940 WPA inventory of Jessamine's archives records a separate loose series "
        "'ESTATES, 1799-, 120 f.b.' (entry 242) showing date, estate, fiduciary AND "
        "HEIRS, with its own 'INDEX TO ESTATES, 1799-' (entry 243); neither has been "
        "pulled, and a will book is not that series",
        "the SALE BILL at Will Book A p. 345 or the APPRAISEMENT at A p. 347 - both "
        "cited for this testator by the General Index (image 346) and by the abstract "
        "volume's own second entry, and NEITHER CAPTURED - names a Thomas Hunter as "
        "purchaser, appraiser or creditor. Neither is registered here; this negative "
        "covers the WILL only",
        "a Jessamine or Madison County guardian appointment or order-book entry names a "
        "minor Thomas Hunter with a deceased parent",
        "a division or dower allotment for any of the five children named in this will "
        "names a Thomas Hunter as a co-heir"
    ],
    "closes_slot": None,
    "coverage": {
        "kind": "images",
        "unit": "a declared region of one page of Jessamine County Will Book A",
        "range_declared": ["p304-will-text", "p305-upper", "p305-lower",
                           "p306-top", "p306-children", "p306-executor", "p306-probate"],
        "units": {
            "p304-will-text": {
                "status": "read", "image": P304, "roi": [290, 2190, 1800, 1210],
                "read_by": ["r0588_20260920_173312", "r0588_20260920_173313"],
                "evidence_file": "snap/main/" + P304,
                "note": ("The whole of the Hunter will's text on page 304 - the "
                         "religious preamble. The upper part of the leaf is the close "
                         "of MARTIN DICKINSON's will and is a different document; the "
                         "Hunter will begins below it and no legatee is named on this "
                         "page.")
            },
            "p305-upper": {
                "status": "read", "image": P305, "roi": [100, 140, 1960, 1660],
                "read_by": ["r0588_20260920_173315", "r0588_20260920_173317"],
                "evidence_file": "snap/main/" + P305
            },
            "p305-lower": {
                "status": "read", "image": P305, "roi": [100, 1730, 1960, 1670],
                "read_by": ["r0588_20260920_173318", "r0588_20260920_173320"],
                "evidence_file": "snap/main/" + P305
            },
            "p306-top": {
                "status": "read", "image": P306, "roi": [280, 170, 1820, 1290],
                "read_by": ["r0599_20260920_175230", "r0599_20260920_175231"],
                "evidence_file": "snap/main/" + P306,
                "note": ("Run added specifically to tile the page: the children band "
                         "and the executor band left the page's first lines and the "
                         "strip between them outside any DECLARED roi. They had in fact "
                         "been transcribed inside other runs' padding, but padding is "
                         "not a declaration.")
            },
            "p306-children": {
                "status": "read", "image": P306, "roi": [290, 360, 1810, 660],
                "read_by": ["r0586_20260920_172937", "r0586_20260920_172939"],
                "evidence_file": "snap/main/" + P306,
                "note": ("THE DECISIVE REGION. Both families returned word-for-word "
                         "identical text. Reading HH1810-p306-threechildren.")
            },
            "p306-executor": {
                "status": "read", "image": P306, "roi": [280, 1370, 1820, 820],
                "read_by": ["r0594_20260920_174358", "r0594_20260920_174359"],
                "evidence_file": "snap/main/" + P306
            },
            "p306-probate": {
                "status": "read", "image": P306, "roi": [280, 2130, 1820, 1270],
                "read_by": ["r0594_20260920_174400", "r0594_20260920_174401"],
                "evidence_file": "snap/main/" + P306
            }
        }
    },
    "text": (
        "NO THOMAS HUNTER IS NAMED ANYWHERE IN THIS WILL, and the will's own "
        "enumeration is what makes that a finding rather than a silence.\n\n"
        "EVERY PERSON THE WILL NAMES, AND WHAT EACH RECEIVED:\n"
        "  1. SARAH HUNTER, 'my well beloved wife' - one bay horse five years old next "
        "spring; the stock of cattle, sheep and hogs and their increase; all the "
        "farming tools; all the household and kitchen furniture. Held DURING HER "
        "NATURAL LIFE OR WIDDOWHOOD, not absolutely.\n"
        "  2. NATHAN HUNTER, son by the present wife, UNDER AGE - one sorrel colt with "
        "a small star, to him and his heirs for ever; and half the interest-bearing "
        "proceeds of the remaining horse beasts at his majority.\n"
        "  3. HENRY HUNTER, son by the present wife, UNDER AGE - one sorrel mare colt "
        "with a blazed face, to him and his heirs for ever; and the other half of those "
        "proceeds at his majority. Both sons are also to be given 'as much schooling as "
        "in her power' by the widow, paid out of her dowry.\n"
        "  4. WILLIAM HUNTER, child by the FIRST wife - NOTHING, expressly.\n"
        "  5. CHARLES HUNTER, child by the FIRST wife - NOTHING, expressly.\n"
        "  6. PEGGEY BARTLET, child by the FIRST wife, under her married surname - "
        "NOTHING, expressly.\n"
        "     The testator gives his reason in his own words: the three of them 'shall "
        "not have any part of my present small Estate - my Reason for it is that I have "
        "Give Each of them more than my preasent small Estate amount to'. They were "
        "advanced in his lifetime, so their omission is EXPLAINED rather than silent.\n"
        "  7. SAMUEL HUNTER - no legacy. Appointed 'my well beloved and trusty FRIEND "
        "... my sole Executor'. The will calls him a friend and gives him no kin "
        "relationship to the testator.\n"
        "  8. JACOB HUNTER - witness, signed in his own hand. No legacy.\n"
        "  9. PHILLIP ROBERTS - witness, signed in his own hand. No legacy.\n"
        " 10. A third witness surnamed HUTCHESON, who signed by mark. HIS GIVEN NAME "
        "DOES NOT RESOLVE and is not supplied: cowork-opus read 'Cleaim[?]', "
        "cowork-fable 'Clea[?]n', and the 20th-century abstract compiler typed 'Clem?' "
        "with his own question mark. No legacy.\n"
        " 11. SAMUEL H. WOODSON - the clerk who certified the probate. Not a party.\n\n"
        "WHY THE ABSENCE IS EVIDENCE AND NOT MERELY SILENCE. A will can omit a child. "
        "This one cannot have omitted a son without contradicting itself, because it "
        "COUNTS its children as well as naming them: 'neither of my THREE children by "
        "my first wife (to wit) William Hunter Charles Hunter and peggey Bartlet', and "
        "separately 'my TWO sons by my present wife Nathan and Henry'. Three plus two, "
        "with five names given. The count for the first family is WRITTEN OUT IN WORDS, "
        "so it cannot be a misread digit - which matters, because the typescript "
        "abstract that stood in for this will until today (images 130 and 131) carries "
        "the count only as a single degraded typed figure, legible as 3 or as 5 at the "
        "resolution held. Had it been 5, two children of the first marriage would have "
        "gone unnamed and one of them could have been a Thomas. The register removes "
        "that possibility.\n"
        "A son born about 1800 would moreover have been a MINOR in 1810, and the will "
        "handles its minors explicitly and at length - guardianship of the money, "
        "interest until majority, schooling out of the widow's dowry. A third minor son "
        "would have had to be provided for in those same clauses. He is not there.\n\n"
        "SO: HENRY HUNTER OF JESSAMINE COUNTY, THE TESTATOR, IS EXCLUDED AS THE FATHER "
        "OF AHN 64. That exclusion was already asserted by an earlier session from the "
        "ABSTRACT alone (it is stated in passing in the caption of image 346); what is "
        "new here is that it now rests on the register copy itself, read blind by two "
        "reader families over seven enumerated regions, and on the will's own "
        "self-checking enumeration rather than on one degraded digit.\n\n"
        "WHAT THIS DOES NOT EXCLUDE - STATED PLAINLY, BECAUSE IT IS THE LIVE PART. The "
        "will names FOUR OTHER ADULT HUNTER MEN, and on age alone any of them could "
        "have fathered a son in about 1800: WILLIAM HUNTER and CHARLES HUNTER (children "
        "of the first marriage, of age by 1810 since each had already been advanced), "
        "SAMUEL HUNTER (the executor, a friend), and JACOB HUNTER (a witness). THE WILL "
        "SAYS NOTHING ABOUT THE CHILDREN OF ANY OF THEM, so it is evidence neither for "
        "nor against any of the four. They are candidates, not findings, and no chart "
        "link may be drawn from this document.\n\n"
        "TWO COLLATERAL FACTS THE REGISTER GIVES THAT THE ABSTRACT DID NOT. (a) HENRY "
        "HUNTER SIGNED BY MARK - he could not write. (b) The executor Samuel Hunter is "
        "called a FRIEND, not a kinsman, which bears on the four images of a Samuel "
        "Hunter estate the project already holds (364 to 367) and which had been worked "
        "as a possible Hunter kin line for ahn 64.\n\n"
        "ONE UNRESOLVED LETTER, RECORDED RATHER THAN SMOOTHED: the vowel in CHARLES is "
        "ambiguous in the clerk's hand - cowork-opus read 'Charles', cowork-fable read "
        "'Ch[a/o]rles', and the abstract has only 'Chas.'. The name is Charles; the "
        "letterform is noted so nobody re-derives a doubt from the image later."
    ),
}

rows = json.load(open(SRC, encoding="utf-8"))
if any(r.get("negative_id") == "N050" for r in rows):
    print("N050 already present - not duplicated")
else:
    rows.append(NEG)
    fd, tmp = tempfile.mkstemp(dir="record", prefix=".negatives.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, SRC)
    print(f"N050 registered; negatives.json now holds {len(rows)} entries")
