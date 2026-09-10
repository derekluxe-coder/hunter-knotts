# -*- coding: utf-8 -*-
"""The blind verifier's findings on RT0020, folded in. It caught its planted decoy
(B3: the H 576 certificate reads March Court 1854, not 1864) and then found four real
errors of mine and one thing I had missed entirely. All of them are named on the record.

THE ORCHESTRATOR'S ERRORS, NAMED:
 1. 'Rich[d] Hunter' was written up as one of the persons interest was charged against.
    It is not: it is a RECEIPT line, $1.00, inside the 'Rec[d] of' ditto chain that runs
    from Danl Bogay through corn, hemp brake and the negro girl's hire. The interest line
    that follows it reads 'Interest on money used by him'.
 2. The H 576 block was called arithmetically self-consistent. The equation the record
    relies on does hold (615.68 - 274.83 = 340.85), but the page does not close: the
    credits subtotal is 261.84, commission at 5 per cent is 13.09, and 261.84 + 13.09 is
    274.93, not the 274.83 written. A ten-cent slip by the clerk, now recorded.
 3. 'No heir and no distribution is named on this page' overstated H 576. No distributive
    share is paid and nobody is called an heir - but six persons ARE credited as paid on
    it (Joseph C Letcher, Franklin Taylor, Thomas Wheeler, Mastin Fain & Maria Fain,
    Wm W White) plus the clerk's fee.
 4. The administrator's given name was carried as undecidable, Ma[r/s]tin. It is
    decidable, and the search I claimed to have run had not actually been run on the
    page's own exemplars. The verifier found them: 'Gabriel Masters' at credit 9 gives
    this clerk's identical Ma-s-t cluster, and 'Larken Fain' at credit 26 gives his r as
    a short x-height shouldered letter. The third letter of the name is a full-height
    looped ascender, so it is s. MASTIN HUNTER is adopted and the exhaustion block is
    rewritten - my earlier claim that 'this hand does not distinguish its medial r from
    its medial s in this name' is WITHDRAWN; it does.
 5. NOT SPOTTED BY ME AT ALL: the 1853 in the H 575 heading is a clerical year-slip for
    1854, and three facts on these pages say so - the March Court 1854 confirmation, the
    next entry in the book being January 27 1854, and the 1855 account opening 'To balance
    on settlement January 13th 1854 - $340.85', the identical carried balance. C062 moves
    from OPEN to EXPLAINED.
"""
import json, os

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")

M372 = "media/372_1853_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_H_p575_Mastin_Hunter_admr_debits.jpg"
M373 = "media/373_1854_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_H_p576_balance_and_certificate.jpg"
M374 = "media/374_1855_final_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_I_p237_distributees.jpg"

VER = (" VERIFIER PASS (fresh opus subagent, blind to the record, given only the four page images and "
       "a list of claims with one planted error): the decoy was caught and the corrections below are "
       "its findings, folded in and named. ")

src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
by = {s["id"]: s for s in src}

# --- 372: the Richd Hunter line, and the name --------------------------------------
s = by[M372]
s["caption"] = s["caption"].replace(
    "Debits: cash on hand, the sale bill, receipts of Danl Bogey, corn, a hemp brake, the hire of a "
    "negro girl for 5 1/2 months, and then interest charged on notes - 'Rich[d] Hunter', 'on W[m] "
    "Gibneys note to this date',",
    "Debits: cash on hand, the sale bill, and then a chain of 'Rec[d] of' entries - Danl Bogay, corn, "
    "a hemp brake, the hire of a negro girl for 5 1/2 months, and 'Rich[d] Hunter' $1.00 (a RECEIPT, "
    "not a note: the verifier corrected the first write-up, which had put Richard Hunter among the "
    "persons interest was charged against). Then 'Interest on money used by him' $2.40, and interest "
    "charged on notes - 'on W[m] Gibneys note to this date',")
s["caption"] = s["caption"].replace(
    "The administrator's given name does not settle on the ink: three of the eight readers of "
    "the two headings read Mastin, three read Martin, and two bracket the letter. It is "
    "carried Ma[r/s]tin where it is quoted and neither form is adopted. ",
    "The administrator's given name is MASTIN HUNTER. The eight blind readers of the two headings "
    "split evenly between Mastin and Martin because none of them had been shown an exemplar; the "
    "verifier found two on this very page - 'Gabriel Masters' at credit 9, which gives this clerk's "
    "identical Ma-s-t cluster, and 'Larken Fain' at credit 26, which gives his r as a short "
    "x-height shouldered letter, where the name's third letter is a full-height looped ascender. "
    "Mastin is adopted on those exemplars; the readers' even split is kept on the reading. ")
s["caption"] += (VER + "It also corrected the date: the heading's '1853' is a clerical year-slip for "
                 "1854 (conflict C062, now EXPLAINED) - the same settlement is confirmed at March Court "
                 "1854 on image 373, the next entry in the book is 27 January 1854, and the 1855 "
                 "settlement opens 'To balance on settlement January 13th 1854 - $340.85', the identical "
                 "carried balance. The entry is cited by its recorded date and the slip is named.")

