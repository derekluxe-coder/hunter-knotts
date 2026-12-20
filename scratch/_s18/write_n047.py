"""Write negative N047 — the Moses Hunter will legatee clause, slot 128."""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

P = "record/negatives.json"
N = json.load(open(P, encoding="utf-8"))
assert not any(isinstance(r, dict) and r.get("negative_id") == "N047" for r in N), \
    "N047 already present"

EV = "media/383_1855_will_Jessamine_KY_Will_Book_I_p185_legatee_clause.jpg"

neg = {
    "negative_id": "N047",
    "date": "2026-09-17",
    "searched_for": (
        "A THOMAS HUNTER (ahn 64, b. c. 1800 Kentucky) among the children or legatees named in "
        "the LAST WILL AND TESTAMENT OF MOSES HUNTER of Jessamine County, Kentucky (Will Book I "
        "p. 185, dated 30 June 1855, proven August Court 1855) - the fifth of the five Hunter "
        "estates the county's own General Index to Wills letter H cites before 1860, and the "
        "only one of the five that had never been opened. Route RT0019 wrote its kill condition "
        "in advance: 'the will is captured and read by two strong readers and names no Thomas "
        "Hunter'."
    ),
    "where": (
        "Ancestry collection 9066 ('Kentucky, U.S., Wills and Probate Records, 1774-1989'), "
        "browse Jessamine County will books H-I, media 004818852, frame 466 (pages 184-185), "
        "captured 8 Sep 2026 06:53:25 ET at 5186x3925 after RT0019 was written (8 Sep 06:48:43 "
        "ET). One region is enumerated in coverage.units; nothing outside it is claimed."
    ),
    "result": "",
    "what_was_found": (
        "The certified band is the clause enumerating the testator's children. Both required "
        "reader families, blind and independently, name the same six persons and no others: "
        "JAMES A, ROBERT H and RYLA[N?] D. (the three given a hundred dollars extra on condition "
        "they never touch intoxicating spirits, to be paid on arriving at maturity); SARAH A "
        "PHELPS and KITTY WHITSITE (the two against whose shares advances are charged in the "
        "testator's own account book); and MR WHITSITE, named as the testator's son-in-law. NO "
        "THOMAS appears. "
        "The clause also fixes the GENERATION, which is what makes the absence decisive rather "
        "than merely negative: the testator directs that his children 'all receive their share "
        "on arriving at maturity', and elsewhere on the same leaf that his estate not be divided "
        "until the youngest is twenty one years of age. A man whose youngest child was still "
        "under 21 in 1855 cannot be the father of a son born about 1800, so Moses Hunter is "
        "excluded on the document's own chronology as well as on its list of names. "
        "Recorded as a LEAD and not as evidence, because they were not read blind: page 192 of "
        "the same volume carries the widow's relinquishment of this will's provision in favour "
        "of her dower, and the executors are named lower on page 185."
    ),
    "what_this_bounds": (
        "ONLY the legatee clause of this one will, the single region enumerated in "
        "coverage.units. It says nothing about the remainder of page 185 (the bequest to the "
        "wife, the appointment of executors, the clerk's probate certificate), nothing about "
        "page 184 on the facing leaf, and nothing about the codicil which the clerk's own "
        "certificate states was NOT fully proven at the August Court. "
        "It does not bound the two Jessamine Hunter units that remain unopened: the will, "
        "appraisement and sale bill of HENRY HUNTER (Will Book A 304 / 347 / 345, 1810-11), "
        "whose original the project has never captured and whose contents are known only from a "
        "typewritten published abstract (images 130 and 131, which are two scans of the same "
        "abstract page, not of the will); and the guardians' settlement entered in the index as "
        "'Hunter, Henry's Children' (Book H 422). Until those two are read the Jessamine probate "
        "series is NOT exhausted, and slot 128 is NOT closed by this negative nor by any "
        "combination of the negatives now on file."
    ),
    "source_ids": [EV],
    "route_id": "RT0019",
    "closes_slot": None,
    "reopen_when": [
        "the codicil to this will - which the clerk's certificate on page 185 says was not fully "
        "proven at the August Court 1855 - is found in the Jessamine will books or loose papers "
        "and read: a codicil is exactly where a child omitted from the body of a will is named",
        "the remainder of page 185, or the facing page 184, is read blind and names a Thomas "
        "Hunter",
        "page 192 of the same volume (frame 470, the widow's relinquishment) is captured, "
        "registered and read, since RT0019's record line covers pages 185 AND 192 and only 185 "
        "has been opened",
        "a division, dower allotment or suit for this estate is found in the Jessamine deed "
        "books or circuit court papers and enumerates the heirs by relationship rather than by "
        "name",
    ],
    "coverage": {
        "kind": "images",
        "unit": (
            "one blind-read region of the will of Moses Hunter decd, Jessamine County Will Book "
            "I p. 185, on frame 466 of Ancestry 9066 media 004818852; roi = the region in native "
            "pixels put in front of both required reader families. ONE region is enumerated and "
            "nothing outside it is claimed. No page range is declared: the search is the legatee "
            "clause of one will, not a sweep."
        ),
        "units": {
            "I185-legatee-clause": {
                "status": "read",
                "image": "scratch/jess_pr_HI_img466.jpg",
                "evidence_file": EV,
                "roi": [2880, 1360, 2120, 508],
                "read_by": ["r0486_20260917_112051", "r0486_20260917_112103"],
                "note": (
                    "Controls 'Bank' and 'mind', cut from ink on this same frame and "
                    "eye-confirmed at 8x, placed before the target in a blind folder of neutral "
                    "filenames; both readers passed both. The run ledger records padded=false, "
                    "so the region on this ledger is exactly the region rendered. The two "
                    "readers disagree about WHICH edge intrudes, so both edges are treated as "
                    "carrying some intrusion; every intruding stroke belongs to this same "
                    "document rather than to a neighbouring entry."
                ),
            }
        },
    },
    "engine_answers": {
        "r0486_20260917_112051": (
            "cowork-opus, controls Bank+mind PASSED: 'ance of the land be rented out anually _ "
            "It is my will that my Children share my property equally & that James A, Robert H. "
            "and Ryla[?] D. have One hundred Dollars extra, paid to them by my Executors, "
            "pro=vided they never touch a drop of Intoxicating Spirits, and that they all "
            "receive their share on arriving at maturity, deducting the amount charged to Sarah "
            "A Phelps, & Kitty Whitsite from their share (in a Book kept for that purpoze _ I "
            "also wish my wife to hand to Mr Whitsite my'. Reader's own note: the terminal of "
            "'Ryla[?]' will not resolve between n, u and w and it declined to force a familiar "
            "spelling; it reports the bottom edge cutting descenders."
        ),
        "r0486_20260917_112103": (
            "cowork-fable, controls Bank+mind PASSED: 'ance of the land be rented out anually_ "
            "It is my will that my children share my property equally & that James A, Robert H "
            "and Ryla[n?] D. have One hundred Dollars extra, paid to them by my Executors, pro= "
            "vided they never touch a drop of Intoxicating Spirits, and that they all receive "
            "their share on arriving at maturity, deducting the amount charged to Sarah A "
            "Phelps, & Kitty Whitsite from their share (in a Book kept for that purpose_ I also "
            "wish my wife to hand to Mr Whitsite my'. Reader's own note: reads the terminal as n "
            "but marks it doubtful; it reports the top edge carrying fragments of the line above."
        ),
    },
}

N.append(neg)
write_atomic(P, N)
print("wrote N047 | negatives now:", len(N))
