# -*- coding: utf-8 -*-
"""N046 - RT0020's computed negative, and C062, the settlement's own date conflict."""
import json, os

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")

M372 = "media/372_1853_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_H_p575_Mastin_Hunter_admr_debits.jpg"
M373 = "media/373_1854_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_H_p576_balance_and_certificate.jpg"
M374 = "media/374_1855_final_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_I_p237_distributees.jpg"
M375 = "media/375_1855_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_I_p238_close_certificate.jpg"

UNITS = {
 "H575-heading":       (M372, "scratch/jess_pr_HI_img330.jpg", [2370, 120, 2361, 290], "nh1854-h575-heading"),
 "H575-hunter-debits": (M372, "scratch/jess_pr_HI_img330.jpg", [2600, 880, 2131, 660], "nh1854-h575-hunter-debits"),
 "H576-balance":       (M373, "scratch/jess_pr_HI_img331.jpg", [520, 630, 2010, 300], "nh1854-h576-balance"),
 "H576-certificate":   (M373, "scratch/jess_pr_HI_img331.jpg", [500, 930, 2030, 590], "nh1854-h576-certificate"),
 "I237-heading":       (M374, "scratch/jess_pr_HI_img492.jpg", [2900, 830, 2312, 290], "nh1855-i237-heading"),
 "I237-distribution":  (M374, "scratch/jess_pr_HI_img492.jpg", [2900, 2250, 2312, 1010], "nh1855-i237-distribution"),
 "I238-certificate":   (M375, "scratch/jess_pr_HI_img493.jpg", [620, 700, 2080, 610], "nh1855-i238-certificate"),
}