# --- 373: the arithmetic, and who is named -----------------------------------------
s = by[M373]
s["caption"] = s["caption"].replace(
    "Both readers of the block checked the arithmetic on the page itself - "
    "615.68 minus 274.83 is 340.85 exactly - so the three figures corroborate one another.",
    "Both readers of the block checked the balance arithmetic on the page itself - 615.68 minus "
    "274.83 is 340.85 exactly - so those three figures corroborate one another. THE PAGE DOES NOT "
    "OTHERWISE CLOSE, and the first write-up called it self-consistent without checking: the credits "
    "subtotal is 261.84 and the commission at 5 per cent is 13.09, which sum to 274.93, not the "
    "274.83 entered as Total Credits. A ten-cent slip by the clerk, found by the verifier and "
    "recorded, not corrected.")
s["caption"] = s["caption"].replace(
    "NO HEIR AND NO DISTRIBUTION is named on this page: the whole $340.85 stayed in the "
    "administrator's hands until the final settlement of 1855 (image 374). RESEARCH CONTEXT on ahn "
    "64: nobody on the chart is named.",
    "NO DISTRIBUTIVE SHARE is paid on this page and nobody on it is called an heir: the whole "
    "$340.85 stayed in the administrator's hands until the final settlement of 1855 (image 374). "
    "The first write-up said 'no heir and no distribution is NAMED', which overstated it - six "
    "persons are credited as paid on page 576 above the certificate (Joseph C Letcher, Franklin "
    "Taylor, Thomas Wheeler, MASTIN FAIN & MARIA FAIN, Wm W White) besides the clerk's fee, and "
    "Mastin and Maria Fain reappear among the 1855 distributees. RESEARCH CONTEXT on ahn 64: nobody "
    "on the chart is named.")
s["caption"] += (VER + "The accounts are signed A. Wake P.J.J.C.C. and the certificates M. T. Lowry "
                 "C.J.C.C. - two different officers, which the first write-up did not distinguish.")

# --- 374: the name -------------------------------------------------------------------
s = by[M374]
s["caption"] = s["caption"].replace(
    "The administrator's given name does not settle on the ink: three of the eight readers of "
    "the two headings read Mastin, three read Martin, and two bracket the letter. It is "
    "carried Ma[r/s]tin where it is quoted and neither form is adopted. ",
    "The administrator's given name is MASTIN HUNTER, settled on two same-page exemplars in image "
    "372 ('Gabriel Masters', 'Larken Fain') found by the blind verifier; the eight blind readers of "
    "the two headings had no exemplar and split evenly between Mastin and Martin. ")
s["caption"] += (VER + "It read vouchers 1-30 of this page in full and confirms that no Thomas Hunter "
                 "appears anywhere on page 237, not only in the distribution block.")

json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("sources: 372, 373, 374 corrected")

# --- readings: notes + the rewritten exhaustion block -------------------------------
EXH = {
    "same_hand_search": (
        "RUN, AND IT SETTLED THE WORD - the first version of this block said the opposite and is "
        "WITHDRAWN. A blind verifier searching page 575 itself found two exemplars in the same hand: "
        "'Gabriel Masters' at credit 9, which carries the identical Ma-s-t cluster, and 'Larken Fain' "
        "at credit 26, which shows this clerk's medial r as a SHORT x-height shouldered letter. The "
        "third letter of the disputed name is a FULL-HEIGHT LOOPED ASCENDER and therefore cannot be "
        "that r. The same construction appears in the Will Book I hand two years later ('Mastin Fain', "
        "vouchers 19 and 23). MASTIN is adopted. The eight blind readers who split evenly on it had "
        "not been shown a single example of this clerk writing either letter - they were judging their "
        "own model of an r, not the word, which is the same failure the 1848 will's 'son' produced on "
        "7 Sep 2026."),
    "second_instance": (
        "Yes - five instances of the name across the two settlements (H 575 heading, H 575 debit line "
        "'on Ma[r]tin & Pollard Fains', I 237 heading, I 237 distribution vouchers 19 and 23) plus the "
        "two exemplar words above. The blind readers split on every instance of the NAME; the exemplar "
        "words, which are not the name and carry no expectation, do not split."),
    "independent_route": (
        "Still open and still worth running, because an exemplar argument is an inference from "
        "letterforms and a second hand would be proof: the Jessamine County Court order appointing him "
        "administrator of Nathan Hunter decd (county order books, c. 1852), his own marriage bond, or "
        "the 1850/1860 census of Jessamine County, any of which gives the name in a different hand or "
        "in print. NOTHING IN THIS RECORD DEPENDS ON IT: the name is the administrator's, not a chart "
        "person's, and negative N046 turns on the DISTRIBUTEES, among whom there is no Thomas Hunter "
        "under either spelling."),
}

rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
n = 0
for r in rd:
    rid = r.get("reading_id", "")
    if rid in ("NH1853-H575-heading", "NH1855-I237-heading",
               "NH1853-H575-hunter-debits", "NH1855-I237-distribution"):
        r["exhausted"] = EXH
        n += 1
    if rid == "NH1853-H575-heading":
        r["note"] += (" VERIFIER (blind, opus): the year is a CLERICAL SLIP for 1854, on three facts "
                      "on these pages - the March Court 1854 confirmation, the next entry in the book "
                      "dated 27 January 1854, and the 1855 account opening 'To balance on settlement "
                      "January 13th 1854 - $340.85'. C062 is EXPLAINED, not left open. The "
                      "administrator's name is settled as MASTIN on same-page exemplars (see the "
                      "exhaustion block); the readers' even 4-4 split stands as recorded.")
    if rid == "NH1853-H575-hunter-debits":
        r["note"] += (" VERIFIER CORRECTION, and it is the orchestrator's error: 'Rich[d] Hunter' is "
                      "NOT one of the persons interest was charged against. It is a RECEIPT line of "
                      "$1.00 inside the 'Rec[d] of' ditto chain; the interest run begins on the "
                      "following line with 'Interest on money used by him'. The write-up that put "
                      "Richard Hunter among the note-debtors is withdrawn. The Hunters actually "
                      "charged with interest are Nathan, Mildred & Atha, and Emily & Atha.")
    if rid == "NH1854-H576-balance":
        r["note"] += (" VERIFIER CORRECTION: the claim that the block is arithmetically "
                      "self-consistent is WITHDRAWN as overstated. 615.68 - 274.83 = 340.85 does hold. "
                      "But the credits subtotal on the page is 261.84 and the 5 per cent commission "
                      "13.09, which sum to 274.93, not the 274.83 written as Total Credits - a "
                      "ten-cent slip by the clerk. Recorded as written; not corrected. The same layout "
                      "on Will Book I 238 adds correctly (321.96 + 16.09 = 338.05).")
    if rid == "NH1855-I237-distribution":
        r["note"] += (" VERIFIER: read vouchers 1-30 of page 237 in full and confirms no Thomas Hunter "
                      "anywhere on the page. 'Amount of Credits carried over' is a COLUMN BREAK, not "
                      "the end of the account - vouchers 26-30 (J W Cobb, Mastin Hunter, John Robards "
                      "x3) follow on the same page and were not read blind.")
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("readings: exhaustion block rewritten on", n, "; verifier notes added")

# --- C062 EXPLAINED ------------------------------------------------------------------
con = json.load(open(os.path.join(REC, "conflicts.json"), encoding="utf-8"))
for c in con:
    if c.get("conflict_id") == "C062":
        c["status"] = "EXPLAINED"
        c["resolution"] = (
            "A CLERICAL YEAR-SLIP BY THE CLERK. The heading is written 'January 13 1853' and four "
            "blind readers read it so; the settlement it heads was nonetheless made in January 1854. "
            "Three facts on the pages themselves settle it, all found by the blind verifier: (1) the "
            "clerk's certificate on page 576 confirms this settlement at MARCH COURT 1854 after it lay "
            "over ONE court, which places its return in January 1854, not January 1853; (2) the next "
            "entry recorded in the book is dated 27 JANUARY 1854, so the volume is running "
            "chronologically through this opening; (3) the final settlement of 1855 on Will Book I 237 "
            "opens 'To balance on settlement JANUARY 13TH 1854 - $340.85', quoting the same day and "
            "month and the identical carried balance. The entry is cited by its recorded date with the "
            "slip named. STILL OWED: (1) and (3) were read by the verifier at magnification, not by two "
            "blind readers under controls, so they are corroboration on the record and not registered "
            "readings; the I 237 balance line is the cheapest blind read on this route.")
json.dump(con, open(os.path.join(REC, "conflicts.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("C062 -> EXPLAINED")

# --- N046: the name, and what the verifier added -------------------------------------
neg = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
for x in neg:
    if x.get("negative_id") == "N046":
        x["result"] = x["result"].replace("MA[R/S]TIN HUNTER", "MASTIN HUNTER")
        x["result"] = x["result"].replace("MA[R/S]TIN FAIN", "MASTIN FAIN")
        x["result"] = x["result"].replace("Ma[r/s]tin", "Mastin")
        x["what_was_found"] = x["what_was_found"].replace("MA[R/S]TIN HUNTER", "MASTIN HUNTER")
        x["what_was_found"] = x["what_was_found"].replace("MA[R/S]TIN FAIN", "MASTIN FAIN")
        x["what_was_found"] = x["what_was_found"].replace("Ma[r/s]tin", "Mastin").replace("Ma[r]tin", "Mastin")
        x["what_this_bounds"] += (
            " STRENGTHENED AFTER THE VERIFIER PASS: a fresh blind verifier, given only the four page "
            "images, read vouchers 1-30 of Will Book I 237 in full and every debit and credit line of "
            "Will Book H 575, and reports no Thomas Hunter on either page at all - not merely outside "
            "the seven blind-read regions. That is a second, independent look over the parts this "
            "negative does not claim, and it agrees; it is recorded as corroboration, not as a "
            "controlled reading, because it was not run under the blind-folder protocol.")
json.dump(neg, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("N046 updated")
