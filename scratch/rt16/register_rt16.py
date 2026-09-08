# -*- coding: utf-8 -*-
"""8 Sep 2026, 03:30-05:00 ET - RT0016 worked to its own kill condition (session of 8 Sep, day).

  365  Jessamine Co. KY Will Book H pp. 107-108 (frame 87): the INTERIM account of Samuel R. Hunter,
       admr of Samuel Hunter decd, 25 Mar 1850, confirmed May Court 1850 - creditors only, no heirs
  366  Will Book H pp. 327-328 (frame 204): the FINAL settlement, 4 Nov 1851 - the DISTRIBUTION:
       Daniel Hunter, Archibald Goin, Harrison Posey, Enoch Hunter, Jesse Hunter, $33 each
  367  Will Book H pp. 329-330 (frame 205): the balance line and the December Court 1851 certificate
                                                                route RT0016 (written 7 Sep 21:37 ET)
Fourteen blind engine runs (7 targets x cowork-opus + cowork-fable), every control passed, every
target with two strong votes. Negative N044 computed from them. Route RT0018 (the heirs' land deed)
written by tools/route.py in the same job, BEFORE any capture.
"""
import json, os, sys, hashlib, shutil
from PIL import Image
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None

M365 = "media/365_1850_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p108_admr_account.jpg"
M366 = "media/366_1851_final_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p328_distributees.jpg"
M367 = "media/367_1851_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p329_certificate.jpg"
SRCFILE = {M365: r"scratch\jess_pr_HI_img087.jpg", M366: r"scratch\jess_pr_HI_img204.jpg", M367: r"scratch\jess_pr_HI_img205.jpg"}
CAPTURED = {M365: "2026-09-08T03:31:43", M366: "2026-09-08T03:35:05", M367: "2026-09-08T03:35:56"}
FRAME = {M365: 87, M366: 204, M367: 205}
VIEW = "https://www.ancestry.com/imageviewer/collections/9066/images/004818852_{:05d}"
RUNS = {
 "h328-heading": ["sh1851-h328-heading__cowork-opus__20260908_034351", "sh1851-h328-heading__cowork-fable__20260908_034354"],
 "h328-debits":  ["sh1851-h328-debits__cowork-opus__20260908_034356", "sh1851-h328-debits__cowork-fable__20260908_034358"],
 "h328-credits": ["sh1851-h328-credits__cowork-opus__20260908_034401", "sh1851-h328-credits__cowork-fable__20260908_034403"],
 "h329-cert":    ["sh1851-h329-certificate__cowork-opus__20260908_034405", "sh1851-h329-certificate__cowork-fable__20260908_034408"],
 "h108-heading": ["sh1850-h108-heading__cowork-opus__20260908_034411", "sh1850-h108-heading__cowork-fable__20260908_034413"],
 "h108-account": ["sh1850-h108-account__cowork-opus__20260908_034415", "sh1850-h108-account__cowork-fable__20260908_034418"],
 "h108-certs":   ["sh1850-h108-certificates__cowork-opus__20260908_034421", "sh1850-h108-certificates__cowork-fable__20260908_034423"],
}

def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]

def add_media(mid):
    name = mid.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE[mid]); dst = os.path.join(WS, "snap", "main", "media", name)
    assert os.path.exists(src), src
    shutil.copyfile(src, dst)
    assert sha16(src) == sha16(dst), "copy differs from the capture the readers saw"
    im = Image.open(dst); w, h = im.size
    t = im.copy(); t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return sha16(dst), (w, h)