def main():
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
    by_target = {}
    for r in runs:
        if r["run_id"].startswith(("nh1854", "nh1855")) and r.get("controls_ok"):
            by_target.setdefault(r["target_id"], []).append(r)

    units, answers = {}, {}
    for name, (mid, img, roi, tid) in UNITS.items():
        rs = by_target.get(tid, [])
        readers = {r["reader"] for r in rs}
        assert len(rs) == 4 and readers == {"cowork-opus", "cowork-fable"}, (name, len(rs), readers)
        units[name] = {"status": "read", "image": img, "evidence_file": mid, "roi": roi,
                       "read_by": [r["run_id"] for r in rs]}
        for r in rs:
            answers[r["run_id"]] = r.get("answer")

    neg = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
    assert not any(n.get("negative_id") == "N046" for n in neg)

    neg.append({
        "negative_id": "N046",
        "date": "2026-09-09",
        "searched_for": (
            "A THOMAS HUNTER (ahn 64, b. c. 1800 Jessamine County) among the persons who took a share of the "
            "estate of NATHAN HUNTER decd of Jessamine County, Kentucky - the third and last Jessamine Hunter "
            "estate the General Index to Wills letter H (image 349) cites, and the only one of the three whose "
            "settlements actually distribute the personalty among named heirs. This is route RT0020 worked to "
            "its own confirm/kill condition."),
        "where": (
            "Ancestry collection 9066, browse Jessamine County will books H-I, media 004818852: frame 330 "
            "(pages 574-575) and frame 331 (pages 576-577) for the first settlement, frame 492 (pages 236-237) "
            "and frame 493 (pages 238-239) for the final settlement. All four frames were captured 8 Sep 2026 "
            "15:23-15:26 ET, after RT0020 was written at 15:18:59 ET (check P). The registered images are "
            "byte-identical copies of the captures the engine runs were made on. Each of the seven units below "
            "was read BLIND by cowork-opus AND cowork-fable in TWO independent rounds - 28 runs, 84 controls, "
            "84 passed, none void - and each was logged through look.py at twice native resolution."),
        "result": (
            "[STRONG: 7/7 units read by two strong readers] The estate of Nathan Hunter decd was administered "
            "by MA[R/S]TIN HUNTER and settled twice. The first settlement (Will Book H 575-576, dated 13 January "
            "1853 in its heading and confirmed March Court 1854) charges the administrator with $615.68 and "
            "credits him $274.83, leaving $340.85 in his hands and distributing nothing. The final settlement "
            "(Will Book I 237-238, 27 September 1855, confirmed November Court 1855) spends that balance, and "
            "from voucher 15 the clerk heads the credits 'DISTRIBUTED TO'. The distributees, in the order "
            "written, are: R C FAIN, WM GIBNEY, JOHN BURDINE, ATHA HUNTER, MA[R/S]TIN FAIN, R C FAIN, WM HUNTER, "
            "JOHN BURDINE, MA[R/S]TIN FAIN, JOHN COBB, WM GIBNEY. All four blind readers of that block give the "
            "same eleven lines in the same order with the same voucher numbers. "
            "** NO THOMAS HUNTER IS AMONG THE DISTRIBUTEES OF NATHAN HUNTER'S ESTATE, AND NO THOMAS HUNTER IS "
            "NAMED ANYWHERE IN THE SEVEN READ UNITS. ** RT0020's kill condition - 'both settlement pages are "
            "captured and read and enumerate the distributees without a Thomas among them' - is met on its own "
            "terms. WHAT THAT DOES AND DOES NOT ESTABLISH: this closes Nathan Hunter as a candidate father for "
            "ahn 64 only so far as a distribution can. A child already advanced in the parent's lifetime, or "
            "dead before 1855 leaving no heir who claimed, would not appear; and a distribution names the "
            "persons who received money, not the relationship by which they received it - the page never says "
            "'son', 'daughter' or 'heir of'. Nothing is written to the chart."),
        "what_was_found": (
            "The Jessamine Hunter family this route adds, none of them on the chart: NATHAN HUNTER (d. by "
            "January 1853); MA[R/S]TIN HUNTER, his administrator; ATHA HUNTER, who took much the largest share "
            "($113.00) and is also charged with interest on two notes in the 1853 debits, jointly with MILDRED "
            "and with EMILY; WM HUNTER; RICH[AR]D HUNTER; MILDRED HUNTER; EMILY HUNTER; and a second NATHAN "
            "HUNTER charged with interest jointly with [S/L] Lands. The non-Hunter distributees - R C FAIN, "
            "MA[R/S]TIN FAIN, WM GIBNEY, JOHN BURDINE, JOHN COBB - are the shape a list of sons-in-law or "
            "assignees takes, and MA[R/S]TIN FAIN shares a given name with the administrator. A[n] "
            "'Ma[r]tin & Pollard Fain' note is charged in the 1853 debits, so the Fains were already bound to "
            "this estate before the distribution. The clerk M. T. Lowry signs both certificates, as he does in "
            "the Samuel Hunter (N044) and Moses Hunter records."),
        "what_this_bounds": (
            "Only the seven regions enumerated in coverage.units - the two entry headings, the lower debit "
            "block of H 575, the balance block and certificate of H 576, the distribution block of I 237 and "
            "the certificate of I 238. NOT read blind and NOT claimed: the credits column of H 575 (vouchers "
            "1-28, fee bills and creditors' receipts), the first six debit lines of H 575, the upper credit "
            "vouchers of H 576, vouchers 1-14 and 26-30 of I 237, the fee and commission lines at the top of "
            "I 238, and the facing pages 574, 577, 236 and 239. It says nothing about the appraisement at "
            "H 380 or the sale bill at H 382 that the same index cites for this estate; neither is read. A "
            "Thomas Hunter appearing in those unread parts as a creditor or a buyer would not contradict this "
            "negative, which is about the DISTRIBUTEES."),
        "source_ids": [M372, M373, M374, M375],
        "route_id": "RT0020",
        "closes_slot": None,
        "reopen_when": [
            "the appraisement (Will Book H 380) or sale bill (H 382) of Nathan Hunter's estate names a Thomas Hunter as appraiser, buyer or creditor",
            "a division, dower allotment or suit for this estate is found in the Jessamine deed books or circuit court papers and enumerates the heirs by relationship rather than by receipt",
            "the identity of ATHA HUNTER - who took $113.00 against everyone else's $3 to $40, and who is charged jointly with Mildred and with Emily in the 1853 debits - is established, since a much larger share usually marks a widow's or an eldest son's portion and would fix the shape of the family",
            "the marriage of a Fain, Gibney, Burdine or Cobb to a Hunter daughter of this family is found in the Jessamine County marriage bonds, which would identify the female line and show whether the eleven receipts cover every child",
            "Ma[r/s]tin Hunter's own record (his marriage bond, his estate, or a census entry) shows his relationship to Nathan Hunter and to the other Hunters named here",
        ],
        "coverage": {
            "kind": "images",
            "unit": ("one blind-read region of a settlement entry of the estate of Nathan Hunter decd, on a "
                     "frame of Ancestry 9066 media 004818852 (Jessamine will books H-I); roi = the region in "
                     "native pixels that was put in front of both strong readers. Seven regions are enumerated "
                     "and nothing outside them is claimed. No page range is declared: the search is the two "
                     "settlement entries the General Index cites, with their continuations, not a sweep."),
            "units": units,
        },
        "engine_answers": answers,
    })
    json.dump(neg, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("negatives ->", len(neg), "N046 added with", len(units), "units")

    con = json.load(open(os.path.join(REC, "conflicts.json"), encoding="utf-8"))
    assert not any(c.get("conflict_id") == "C062" for c in con)
    con.append({
        "conflict_id": "C062",
        "status": "OPEN",
        "severity": "low",
        "subject_ahn": 64,
        "subject_name": "Thomas Hunter (research context: the Nathan Hunter estate, Jessamine County)",
        "question": ("Was the first settlement of Nathan Hunter's estate made on 13 January 1853 or 13 January "
                     "1854? The entry's own heading and the clerk's certificate two pages later do not agree."),
        "positions": [
            {"claim": "13 January 1853",
             "support": ("Will Book H 575, the heading of the entry (image 372, reading NH1853-H575-heading): "
                         "'January 13 1853'. Four blind readers in two rounds, all controls passed, none "
                         "uncertain; two of them said explicitly that the final digit is a 3 and is neither a "
                         "2 nor a 5, comparing it with the 5 beside it."),
             "type": "the entry's own date line"},
            {"claim": "13 January 1854",
             "support": ("Will Book H 576, the clerk's certificate closing the same settlement (image 373, "
                         "reading NH1854-H576-certificate): 'Jessamine County Court Sct MARCH COURT 1854 ... "
                         "the foregoing settlement with the adm[r] of Nathan Hunter dec[d] having been returned "
                         "& laid over ONE COURT for exceptions'. Both round-2 readers give 1854, one at high "
                         "confidence. A settlement laid over one court and confirmed in March 1854 was returned "
                         "in January 1854, not January 1853. The debit line of the 1855 settlement on Will Book "
                         "I 237 refers back to 'balance on settlement January 13th 1854' - but that line is the "
                         "orchestrator's screen read and has NOT been read blind, so it is named here as a lead "
                         "and carries no weight until it is."),
             "type": "the clerk's certificate on the same settlement"},
        ],
        "evidence": [M372, M373, M374],
        "resolves_if": ("The debit line at the head of the Will Book I 237 credits - 'To balance on settlement "
                        "January 13th 18__' - is read blind by two strong readers. It restates the first "
                        "settlement's date from the clerk's own record and will decide it. That region was not "
                        "among the seven read this session and is the cheapest next read on this route."),
        "note": ("Nothing on the chart turns on this. It is recorded because the two readings are both from "
                 "blind readers who were certain, on the same document, and a date carried in prose without "
                 "the disagreement being visible would be the record smoothing itself."),
    })
    json.dump(con, open(os.path.join(REC, "conflicts.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("conflicts ->", len(con), "C062 added")


main()