def main():
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
    byid = {r["run_id"]: r for r in runs}
    for k, ids in RUNS.items():
        for rid in ids:
            r = byid.get(rid); assert r and r.get("status") == "OK" and r.get("controls_ok"), (k, rid, r and r.get("status"))
    print("engine ledger: 14 runs OK, controls passed")
    idmap = json.load(open(os.path.join(REC, "idmap.json"), encoding="utf-8"))
    P64 = idmap["by_ahn"]["64"]; print("ahn 64 ->", P64)
    src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    for m in (M365, M366, M367):
        assert not any(s.get("id") == m for s in src), m
    sha, dims = {}, {}
    for m in (M365, M366, M367):
        sha[m], dims[m] = add_media(m); print("media", m[:40], sha[m], dims[m])

    HOW = ("CAPTURED 8 Sep 2026 {t} ET at native resolution (research browser, tile capture, scratch/night2/rb_batch.py) "
           "from Ancestry collection 9066 browse, Jessamine County will books H-I (media 004818852), frame {f} - under "
           "route RT0016, written 7 Sep 2026 21:37 ET, BEFORE the capture (check P). The frame bracket (86-89, 203-206) "
           "was sampled to fix the page numbers; the page numbers on the frames settle them. Every quoted region below "
           "was read BLIND by cowork-opus AND cowork-fable with three same-hand word controls each; all controls passed "
           "(engine ledger). ")
    src.append({
        "id": M365, "image": M365, "thumb": "mediacat/365_t.jpg", "on_server": True,
        "route_id": "RT0016", "captured": CAPTURED[M365],
        "caption": (HOW.format(t="03:31", f=87) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK H, pages 107-108: on page 108 "
            "the INTERIM ACCOUNT of the estate of SAMUEL HUNTER decd - 'The following settlement was this day made with "
            "Samuel R Hunter admr of the estate of Samuel Hunter decd'. Debits: the sale bill $271.89 3/4 and a note on "
            "A A Miller/Millen $13.71; credits: nine creditors paid (John Bryant's medical bill, Moseley & Co, J C "
            "Christopher, Isaac Sparks, Wallers, Masters & Hendrix, Anthony Phelps, Dudley Portwood, David Arm-a) and "
            "the commissioners' fees, $109.84; 5 per cent commission $5.49; balance in the administrator's hands "
            "$170.27 3/4. Commissioners Wm Scott and H C Huggins, 25 Mar 1850; confirmed by Daniel B Price, clerk, May "
            "Court 1850. RESEARCH CONTEXT on ahn 64 (Thomas Hunter): the page names NO heir and no Hunter but the "
            "administrator, SAMUEL R. HUNTER - the first record of him in this project. The estate of Samuel Hunter "
            "Senior was administered, not executed: his will of 29 Nov 1848 (media/364) named no executor that "
            "qualified. Creditor surnames are carried as each reader read them where the two differ (Moseley/Maselay, "
            "Millen/Miller, Christophen/Christopher); none is a Hunter and none bears on the question."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 87; viewer " + VIEW.format(87) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book H, p. 108, settlement of Samuel R. Hunter, administrator of "
            "Samuel Hunter deceased, 25 March 1850, confirmed May Court 1850; Ancestry collection 9066, Jessamine County "
            "will books H-I, image 87 (frame 87 = pp. 107-108); captured 8 Sep 2026 after the route line was written."),
        "transcription": ("The following settlement was this day made with Samuel / R Hunter admrs of the estate of Samuel "
            "Hunter decd - / Admr Dr / To amt of sale Bill $271 89 3/4 / \" amt of Note on A A Mille[n/r], 13,71$ 13 71 / "
            "Contra Cr / By John Bryant medical bill No 1 9 00 / \" Saml [N/H] Moseley & Co acct Rect 2 3 20 / \" J C "
            "Christophe[n/r] Rect 3 3 00 / \" Isaac Sparks Curding acct & Rect 4 3 97 / \" [J/P] & J Wallers acct & Rect 5 "
            "18 00 / \" Masters & Hendrix acct & Rect 6 1 37 / \" Anthony Phelps acct 7 2 50 / \" Dudlay Portwood acct & "
            "Rect 8 5 27 / \" David Arm[-]a Rect for note & Int 9 60 53 / \" 2 Comrs fees for this settlement 3 00 / $285 "
            "6[3]3/4 | 109 84 / By 5 pr Cent on $109,84 Cts 5 49 / \" Deduct disbursments 115 33 | 115 33 / Balance in "
            "Admr hands - $170 27 3/4 / Jessamine County Sct / We Certify that the foregoing settlement is correctly made "
            "to the / best of our Knowledge & belief - Given under our hand this / 25th day of March 1850 - Wm Scott } "
            "Comrs / H C Huggins } / Jessamine County Sct May Court 1850 / I Daniel B Price Clerk of the County Court for "
            "the County afsd / do Certify that the foregoing settlement with the Admr of / Saml Hunter decd having laid over "
            "one Court, and no exceptions / being taken thereto, was at this term approved & Confirmed / and ordered by the "
            "Court to be recorded - Which is done - / Att Dan B Price, C J C C   [Every line above lies inside a region "
            "read blind by two strong readers; brackets carry the readers' two forms where they differ. The debit total's "
            "cents are written 63 3/4 by both readers where the arithmetic gives 60 3/4; carried as read.]"),
        "people": [{"id": P64, "basis": "context"}],
    })
    src.append({
        "id": M366, "image": M366, "thumb": "mediacat/366_t.jpg", "on_server": True,
        "route_id": "RT0016", "captured": CAPTURED[M366],
        "caption": (HOW.format(t="03:35", f=204) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK H, pages 327-328: on the lower "
            "half of page 328 the FINAL SETTLEMENT of the estate of SAMUEL HUNTER decd, 4 Nov 1851 - THE RECORD RT0016 WAS "
            "WRITTEN FOR. 'Samuel R. Hunter admr of Samuel Hunter decd this day made application to settle his accounts "
            "of the said administration and there being NO PERSON RESIDENT IN THIS COUNTY to be summoned as interested in "
            "the Estate of the decedent'. Debit: the balance of the 25 Mar 1850 settlement, $170.27 3/4. Credits: 'By "
            "distributed to DANIEL HUNTER Vouch No 1 $33.00; ARCHIBALD GOIN 2 $33.00; HARRISON POSEY 3 $33.00; ENOCH "
            "HUNTER 4 $33.00; JESSE (written Jessa) HUNTER 5 $33.00'; clerk's fee bill $0.89; the administrator's fee "
            "$1.50; a struck-through commission line; 5 per cent commission on $167.39 = $8.36 3/4; total $175.75 3/4. "
            "Both blind readers give the same five distributees, the same amounts and the same voucher sequence. NO "
            "THOMAS HUNTER IS AMONG THE DISTRIBUTEES (negative N044 carries the coverage). The five received equal "
            "shares of the personalty, which the will of 29 Nov 1848 (media/364) left 'Equally divided amongst the "
            "other Children' - the children other than the three women given the home place for life. Goin and Posey "
            "are not Hunters and are, by the ordinary reading of such a list, sons-in-law or assignees; nothing on the "
            "page says which. The administrator took no $33 share on this page. WHAT THIS DOES NOT SETTLE: the will "
            "says some children had already received more than others and were to be 'placed on an Equallity' at the "
            "final settlement, so a son fully advanced in his father's lifetime could be absent from a $33-each "
            "distribution; and the LAND was to be sold only after the deaths of Nancy Gib-, Mary and Hannah Hunter, so "
            "the deed or suit that sold it (route RT0018) is the record that names every child. RESEARCH CONTEXT on "
            "ahn 64: nobody on the chart is named here. The upper half of the page and page 327 are the sale bill of "
            "James Marrs, certified December Court 1851 - not read blind, not claimed."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 204; viewer " + VIEW.format(204) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book H, p. 328, final settlement of Samuel R. Hunter, administrator "
            "of Samuel Hunter deceased, 4 November 1851, continued on p. 329 and confirmed December Court 1851; Ancestry "
            "collection 9066, Jessamine County will books H-I, image 204 (frame 204 = pp. 327-328); captured 8 Sep 2026 "
            "after the route line was written."),
        "transcription": ("Novr 4th 1851. = Samuel R. Hunter Admr of Samuel / Hunter decd this day made application to "
            "settle / his accounts of the said administration and there being / no person resident in this County to be "
            "summoned / as interested in the Estate of the decedant: / . The said accounts a[re] settled & stated as "
            "follows: / Debits: [$ c $ c] / To Amount of ballance On Settlement made / by Commissioners March 25th 1850. "
            "| 170 | 27 3/4 / Credits: / By distributed to Daniel Hunter Vouchr No [1/7]. | 33 | 00 / \" Archibald Goin 2 "
            "| 33 | 00 / \" Harrison Posey 3 | 33 | 00 / \" Enoch Hunter 4 | 33 | 00 / \" Jessa Hunter 5 | 33 | 00 / \" "
            "Clerks Fee Bill 6 | | 89 / My fee for this Settlement.(paid) 7 | 1 | 50 / [struck through: By 5 percent "
            "Commissioners 167.39] $167. | 39 / \" 5 per Cent Commission on $167.39 | 8 | 36 3/4 / [total] $175. | 75 3/4   "
            "[Every line above lies inside a region read blind by two strong readers. The middle initial is read R by "
            "both, one marking it uncertain; the surname Goin is read G-o-i-n by one reader, who cannot exclude a J or S "
            "capital, and with one extra short stroke (Goein) by the other; the fifth given name is written with a long s "
            "and a final a, Jessa, by both; the voucher numeral after Daniel Hunter is read 1 by the two readers of the "
            "credits crop and 7 by the two readers of the debits crop - vouchers 2 to 7 follow it in order.]"),
        "people": [{"id": P64, "basis": "context"}],
    })
    src.append({
        "id": M367, "image": M367, "thumb": "mediacat/367_t.jpg", "on_server": True,
        "route_id": "RT0016", "captured": CAPTURED[M367],
        "caption": (HOW.format(t="03:35", f=205) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK H, pages 329-330: the top of "
            "page 329 finishes the Samuel Hunter settlement begun on page 328 (media/366): 'The Debits deducted from the "
            "Credits leaves the ballance in favor of the admr. of $5:48 - A. Wake P.J.J.C.C.' and the clerk's certificate, "
            "'State of Kentucky, Jessamine County Court Sct: December Court 1851. I certify that the foregoing Settlement "
            "with the Admr. of Saml. Hunter decd. having laid over One Court for exceptions and none being taken was at "
            "this Court approved Confirmed and Ordered to record which with this Certificate is duly recorded in my Office "
            "- M. T. Lowry C.J.C.C.' It fixes the settlement as the FINAL one, approved December Court 1851, and closes "
            "the administrator's account. No heir is named on this page. RESEARCH CONTEXT on ahn 64. The rest of the "
            "opening (the Cassell executors' settlement, page 330's appraisement) is not read blind and not claimed."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 205; viewer " + VIEW.format(205) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book H, p. 329, conclusion and certificate of the final settlement "
            "of Samuel R. Hunter, administrator of Samuel Hunter deceased, December Court 1851; Ancestry collection 9066, "
            "Jessamine County will books H-I, image 205 (frame 205 = pp. 329-330); captured 8 Sep 2026 after the route "
            "line was written."),
        "transcription": ("329. The Debits deducted from the Credits leaves the ballance of / in favor of the admr. of "
            "$5:48 / A. Wake P.J.J.C.C. / State of Kentuc[k]ey / Jessamine County Court Sct: December Court 1851. / I "
            "certify that the foregoing Settlement with the Admr. of Saml. Hu= / nter decd. having laid over One Court for "
            "exceptions and none being taken / was at this Court approved Confirmed and Ordered to reccord which with / "
            "this Certificate is duly recorded in my Office / M. T. Lowry C.J.C.C.   [Read blind by two strong readers; "
            "'Kentuckey' is read with a k by one reader and an h-form by the other; the word before 'laid' is read "
            "'having' by one reader and left open on its strokes by the other.]"),
        "people": [{"id": P64, "basis": "context"}],
    })
    json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("sources ->", len(src))

    pers = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
    hit = 0
    for p in pers:
        if p.get("ahn") and p["ahn"][0] == 64:
            p["source_ids"] = sorted(set((p.get("source_ids") or []) + [M365, M366, M367])); hit += 1
    assert hit == 1, hit
    json.dump(pers, open(os.path.join(REC, "persons.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("persons -> ahn 64 carries 365-367 as context")

    rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
    def R(rid, mid, region, scale, text, note, targets, exhausted=None):
        w, h = dims[mid]; x, y, ww, hh = region
        e = {"reading_id": rid, "image": mid, "image_sha256": sha[mid],
             "box_fractional": [round(x/w, 4), round(y/h, 4), round((x+ww)/w, 4), round((y+hh)/h, 4)],
             "scale": scale, "text_read": text, "note": note, "hand": "handwritten", "engine_targets": targets}
        if exhausted:
            e["exhausted"] = exhausted
        rd.append(e)
    TWO = "cowork-opus and cowork-fable, three same-hand word controls each, all passed. "
    R("SH1851-H328-heading", M366, [2540, 2360, 2100, 350], 2,
      ("Novr 4th 1851. = Samuel R. Hunter Admr of Samuel / Hunter decd this day made application to settle / his "
       "accounts of the said administration and there being / no person resident in this County to be summoned / as "
       "interested in the Estate of the decedant: / . The said accounts a[re] settled & stated as follows: / Debits:"),
      (TWO + "Agreed on every word of the five sentence lines; one reader marks the middle initial R as uncertain (K or "
       "B not excluded), the other reads R. The verb of the sixth line is read 'and' by one and 'ard' (strokes; context "
       "'are') by the other; the two readers of the overlapping debits crop read it 'and' and 'are'. 'decedant' as "
       "written by both."), ["sh1851-h328-heading"])
    R("SH1851-H328-debits", M366, [2540, 2690, 2100, 270], 2,
      ("To Amount of ballance On Settlement made / by Commissioners March 25th 1850. | 170 | 27 3/4 / Credits: / By "
       "distributed to Daniel Hunter Vouchr No [1/7]. | 33 | 00"),
      (TWO + "Agreed on every word and figure, including 'Daniel Hunter' and 'distributed', except the voucher numeral "
       "after Daniel Hunter, which both readers of this crop read 7 and both readers of the credits crop read 1 (the "
       "glyph carries a flagged top like this clerk's 7; vouchers 2 to 7 follow in order). 'ballance' is read with a "
       "terminal e by one and a terminal d by the other. The clipped first line of the crop belongs to the heading "
       "reading."), ["sh1851-h328-debits"],
      {"same_hand_search": ("Same page, same clerk: the 7 of 'My fee for this Settlement 7' has an arched top and a long "
                            "diagonal; the 1 of '1850' and of '1 50' also carries a flagged top. The glyph after 'No' "
                            "matches both forms; no other instance of a voucher '1' on the opening."),
       "second_instance": "The numeral occurs once; the voucher column continues 2, 3, 4, 5, 6, 7 on the following lines.",
       "independent_route": ("Immaterial to RT0016: the question is which persons are named as distributees, not the "
                             "voucher number of the first; the sequence that follows fixes it as the first voucher.")})
    R("SH1851-H328-credits", M366, [2540, 2950, 2100, 690], 2,
      ("By distributed to Daniel Hunter Vouchr No [1/7]. | 33 | 00 / \" Archibald Goin 2 | 33 | 00 / \" Harrison Posey 3 "
       "| 33 | 00 / \" Enoch Hunter 4 | 33 | 00 / \" Jessa Hunter 5 | 33 | 00 / \" Clerks Fee Bill 6 | | 89 / My fee for "
       "this Settlement.(paid) 7 | 1 | 50 / [struck through: By 5 percent Commissioners 167.39] $167. | 39 / \" 5 per Cent "
       "Commission on $167.39 | 8 | 36 3/4 / [total] $175. | 75 3/4"),
      (TWO + "THE DISTRIBUTION LIST. Both readers give the same five names in the same order with the same amounts: "
       "Daniel Hunter, Archibald Goin, Harrison Posey, Enoch Hunter, Jessa Hunter, $33.00 each. On 'Goin' one reader "
       "reads the capital as G with J or S constructible from the strokes and the body o-i-n unambiguous; the other reads "
       "the capital G and notes one extra short stroke between o and i (Goein, or Goin with a redundant connector). On "
       "the fifth given name both read a long-s ligature and a final a (Jessa), neither excluding Jesse. The struck line "
       "and the totals are agreed. Both readers checked the arithmetic unprompted: 5 x 33.00 + 0.89 + 1.50 = 167.39, "
       "and 167.39 + 8.36 3/4 = 175.75 3/4, as written."), ["sh1851-h328-credits"],
      {"same_hand_search": ("Same clerk, same opening (pp. 327-329): no other Goin on the opening; the clerk's G is "
                            "compared by both readers against his J in 'John', 'Jessa' and 'Jessamine' and his S in "
                            "'Settlement' - the readers still split on the capital while agreeing on o-i-n."),
       "second_instance": "Archibald Goin is named once in this settlement; no second instance on pp. 327-329.",
       "independent_route": ("The surname of the second distributee does not bear on RT0016 (a Thomas Hunter is absent "
                             "whichever way it is read). Goin's relation to the family is the question RT0018 (the heirs' "
                             "deed) and a Jessamine marriage bond Goin x Hunter would settle.")})
    R("SH1851-H329-certificate", M367, [380, 150, 2220, 720], 2,
      ("329. The Debits deducted from the Credits leaves the ballance of / in favor of the admr. of $5:48 / A. Wake "
       "P.J.J.C.C. / State of Kentuc[k]ey / Jessamine County Court Sct: December Court 1851. / I certify that the foregoing "
       "Settlement with the Admr. of Saml. Hu= / nter decd. having laid over One Court for exceptions and none being taken "
       "/ was at this Court approved Confirmed and Ordered to reccord which with / this Certificate is duly recorded in "
       "my Office / M. T. Lowry C.J.C.C."),
      (TWO + "Agreed on every word but two: 'Kentuckey' is read with a k by one reader and with an h-form letter by the "
       "other (Kentuchey), and the word before 'laid' is read 'having' by one reader while the other, measuring three "
       "ascender-height loops where this hand's v is x-height, would not read a v and left it open. The settlement's "
       "identity ('Admr. of Saml. Hunter decd.') and the court term (December Court 1851) are agreed."),
      ["sh1851-h329-certificate"],
      {"same_hand_search": ("The same clerk (M. T. Lowry's hand) writes 'leaves', 'favor' and 'Over' on the same lines "
                            "with an x-height v, which is what made one reader refuse 'having' on strokes; the 1850 "
                            "certificate on p. 108 is a different clerk (D. B. Price) and is not an exemplar of this hand."),
       "second_instance": "The word occurs once in this certificate.",
       "independent_route": ("Immaterial: the certificate's sense (the settlement laid over one court and was approved "
                             "December Court 1851) is carried by the rest of the sentence, which both readers agree on.")})
    R("SH1850-H108-heading", M365, [2720, 690, 2100, 175], 2,
      "The following settlement was this day made with Samuel / R Hunter admrs of the estate of Samuel Hunter decd -",
      (TWO + "Agreed word for word by both readers, including the administrator's name SAMUEL R HUNTER and 'the estate "
       "of Samuel Hunter decd'. The abbreviation after 'Hunter' is read admrs by both (the two readers of the wider "
       "account crop read admr and admrs)."), ["sh1850-h108-heading"])
    R("SH1850-H108-account", M365, [2720, 840, 2100, 1160], 2,
      ("Admr Dr / To amt of sale Bill $271 89 3/4 / \" amt of Note on A A Mille[n/r], 13,71$ 13 71 / Contra Cr / By John "
       "Bryant medical bill No 1 9 00 / \" Saml [N/H] Moseley & Co acct Rect 2 3 20 / \" J C Christophe[n/r] Rect 3 3 00 / "
       "\" Isaac Sparks Curding acct & Rect 4 3 97 / \" [J/P] & J Wallers acct & Rect 5 18 00 / \" Masters & Hendrix acct "
       "& Rect 6 1 37 / \" Anthony Phelps acct 7 2 50 / \" Dudlay Portwood acct & Rect 8 5 27 / \" David Arm[-]a Rect for "
       "note & Int 9 60 53 / \" 2 Comrs fees for this settlement 3 00 / $285 6[3]3/4 | 109 84 / By 5 pr Cent on $109,84 "
       "Cts 5 49 / \" Deduct disbursments 115 33 | 115 33 / Balance in Admr hands - $170 27 3/4"),
      (TWO + "Agreed on the structure, every figure and every given name; the creditors' surnames are carried in the two "
       "readers' forms where they differ (Millen/Miller, Moseley/Maselay, Christophen/Christopher, Arm-a/Amda) - none is a "
       "Hunter and none bears on RT0016. Both readers verified unprompted that the credit items sum to 109.84 and that "
       "the debit total's cents, written 63 3/4 by both, should arithmetically be 60 3/4; carried as written."),
      ["sh1850-h108-account"])
    R("SH1850-H108-certificates", M365, [2720, 1960, 2100, 750], 2,
      ("Jessamine County Sct / We Certify that the foregoing settlement is correctly made to the / best of our "
       "Knowledged & belief - Given under our hand this / 25th day of March 1850 - Wm Scott } Comrs / H C Huggins } / "
       "Jessamine County Sct May Court 1850 / I Daniel B Price Clerk of the County Court for the County afsd / do Certify "
       "that the foregoing settlement with the Admr of / Saml Hunter decd having laid over one Court, and no exceptions / "
       "being taken thereto, was at this term approved & Confirmed / and ordered by the Court to be recorded - Which is "
       "done - / Att Dan B Price, C J C C"),
      (TWO + "Agreed word for word: the commissioners' certificate of 25 Mar 1850 (Wm Scott, H C Huggins), and the clerk's "
       "certificate of May Court 1850 naming 'the Admr of Saml Hunter decd'. 'Knowledged' as written by both."),
      ["sh1850-h108-certificates"])
    json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("readings ->", len(rd))

    negs = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
    assert not any(n.get("negative_id") == "N044" for n in negs)
    ans = {rid: (byid[rid].get("answer") or "")[:600] for ids in RUNS.values() for rid in ids}
    negs.append({
        "negative_id": "N044",
        "date": "2026-09-08",
        "searched_for": ("A THOMAS HUNTER (ahn 64, b. c. 1800 Jessamine County) among the heirs or distributees named in "
            "the settlements of the estate of SAMUEL HUNTER SENIOR (will 29 Nov 1848, media/364): the two settlement "
            "references the General Index to Wills gives for 'Hunter, Sam'l' (media/348) - Will Book H page 108 and page "
            "328 - read in full, with the continuation on page 329. This is route RT0016 worked to its own confirm/kill "
            "condition."),
        "where": ("Ancestry collection 9066 ('Kentucky, U.S., Wills and Probate Records, 1774-1989'), browse Jessamine "
            "County will books H-I, media 004818852: frame 87 (pages 107-108), frame 204 (pages 327-328) and frame 205 "
            "(pages 329-330), captured at native resolution 8 Sep 2026 03:31-03:36 ET after RT0016 was written (7 Sep "
            "21:37 ET); bracket frames 86, 88, 89, 203 and 206 were captured to fix the pagination and hold no Hunter "
            "entry (not read blind, not claimed). The three registered images are byte-identical copies of the captures "
            "the engine runs were made on (scratch/jess_pr_HI_img087/204/205.jpg). Every unit below was read by "
            "cowork-opus AND cowork-fable under three same-hand word controls; fourteen runs, fourteen passes."),
        "result": ("Page 108 (25 Mar 1850, confirmed May Court 1850) is the administrator's interim account - Samuel R. "
            "Hunter, admr - and names only creditors, commissioners and the clerk: no heir, no Thomas. Page 328 (4 Nov "
            "1851, continued on 329, confirmed December Court 1851) is the final settlement and DOES name the "
            "distributees: 'By distributed to Daniel Hunter $33.00, Archibald Goin $33.00, Harrison Posey $33.00, Enoch "
            "Hunter $33.00, Jessa [Jesse] Hunter $33.00', then fees and commission to a total of $175.75 3/4 against the "
            "$170.27 3/4 balance. Both strong readers give the same five names. NO THOMAS HUNTER IS NAMED AMONG THE "
            "DISTRIBUTEES OF THE PERSONALTY, and the settlement states that no person interested in the estate was "
            "resident in Jessamine County in November 1851. RT0016's kill condition ('both settlement pages captured and "
            "read and enumerate the heirs without a Thomas among them') is met on its own terms. WHAT THAT DOES AND DOES "
            "NOT ESTABLISH: the will left the personalty 'Equally divided amongst the other Children' after saying that "
            "some children had already received more than others and were to be placed on an equality at the final "
            "settlement - so a son fully advanced in his father's lifetime could lawfully be absent from a $33-each "
            "distribution; and the land was to be sold only after the deaths of the three women, so the record that "
            "must name every child is the heirs' deed or the suit to sell (route RT0018, written 8 Sep 2026). The "
            "hypothesis that Samuel Hunter Senior is the father of Thomas Hunter (ahn 64) is therefore WEAKENED by a "
            "primary record that lists his distributee-children without a Thomas, not disproved; nothing is written to "
            "the chart from it."),
        "what_was_found": ("Interim account H 108: administrator Samuel R. Hunter; sale bill $271.89 3/4; note on A A "
            "Miller $13.71; nine creditors paid; balance $170.27 3/4; commissioners Wm Scott and H C Huggins; clerk "
            "Daniel B Price. Final settlement H 328-329: distributees Daniel Hunter, Archibald Goin, Harrison Posey, "
            "Enoch Hunter, Jessa/Jesse Hunter, $33.00 each (vouchers 1-5); clerk's fee bill $0.89; administrator's fee "
            "$1.50; 5 per cent commission $8.36 3/4 on $167.39; total $175.75 3/4; balance in favour of the "
            "administrator $5.48; certified by A. Wake and by M. T. Lowry, clerk, December Court 1851. New persons of "
            "the Jessamine Hunter family, not on the chart: Samuel R. Hunter (administrator), Daniel Hunter, Enoch "
            "Hunter, Jesse Hunter, and the distributees Archibald Goin and Harrison Posey."),
        "what_this_bounds": ("Only the two settlement entries the General Index cites for Samuel Hunter, read in full. It "
            "says nothing about children who had received their share as an advancement before 1848, about heirs of a "
            "child who died before Nov 1851, about the sale of the land after the three women's deaths, or about the "
            "identities of Goin and Posey (sons-in-law or assignees)."),
        "source_ids": [M365, M366, M367],
        "route_id": "RT0016",
        "closes_slot": None,
        "reopen_when": [
            "a Jessamine record shows Thomas Hunter received his share of Samuel Hunter Senior's estate as an advancement, or assigned or sold it, before 4 Nov 1851 (the will says some children had been given more than others)",
            "the deed or the suit selling the home place after the deaths of Nancy Gib-, Mary and Hannah Hunter is found (RT0018) and its list of heirs differs from the five distributees",
            "evidence appears that Thomas Hunter (ahn 64) died before 4 Nov 1851 leaving no issue, in which case his absence from the distribution is uninformative",
            "Archibald Goin or Harrison Posey proves to be the assignee of a son's share rather than a son-in-law, which changes the count of children the list implies"
        ],
        "coverage": {
            "kind": "images",
            "unit": "settlement entry on a frame of Ancestry 9066 media 004818852 (Jessamine will books H-I); roi = the entry's full text block in native pixels",
            "range_declared": [108, 329],
            "units": {
                "108": {"status": "read", "image": "scratch/jess_pr_HI_img087.jpg", "evidence_file": M365,
                        "roi": [2720, 690, 2100, 2020],
                        "read_by": RUNS["h108-heading"] + RUNS["h108-account"] + RUNS["h108-certs"]},
                "328": {"status": "read", "image": "scratch/jess_pr_HI_img204.jpg", "evidence_file": M366,
                        "roi": [2540, 2360, 2100, 1280],
                        "read_by": RUNS["h328-heading"] + RUNS["h328-debits"] + RUNS["h328-credits"]},
                "329": {"status": "read", "image": "scratch/jess_pr_HI_img205.jpg", "evidence_file": M367,
                        "roi": [380, 150, 2220, 720],
                        "read_by": RUNS["h329-cert"]},
            },
        },
        "engine_answers": ans,
    })
    json.dump(negs, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    open(os.path.join(REC, "negatives.json"), "a", encoding="utf-8", newline="\n").write("\n")
    print("negatives ->", len(negs), "N044 written (unstamped)")

if __name__ == "__main__":
    main()
