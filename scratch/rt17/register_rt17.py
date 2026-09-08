# -*- coding: utf-8 -*-
"""8 Sep 2026, 05:25-06:10 ET - RT0017 worked to its own kill condition (same session as RT0016).

  368  Jessamine Co. KY Will Book F pp. 289-290 (frame 184): the 1840 settlement of ANN HUNTER, administratrix
       of JOHN HUNTER decd, made at the instance of HIRAM B. STAFFORD 'one of the heirs', MOSES HUNTER present
  369  Will Book F pp. 291-292 (frame 185): its close - balance $2456.77 in the administratrix's hands,
       commissioners' certificate 17 Aug 1840, confirmed Sept Court 1840                    route RT0017
  370  Will Book G pp. 216-217 (frame 489, captured 6 Sep 02:48 ET under RT0002): the 1846 settlement of
       MOSES HUNTER, administrator de bonis non of John Hunter decd - hires of the estate's slaves 1844-45
  371  Will Book G pp. 218-219 (frame 490): its close - receipts of JOHN PORTWOOD ($29.44) and JOHN HUNTER
       ($14.72), certificate 17 Jan 1846, confirmed March Court 1846                        route RT0017
Twelve blind engine runs (6 targets x cowork-opus + cowork-fable), every control passed. Negative N045.
N044 (RT0016) gains one bounded observation drawn from the record's own 1850 census event.
"""
import json, os, sys, hashlib, shutil
from PIL import Image
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import look
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None

M368 = "media/368_1840_settlement_John_Hunter_estate_Jessamine_KY_Will_Book_F_p290_Ann_Hunter_admrx.jpg"
M369 = "media/369_1840_settlement_John_Hunter_estate_Jessamine_KY_Will_Book_F_p291_close.jpg"
M370 = "media/370_1846_settlement_John_Hunter_estate_Jessamine_KY_Will_Book_G_p217_Moses_Hunter_admr_dbn.jpg"
M371 = "media/371_1846_settlement_John_Hunter_estate_Jessamine_KY_Will_Book_G_p218_receipts_Portwood_Hunter.jpg"
SRC = {M368: r"scratch\jess_pr_FG_img184.jpg", M369: r"scratch\jess_pr_FG_img185.jpg",
       M370: r"scratch\jess_pr_FG_img489.jpg", M371: r"scratch\jess_pr_FG_img490.jpg"}
CAPTURED = {M368: "2026-09-08T05:29:48", M369: "2026-09-08T05:30:32", M370: "2026-09-06T02:48:12", M371: "2026-09-08T05:31:18"}
ROUTE = {M368: "RT0017", M369: "RT0017", M370: "RT0002", M371: "RT0017"}
FRAME = {M368: 184, M369: 185, M370: 489, M371: 490}
VIEW = "https://www.ancestry.com/imageviewer/collections/9066/images/004818851_{:05d}"
RUNS = {
 "f290-heading": ["jh1840-f290-heading__cowork-opus__20260908_053619", "jh1840-f290-heading__cowork-fable__20260908_053620"],
 "f290-debits":  ["jh1840-f290-debits__cowork-opus__20260908_053621", "jh1840-f290-debits__cowork-fable__20260908_053623"],
 "f290-credits": ["jh1840-f290-credits__cowork-opus__20260908_053624", "jh1840-f290-credits__cowork-fable__20260908_053626"],
 "f291-close":   ["jh1840-f291-close__cowork-opus__20260908_053627", "jh1840-f291-close__cowork-fable__20260908_053629"],
 "g217-entry":   ["jh1846-g217-entry__cowork-opus__20260908_053632", "jh1846-g217-entry__cowork-fable__20260908_053634"],
 "g218-close":   ["jh1846-g218-close__cowork-opus__20260908_053636", "jh1846-g218-close__cowork-fable__20260908_053638"],
}

def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]

def add_media(mid):
    name = mid.split("/", 1)[1]
    src = os.path.join(WS, SRC[mid]); dst = os.path.join(WS, "snap", "main", "media", name)
    assert os.path.exists(src), src
    shutil.copyfile(src, dst)
    assert sha16(src) == sha16(dst)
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
    print("engine ledger: 12 runs OK, controls passed")
    P64 = json.load(open(os.path.join(REC, "idmap.json"), encoding="utf-8"))["by_ahn"]["64"]
    src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    for m in (M368, M369, M370, M371):
        assert not any(s.get("id") == m for s in src), m
    sha, dims = {}, {}
    for m in (M368, M369, M370, M371):
        sha[m], dims[m] = add_media(m); print("media", m[:40], sha[m], dims[m])
    def repo(m):
        return ("Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books F-G, "
                "media 004818851, frame %d; viewer %s; original microfilm by the Genealogical Society of Utah from the county clerk's volume"
                % (FRAME[m], VIEW.format(FRAME[m])))
    CTX = [{"id": P64, "basis": "context"}]
    HOW = ("Every quoted region was read BLIND by cowork-opus AND cowork-fable with three same-hand word controls each; all "
           "controls passed (engine ledger). RESEARCH CONTEXT on ahn 64 (Thomas Hunter): nobody on the chart is named. ")
    src.append({"id": M368, "image": M368, "thumb": "mediacat/368_t.jpg", "on_server": True, "route_id": "RT0017", "captured": CAPTURED[M368],
        "caption": ("CAPTURED 8 Sep 2026 05:29 ET at native resolution (research browser, tile capture) from Ancestry 9066, Jessamine "
            "will books F-G (media 004818851), frame 184 = pages 289-290, under route RT0017 (written 7 Sep 2026 21:37 ET, BEFORE the "
            "capture - check P). JESSAMINE COUNTY, KENTUCKY, WILL BOOK F, page 290: the 1840 SETTLEMENT OF THE ESTATE OF JOHN HUNTER "
            "decd - 'The following Settlement was this day made (at the instance of HIRAM B. STAFFORD one of the heirs of John Hunter "
            "decd) with ANN HUNTER the Administratrix of the Estate of John Hunter decd [interlined above, at a caret: Jno Portwood] and "
            "HENRY M. CHRISMAN acting under Power of Attorney for sd Ann Hunter and being personally present, also MOSES HUNTER heir "
            "being present'. Debits: $1722.48 1/2 received from H. M. Chrisman & James Soper, Comt. [read C-o-m/n-t by all four readers "
            "of the two crops that hold it; not Exrs] of John Hunter, per certificate of the clerk; the sale bill $313.92; hire of the "
            "estate's slaves for 1839 $556.25; interest from 23 Aug 1838 and from 25 Dec 1839. Credits: fourteen vouchers, $96.27 1/2 "
            "(William Clarke's lawyer's fee, Robt Young, Danl F Treadaway, the sheriff's tax receipt for 1839, John G Baxter, Isaac "
            "Bryant comr, Berry & Rutherford, S & J Waller's account for a coffin, D B Price clerk, Dr W J Ballard). Names of the John "
            "Hunter family on this page: Hiram B. Stafford (heir - the readers split B / B[?]), Ann Hunter (administratrix, the "
            "interlineation making her Mrs Jno Portwood by 1840 or later), Moses Hunter (heir). NO THOMAS HUNTER and no Samuel Hunter "
            "on the page (negative N045). Page 289 (left) is the end of the Minter dower allotment and a Christopher guardian settlement, "
            "not read blind, not claimed. " + HOW),
        "repository": repo(M368),
        "citation": ("Jessamine County, Kentucky, Will Book F, p. 290, settlement of Ann Hunter, administratrix of John Hunter deceased, "
            "made 23 March 1840 and continued on p. 291; Ancestry collection 9066, Jessamine County will books F-G, image 184 (frame 184 = "
            "pp. 289-290); captured 8 Sep 2026 after the route line was written."),
        "transcription": ("The following Settlement was this day made (at the instance of / Hiram B Stafford one of the heirs of John Hunter "
            "decd) with Ann / Hunter the Administratrix of the Estate of John Hunter decd [interlined at a caret: Jno Portwood] and / Henry M. "
            "Chrisman a[c]ting under Power of Attorney for sd Ann Hu= / nter and being personally present, also Moses Hunter him being pres- / "
            "ent / To amount recieved from H. M. Chrisman & James Soper Co[m/n]t. [$ | Cts. | $ | Cts.] / of John Hunter as pr Certf. of Clk "
            "Jessamine Cty Court | 1722 | 48 1/2 / To amount of Sale Bill by the administratrix pr cert [313 | 92, struck through] / Clk "
            "Jessamine County Court | 313 | 92 / To hire of negroes for the year 1839. | 556 | 25 / To Interest on $1722,48 1/2 cts from the "
            "23d day of / August 1838 to this time | 163 | 63 / To Interest on $556,25 cts. from the 25th Decr. 1839. / to this time. | 8 | "
            "34 / The Administratrix Cr. / By Jas. Trotter's acct. & Rect. No 1 | 4 | 37 1/2 / \" William Clarkes Lawyers fee 2 | 20 | 00 / \" "
            "Robt Youngs acct & Rect. 3 | 8 | 00 / \" Danl F Treadaway Rect. 4 | 1 | 00 / \" Sheriff Jessamine County Rect tax 1839. 5 | 10 | "
            "43 / \" John G. Baxter's Rect. 6 | 12 | 00 / \" Isaac Bryant rect. Comr. 7 | 1 | 00 / \" Sheriff fee bill 8 | 4 | 12 1/2 / \" Berry "
            "& Rutherford acct [& Rect. struck through] taken by agmt. parties 9 | 1 | 00 / \" S & J Waller's acct for coffin 10 | 25 | 00 / \" "
            "D B Price Clk. Jessamine County Ct. 11 | 2 | 69 / \" D B. Price Clk. do Circt. Ct. 12 | 2 | 03 / \" D B. Price Clk. do Jessamine "
            "Cty. Ct 13 | 1 | 12 1/2 / \" Dr W. J. Ballard acct. & Rect. 14 | 3 | 50 / $2592 | 65 1/2 | 96 | 27 1/2   [Every line lies inside a "
            "region read blind by two strong readers; where the readers differ the forms are given in brackets. One reader could not resolve "
            "Clarke's surname or 'Isaac' letter by letter and read the total's third digit as 7; the other read Clarkes, Isaac and 2592, "
            "and the page-291 continuation carries 2592 forward.]"),
        "people": CTX})
    src.append({"id": M369, "image": M369, "thumb": "mediacat/369_t.jpg", "on_server": True, "route_id": "RT0017", "captured": CAPTURED[M369],
        "caption": ("CAPTURED 8 Sep 2026 05:30 ET at native resolution from Ancestry 9066, Jessamine will books F-G (media 004818851), frame "
            "185 = pages 291-292, under route RT0017 (check P). WILL BOOK F, page 291: the CLOSE of the John Hunter settlement begun on page "
            "290 (media/368). Amounts brought over $2592.65 1/2 and $96.27 1/2; three more vouchers presented by H. M. Chrisman (D B Price "
            "clerk, the sheriff's 1839 tax receipt, Thomas F. Marshall's lawyer's fee), Jno. Portwood paid the clerk for two certificates, "
            "the commissioners' fees, 5 per cent commission on $129.41 disbursed; 'amount in hand of admrx. $2456.77'. Commissioners Wm J "
            "Scott and J. B. Sparks certify the settlement 'was made on the 23d of March 1840, and held up for the parties to file other "
            "vouchers', 17 Aug 1840; the clerk certifies it 'by the County Comrs. with Ann Hunter Admrx. of Jno Hunter decd' approved Sept "
            "Court 1840. NO DISTRIBUTION TO HEIRS on this page: the estate's whole balance stayed in the administratrix's hands. The rest of "
            "the opening (the Singleton settlement) is not claimed. " + HOW),
        "repository": repo(M369),
        "citation": ("Jessamine County, Kentucky, Will Book F, p. 291, conclusion and certificates of the settlement of Ann Hunter, "
            "administratrix of John Hunter deceased, 17 Aug 1840, approved September Court 1840; Ancestry collection 9066, Jessamine County "
            "will books F-G, image 185 (frame 185 = pp. 291-292); captured 8 Sep 2026 after the route line was written."),
        "transcription": ("291 / Amts. Brot over [$ | cts | $ | cts] 2592 | 65 1/2 | $96 | 27 1/2 / The following vouchers presented by H. M. "
            "Chrisman towit / D.B Price Clk Jessamine Circt. Ct. fee Bill 15 | 1 | 62 / Sheriff Jessamine County tax Rect. 16 | 18 | 27 / Thomas "
            "F. Marshall Lawyers fee 17 | 10 | 00 / Jno. Portwood pd. Clk for two certificates | 25 / 2 Commissioners fees for settling | 3 | 00 / "
            "[struck through: 5 pr Cent Commission on $129,41 cts Amt d-s] $2592 | 65 1/2 | 129 | 41 / 5 pr Cent Commission on $129,41 cts amt "
            "disbursed | 6 | 47 / 135 | 88 | $135 | 88 / amount in hand of admrx. $2456,77 / Jessamine County towit / We certify that the "
            "foregoing is correctly made from the / vouchers exhibitted to us, and said Settlement was made on the / 23d of March 1840, and held "
            "up for the parties to files other vouchers / Given under our hands this 17th day of August 1840 / Wm J Scott / J. B Sparks } Comrs / "
            "Jessamine County Sct. Septr. Court 1840. / I certify that the foregoing Settlement by the County Comrs. / with Ann Hunter Admrx. of "
            "Jno Hunter decd was this day / examined and approved by the Court, and the same having been / returned to the Court and ordered to "
            "lie over one Court for excep= / tions and none taken was ordered to be recorded which is done / Att. Dan. B Price Clk   [Read blind "
            "by two strong readers, agreed throughout; one reader marks the 96 of the first line and 'Dan.' of the attestation as read on "
            "arithmetic and shape rather than clean strokes.]"),
        "people": CTX})
    src.append({"id": M370, "image": M370, "thumb": "mediacat/370_t.jpg", "on_server": True, "route_id": "RT0002", "captured": CAPTURED[M370],
        "caption": ("CAPTURED 6 Sep 2026 02:48 ET at native resolution from Ancestry 9066, Jessamine will books F-G (media 004818851), frame "
            "489 = pages 216-217, under route RT0002 ('Jessamine County, Kentucky will books and their indexes, 1799-1850: every HUNTER "
            "testator, read for a son Thomas', written 6 Sep 02:00:39 ET, before the capture - check P); registered 8 Sep 2026 while working "
            "RT0017, whose second page it is. WILL BOOK G, page 217, lower half: 'The following Settlement was this day made with MOSES "
            "HUNTER administrator De bonis non of the estate of JOHN HUNTER decd agreeable to a Summons herewith filed' - the hire of the "
            "estate's slaves Henry ($84.00 for 1845; $16.25 for part of 1844), Tom and Alsey ($30.00 for 1845), and the first four credits "
            "(the clerk's fee bill, H. Daniel for hiring out Daves, S. Spragins constable, Clarke & Price attorneys); continued on page 218 "
            "(media/371). Above it, the close of the Owsley executor settlement, May Court 1846. Moses Hunter, an heir of John Hunter in 1840 "
            "(media/368), is by 1846 the administrator de bonis non - the widow-administratrix Ann having become Mrs Portwood. NO THOMAS "
            "HUNTER and no Samuel Hunter on the page (negative N045). " + HOW),
        "repository": repo(M370),
        "citation": ("Jessamine County, Kentucky, Will Book G, p. 217, settlement of Moses Hunter, administrator de bonis non of John Hunter "
            "deceased, January 1846, continued on p. 218; Ancestry collection 9066, Jessamine County will books F-G, image 489 (frame 489 = "
            "pp. 216-217); captured 6 Sep 2026 after the route line RT0002 was written."),
        "transcription": ("Jessamine County Sct May Court 1846 / I certify that the foregoing Settlement [struck: and appraisment] / was this day "
            "[interlined: again] produced in Court and having lain over one / for exception and none being taken was approved and ordered / to "
            "record Att Danl B. Price Clk / The following Settlement was this day made with Moses / Hunter administrator De bonis non of the "
            "estate of John / Hunter decd agreeable to a Summons herewith filed / To hire of negro man Henry for the year 1845 | 84 | 00 / To "
            "hire of same negro part year 1844 from the 25th / day of October to 25th of December | 16 | 25 / To hire of negro man Tom and Alsey "
            "for 1845 | 30 | 00 / Aministrator[s] Contra Cr / By Danl B. Price Clk fee bill No 1 | 1 | 44 / H. Daniel Rect hireing out Daves 2 | "
            "| 50 / S. Spragins Rect Const 3 | | 50 / Clarke & Price attys Rect 4 | 5 | 00   [Read blind by two strong readers, agreed on every "
            "name and figure; 'Sct' is read Sa.t / S[a/c]t by the two, 'non' as nn by one; 'Alsey' carried as read, one reader allowing Alcey.]"),
        "people": CTX})
    src.append({"id": M371, "image": M371, "thumb": "mediacat/371_t.jpg", "on_server": True, "route_id": "RT0017", "captured": CAPTURED[M371],
        "caption": ("CAPTURED 8 Sep 2026 05:31 ET at native resolution from Ancestry 9066, Jessamine will books F-G (media 004818851), frame "
            "490 = pages 218-219, under route RT0017 (check P). WILL BOOK G, page 218: the CLOSE of Moses Hunter's 1846 settlement begun on page "
            "217 (media/370). Credits continue (Moses Hunter's own accounts for keeping an old slave in 1843 and 1844, the commissioners' fees, "
            "the clerk's fee bill, Henry M. Chrisman's two attendances as witness, 5 per cent commission on $130.25 received and an extra "
            "allowance); disbursements $56.62; balance $73.63; then 'By JOHN PORTWOODS Receipt No 10 $29.44' and 'JOHN HUNTERS Receipt No 11 "
            "14.72', leaving $29.47 in the administrator's hands. Commissioners W. S. Scott and H. C. Huggins, 17 Jan 1846; approved and "
            "confirmed March Court 1846 (Danl B. Price, clerk). The two receipts are the only payments out of the estate to persons other "
            "than creditors on either settlement: John Portwood (the husband of the former administratrix Ann, on the 1840 interlineation) "
            "and a JOHN HUNTER, not otherwise identified on the page. NO THOMAS HUNTER and no Samuel Hunter on the page (negative N045). The "
            "Philip G. Smith sale bill below and page 219 are not claimed. " + HOW),
        "repository": repo(M371),
        "citation": ("Jessamine County, Kentucky, Will Book G, p. 218, conclusion and certificates of the settlement of Moses Hunter, "
            "administrator de bonis non of John Hunter deceased, 17 Jan 1846, confirmed March Court 1846; Ancestry collection 9066, Jessamine "
            "County will books F-G, image 490 (frame 490 = pp. 218-219); captured 8 Sep 2026 after the route line was written."),
        "transcription": ("218 / Moses Hunters acct Keeping old negro - 1843 | 5 | 15 | 25 / Moses Hunters acct Keeping old negro 1844 | 6 | 17 | "
            "00 / 2 Commissioners fees for Settling | 3 | 00 / Danl B. Price Clk fee bill | 7 | | 93 / Henry M. Chrisman attendance as Witness | 8 "
            "| 2 | 00 / Henry. M. Chrisman attendance as Witness | 9 | 1 | 00 / By 5 pr cent commission on $130.25cts the | 130 | 25 | 46 | 62 / "
            "amount received and an Extra allowance - | 10 | 00 / Disbursments deducted | 56 | 62 | $56 | 62 / Balance in hands of the Admr - | "
            "$73 | 63 / By John Portwoods Receipt. - No 10. $29.44 / John Hunters Receipt - No 11 - 14. 72 | 44 | 16 / Balance in hands admr | "
            "$29 | 47 / Jessamine County Sct / We certify that the foregoing Settlement is correctly / made from the date and vouchers filed to "
            "the best of our / Knowledg & belief - given under our hands this 17th day of / January 1846 W. S. Scott } / H. C. Huggins } Comrs / "
            "Jessamine County Sct march Court 1846 / I certify that the foregoing Settlement was this day [interlined: again] produced / in Court "
            "and having lain over one Court for exceptions / and none being taken was approved and [interlined: confirmed &] ordered to record / "
            "Att Danl B. Price Clk   [Read blind by two strong readers, agreed on every name and figure; both checked the arithmetic unprompted: "
            "130.25 - 56.62 = 73.63, 29.44 + 14.72 = 44.16, 73.63 - 44.16 = 29.47, as written.]"),
        "people": CTX})
    json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("sources ->", len(src))

    pers = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
    hit = 0
    for p in pers:
        if p.get("ahn") and p["ahn"][0] == 64:
            p["source_ids"] = sorted(set((p.get("source_ids") or []) + [M368, M369, M370, M371])); hit += 1
    assert hit == 1
    json.dump(pers, open(os.path.join(REC, "persons.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("persons -> ahn 64 carries 368-371 as context")

    rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
    def R(rid, mid, region, scale, text, note, targets, exhausted=None):
        w, h = dims[mid]; x, y, ww, hh = region
        e = {"reading_id": rid, "image": mid, "image_sha256": sha[mid],
             "box_fractional": [round(x/w, 4), round(y/h, 4), round((x+ww)/w, 4), round((y+hh)/h, 4)],
             "scale": scale, "text_read": text, "note": note, "hand": "handwritten", "engine_targets": targets}
        if exhausted: e["exhausted"] = exhausted
        rd.append(e)
    TWO = "cowork-opus and cowork-fable, three same-hand word controls each, all passed. "
    R("JH1840-F290-heading", M368, [2660, 1420, 2080, 470], 2,
      ("The following Settlement was this day made (at the instance of / Hiram B Stafford one of the heirs of John Hunter decd) with Ann "
       "/ Hunter the Administratrix of the Estate of John Hunter decd [interlined at a caret: Jno Portwood] and / Henry M. Chrisman a[c]ting "
       "under Power of Attorney for sd Ann Hu= / nter and being personally present, also Moses Hunter him being pres- / ent / To amount "
       "recieved from H. M. Chrisman & James Soper Co[m/n]t. / of John Hunter as pr Certf. of Clk Jessamine Cty Court | 1722 | 48 1/2"),
      (TWO + "THE PARTIES TO THE 1840 SETTLEMENT. Both readers give Hiram B Stafford 'one of the heirs of John Hunter decd' (one marks the "
       "B uncertain, R possible), Ann Hunter administratrix, the interlineation 'Jno Portwood' at a caret after 'decd' (both readers, "
       "independently, with the caret), Henry M. Chrisman under power of attorney, and Moses Hunter present. The word after 'James Soper' "
       "is read C-o-n-t / C-o-m-t by the two readers of this crop and by the two readers of the debits crop - four strong readers, none "
       "reading Exrs or Comrs; carried as written."), ["jh1840-f290-heading"])
    R("JH1840-F290-debits", M368, [2660, 1835, 2140, 660], 2,
      ("Henry M. Chrisman acting under Power of Attorney for sd Ann Hu= / nter and being personally present, also Moses Hunter him being "
       "pres= / ent / To amount recieved from H M Chrisman & James Soper Co[m/n]t. [$ | Cts. | $ | Cts.] / of John Hunter as pr certf. of Clk "
       "Jessamine Cty Court | 1722 | 48 1/2 / To amount of Sale Bill by the administratrix pr cert [313 | 92 struck through] / Clk Jessamine "
       "County Court | 313 | 92 / To hire of negroes for the year 1839. | 556 | 25 / To Interest on $1722,48 1/2 cts from the 23d day of / "
       "August 1838 to this time | 163 | 63 / To Interest on $556,25 Cts. from the 25th Decr. 1839. / to this time. | 8 | 34 / The "
       "Administratrix Cr. / By Jas. Trotter's acct. & Rect. No 1 | 4 | 37 1/2"),
      (TWO + "Agreed on every figure and name; 'acting' is read actng by one and Acting by the other; the word after 'Soper' as above. "
       "The clipped first line of the crop belongs to the heading reading."), ["jh1840-f290-debits"])
    R("JH1840-F290-credits", M368, [2660, 2550, 2140, 1110], 2,
      ("To hire of negroes for the year 1839. | 556 | 25 / To Interest on $1722,48 1/2 cts from the 23d day of / August 1838 to this time | "
       "163 | 63 / To Interest on $556,25cts from the 25th Decr. 1839 / to this time | 8 | 34 / The Administratrix Cr. / By Jas. Trotter's acct. "
       "& Rect. No 1 | 4 | 37 1/2 / \" [S.] William Clarkes Lawyers fee 2 | 20 | 00 / \" Robt Youngs acct & Rect. 3 | 8 | 00 / \" Danl F "
       "Treadaway Rect. 4 | 1 | 00 / \" Sheriff Jessamine County Rect tax 1839. 5 | 10 | 43 / \" John G. Baxter's Rect. 6 | 12 | 00 / \" Isaac "
       "Bryant rect. Comr. 7 | 1 | 00 / \" Sheriff fee bill 8 | 4 | 12 1/2 / \" Berry & Rutherford acct [& Rect. struck through] taken by agmt. "
       "parties 9 | 1 | 00 / \" S & J Waller's acct for coffin 10 | 25 | 00 / \" D B Price Clk. Jessamine County Ct. 11 | 2 | 69 / \" D B. Price "
       "Clk. do Circt. Ct. 12 | 2 | 03 / \" D B. Price Clk. do Jessamine Cty. Ct 13 | 1 | 12 1/2 / \" Dr W. J. Ballard acct. & Rect. 14 | 3 | 50 / "
       "$2592 | 65 1/2 | 96 | 27 1/2"),
      (TWO + "THE FOURTEEN CREDITS - all creditors, no heir among them. Agreed on every voucher number and amount (both readers summed the "
       "credits to 96.27 1/2 unprompted). The readers differ on three creditor names, none a Hunter: the lawyer's surname (Clarkes / not "
       "resolved letter by letter, with a possible initial S. before William), the fourth voucher's given name (Danl / Cyrus), the seventh "
       "(Isaac / Isgae), and the year of the hire line (1839 / 1837 - the debits crop's readers both give 1839). The total's third digit "
       "is read 9 by one and 7 by the other; page 291 carries 2592 forward."), ["jh1840-f290-credits"],
      {"same_hand_search": ("Same clerk (D. B. Price's hand) on the facing pages: 'Clarke & Price attys' on G 217 in the same hand; the "
                            "given names Danl and Isaac occur in this hand on G 218 (Danl B. Price) and elsewhere in the book."),
       "second_instance": "Each creditor is named once in this settlement; the lawyer's fee recurs on p. 291 as Thomas F. Marshall's, a different lawyer.",
       "independent_route": ("Immaterial to RT0017: the creditors' names do not bear on whether a Thomas Hunter or a link to Samuel Hunter "
                             "appears; no reading of them changes N045.")})
    R("JH1840-F291-close", M369, [390, 270, 2060, 2050], 2,
      ("291 / Amts. Brot over 2592 | 65 1/2 | $96 | 27 1/2 / The following vouchers presented by H. M. Chrisman towit / D.B Price Clk Jessamine "
       "Circt. Ct. fee Bill 15 | 1 | 62 / Sheriff Jessamine County tax Rect. 16 | 18 | 27 / Thomas F. Marshall Lawyers fee 17 | 10 | 00 / Jno. "
       "Portwood pd. Clk for two certificates | 25 / 2 Commissioners fees for settling | 3 | 00 / [struck through: 5 pr Cent Commission on "
       "$129,41 cts Amt d-s] $2592 | 65 1/2 | 129 | 41 / 5 pr Cent Commission on $129,41 cts amt disbursed | 6 | 47 / 135 | 88 | $135 | 88 / "
       "amount in hand of admrx. $2456,77 / Jessamine County towit / We certify that the foregoing is correctly made from the / vouchers "
       "exhibitted to us, and said Settlement was made on the / 23d of March 1840, and held up for the parties to files other vouchers / Given "
       "under our hands this 17th day of August 1840 / Wm J Scott / J. B Sparks } Comrs / Jessamine County Sct. Septr. Court 1840. / I certify "
       "that the foregoing Settlement by the County Comrs. / with Ann Hunter Admrx. of Jno Hunter decd was this day / examined and approved by "
       "the Court, and the same having been / returned to the Court and ordered to lie over one Court for excep= / tions and none taken was "
       "ordered to be recorded which is done / Att. Dan. B Price Clk"),
      (TWO + "Agreed throughout on the vouchers, the balance of $2456.77 left in the administratrix's hands, the commissioners' date of "
       "17 Aug 1840, the settlement date of 23 March 1840 and the clerk's certificate naming 'Ann Hunter Admrx. of Jno Hunter decd'. One "
       "reader marks the brought-over 96 and the attestation's 'Dan.' as resolved on arithmetic and shape. NO DISTRIBUTION on this page."),
      ["jh1840-f291-close"])
    R("JH1846-G217-entry", M370, [2740, 2510, 1920, 1180], 2,
      ("Jessamine County Sct May Court 1846 / I certify that the foregoing Settlement [struck: and appraisment] / was this day [interlined: "
       "again] produced in Court and having lain over one / for exception and none being taken was approved and ordered / to record Att Danl "
       "B. Price Clk / The following Settlement was this day made with Moses / Hunter administrator De bonis non of the estate of John / Hunter "
       "decd agreeable to a Summons herewith filed / To hire of negro man Henry for the year 1845 | 84 | 00 / To hire of same negro part year "
       "1844 from the 25th / day of October to 25th of December | 16 | 25 / To hire of negro man Tom and Alsey for 1845 | 30 | 00 / "
       "Aministrator[s] Contra Cr / By Danl B. Price Clk fee bill No 1 | 1 | 44 / H. Daniel Rect hireing out Daves 2 | | 50 / S. Spragins Rect "
       "Const 3 | | 50 / Clarke & Price attys Rect 4 | 5 | 00"),
      (TWO + "Agreed on MOSES HUNTER 'administrator De bonis non of the estate of John Hunter decd', on every hire and every credit. The "
       "readers differ only on the abbreviation Sct (Sa.t / S[a/c]t), on 'non' (nn / non) and on the letters of 'Alsey' (Alsey / Alcey "
       "allowed); carried as read."), ["jh1846-g217-entry"])
    R("JH1846-G218-close", M371, [420, 270, 2180, 1840], 2,
      ("218 / Moses Hunters acct Keeping old negro - 1843 | 5 | 15 | 25 / Moses Hunters acct Keeping old negro 1844 | 6 | 17 | 00 / 2 "
       "Commissioners fees for Settling | 3 | 00 / Danl B. Price Clk fee bill | 7 | | 93 / Henry M. Chrisman attendance as Witness | 8 | 2 | 00 / "
       "Henry. M. Chrisman attendance as Witness | 9 | 1 | 00 / By 5 pr cent commission on $130.25cts the | 130 | 25 | 46 | 62 / amount received "
       "and an Extra allowance - | 10 | 00 / Disbursments deducted | 56 | 62 | $56 | 62 / Balance in hands of the Admr - | $73 | 63 / By John "
       "Portwoods Receipt. - No 10. $29.44 / John Hunters Receipt - No 11 - 14. 72 | 44 | 16 / Balance in hands admr | $29 | 47 / Jessamine County "
       "Sct / We certify that the foregoing Settlement is correctly / made from the date and vouchers filed to the best of our / Knowledg & "
       "belief - given under our hands this 17th day of / January 1846 W. S. Scott } / H. C. Huggins } Comrs / Jessamine County Sct march Court "
       "1846 / I certify that the foregoing Settlement was this day [interlined: again] produced / in Court and having lain over one Court for "
       "exceptions / and none being taken was approved and [interlined: confirmed &] ordered to record / Att Danl B. Price Clk"),
      (TWO + "Agreed on every name and figure, both CONFIDENCE high, both checked the arithmetic unprompted (130.25 - 56.62 = 73.63; 29.44 + "
       "14.72 = 44.16; 73.63 - 44.16 = 29.47). THE TWO RECEIPTS - John Portwood $29.44 and John Hunter $14.72 - are the only payments to "
       "persons other than creditors on either settlement of this estate. 'Sct' read Set by one reader; 'Wm. S.' / 'W. S.' Scott."),
      ["jh1846-g218-close"])
    json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("readings ->", len(rd))

    # look.py: the four units, each shown to two blind readers at 2x native
    MED = os.path.join(WS, "snap", "main", "media")
    for unit, mid, shown, note in (
        ("290", M368, 4280, "Will Book F p. 290, the 1840 John Hunter settlement (frame 184 = pp. 289-290): 2080-2140 px regions shown to two blind readers at scale 2 (engine targets jh1840-f290-heading / -debits / -credits, cowork-opus + cowork-fable, controls passed) and to the orchestrator at 1800 px; RT0017."),
        ("291", M369, 4120, "Will Book F p. 291, close of the 1840 John Hunter settlement (frame 185 = pp. 291-292): 2060 px block shown to two blind readers at scale 2 (engine target jh1840-f291-close) and to the orchestrator at 1800 px; RT0017."),
        ("217", M370, 3840, "Will Book G p. 217, the 1846 Moses Hunter admr dbn settlement of John Hunter's estate (frame 489 = pp. 216-217): 1920 px block shown to two blind readers at scale 2 (engine target jh1846-g217-entry) and to the orchestrator at 1400 px; RT0017 on a frame captured under RT0002."),
        ("218", M371, 4360, "Will Book G p. 218, close of the 1846 settlement (frame 490 = pp. 218-219): 2180 px block shown to two blind readers at scale 2 (engine target jh1846-g218-close) and to the orchestrator at 1800 px; RT0017.")):
        e = look.note(os.path.join(MED, mid.split("/", 1)[1]), unit, note, shown_px=shown)
        print("look", unit, e["native_per_page"], e["shown_px"], e["under_native"])

    negs = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
    assert not any(n.get("negative_id") == "N045" for n in negs)
    ans = {rid: (byid[rid].get("answer") or "")[:600] for ids in RUNS.values() for rid in ids}
    negs.append({
        "negative_id": "N045", "date": "2026-09-08",
        "searched_for": ("A THOMAS HUNTER (ahn 64, b. c. 1800 Jessamine County), or any link to SAMUEL HUNTER SENIOR, among the persons named in "
            "the two settlements of the estate of JOHN HUNTER decd that the General Index to Wills cites (media/347: Settlements F 290; media/348: "
            "Settlements G 217), read in full with their continuations on F 291 and G 218. This is route RT0017 worked to its own confirm/kill "
            "condition, the second of the two Jessamine Hunter probate candidates named by the standing dig."),
        "where": ("Ancestry collection 9066, browse Jessamine County will books F-G, media 004818851: frame 184 (pages 289-290) and frame 185 "
            "(pages 291-292), captured 8 Sep 2026 05:29-05:31 ET after RT0017 was written (7 Sep 21:37 ET); frame 489 (pages 216-217), captured 6 "
            "Sep 2026 02:48 ET under RT0002; frame 490 (pages 218-219), captured 8 Sep 2026 05:31 ET under RT0017. The page numbers were read "
            "off the frames. The four registered images are byte-identical copies of the captures the engine runs were made on "
            "(scratch/jess_pr_FG_img184/185/489/490.jpg). Every unit below was read by cowork-opus AND cowork-fable under three same-hand word "
            "controls; twelve runs, twelve passes."),
        "result": ("F 290-291 (settlement made 23 Mar 1840, certified 17 Aug 1840, approved Sept Court 1840) is the account of ANN HUNTER, "
            "administratrix of John Hunter decd, made at the instance of HIRAM B. STAFFORD 'one of the heirs', with MOSES HUNTER present as an heir "
            "and Henry M. Chrisman acting for Ann under power of attorney; the whole balance, $2456.77, stayed in the administratrix's hands and "
            "no distribution is recorded. G 217-218 (17 Jan 1846, confirmed March Court 1846) is the account of MOSES HUNTER, administrator de "
            "bonis non, of the hire of the estate's slaves in 1844-45, with two receipts out of the balance: JOHN PORTWOOD $29.44 and JOHN HUNTER "
            "$14.72. The persons named in connection with the family across the four pages are Hiram B. Stafford, Ann Hunter (interlined: Jno "
            "Portwood - she had become his wife), Moses Hunter, John Portwood and a John Hunter; the money received in 1840 came from H. M. "
            "Chrisman and James Soper, whose title is read Comt./Cont. by all four readers of it. NO THOMAS HUNTER IS NAMED ON ANY OF THE FOUR "
            "PAGES, AND NOTHING ON THEM CONNECTS THIS JOHN HUNTER TO SAMUEL HUNTER SENIOR. RT0017's kill condition ('both pages are captured and "
            "read and name no Thomas and no link to Samuel') is met on its own terms. WHAT THAT DOES AND DOES NOT ESTABLISH: neither settlement is "
            "a distribution among heirs - the 1840 account left the estate undistributed and the 1846 receipts are two partial payments - so the "
            "pages name only the heirs who happened to act (Stafford, Moses, the John Hunter of the receipt) and cannot enumerate the children. "
            "The John-Hunter-as-father hypothesis for ahn 64 is neither supported nor excluded by these pages; the record that would enumerate "
            "his heirs is a division or a suit, and the General Index gives none for him (media/347, 348: no Divisions & Dowers entry)."),
        "what_was_found": ("1840: parties Hiram B. Stafford (heir), Ann Hunter (admrx; later Mrs Jno Portwood), Henry M. Chrisman (attorney in fact), "
            "Moses Hunter (heir, present); $1722.48 1/2 received from H. M. Chrisman & James Soper, Comt./Cont. of John Hunter; sale bill $313.92; "
            "slave hire 1839 $556.25; interest; fourteen creditors paid $96.27 1/2, three more vouchers $30.14 and fees; balance $2456.77 in the "
            "administratrix's hands. 1846: Moses Hunter admr de bonis non; hires of Henry, Tom and Alsey $130.25; disbursements $56.62; receipts "
            "John Portwood $29.44, John Hunter $14.72; balance $29.47. New persons of the Jessamine Hunter family, none on the chart: this John "
            "Hunter (d. by 1840), Ann (Hunter) Portwood, Hiram B. Stafford, Moses Hunter (also an appraiser of Samuel Hunter Senior's estate in "
            "1849 - the one man who stands in both Hunter estates), John Portwood, a younger John Hunter."),
        "what_this_bounds": ("Only the two settlement entries the General Index cites for John Hunter, with their continuation pages. Neither is "
            "a distribution among heirs, so the absence of a name says nothing about children who did not act in the administration. It says "
            "nothing about the appraisement F 115, the sale bill F 116 or the appraisement G 98 cited for the same estate, which are not read."),
        "source_ids": [M368, M369, M370, M371],
        "route_id": "RT0017",
        "closes_slot": None,
        "reopen_when": [
            "a division, dower allotment or suit to sell for the estate of this John Hunter is found (none is indexed in the General Index to Wills, media/347-348) and its list of heirs is read",
            "the appraisement F 115, sale bill F 116 or appraisement G 98 of this estate names a Thomas Hunter as a buyer, appraiser or heir",
            "the identity of the John Hunter who signed receipt No 11 in 1846, or of Hiram B. Stafford's wife, ties the family to Thomas Hunter (ahn 64) or to Samuel Hunter Senior",
            "the money received in 1840 from H. M. Chrisman and James Soper as Comt. of John Hunter is explained by a court order naming the family"
        ],
        "coverage": {
            "kind": "images",
            "unit": ("one settlement entry, identified by its will-book page number, on a frame of Ancestry 9066 media 004818851 (Jessamine will "
                     "books F-G); roi = the entry's full text block in native pixels. Four entries are enumerated - F 290 and G 217 as the "
                     "General Index cites them, and their continuations F 291 and G 218 - and nothing else is claimed."),
            "units": {
                "290": {"status": "read", "image": "scratch/jess_pr_FG_img184.jpg", "evidence_file": M368, "roi": [2660, 1420, 2140, 2240],
                        "read_by": RUNS["f290-heading"] + RUNS["f290-debits"] + RUNS["f290-credits"]},
                "291": {"status": "read", "image": "scratch/jess_pr_FG_img185.jpg", "evidence_file": M369, "roi": [390, 270, 2060, 2050],
                        "read_by": RUNS["f291-close"]},
                "217": {"status": "read", "image": "scratch/jess_pr_FG_img489.jpg", "evidence_file": M370, "roi": [2740, 2510, 1920, 1180],
                        "read_by": RUNS["g217-entry"]},
                "218": {"status": "read", "image": "scratch/jess_pr_FG_img490.jpg", "evidence_file": M371, "roi": [420, 270, 2180, 1840],
                        "read_by": RUNS["g218-close"]},
            },
        },
        "engine_answers": ans,
    })
    # N044: one bounded observation from the record's own events, labelled as inference
    n44 = [n for n in negs if n.get("negative_id") == "N044"][0]
    n44["what_this_bounds"] = (n44["what_this_bounds"] + " OBSERVATION FROM THE RECORD'S OWN EVENTS, an inference and not a reading: E0035 "
        "places Thomas Hunter (ahn 64) in Jessamine County in 1850 as a farmer with $1500 of real estate, and E0227 in 1840; the final "
        "settlement of 4 Nov 1851 states that no person interested in Samuel Hunter Senior's estate was resident in the county to be "
        "summoned. If Thomas were an heir he would have been a resident heir. That sharpens the absence without proving it - it does not "
        "cover a share already advanced or assigned, which stay as the reopen conditions above.")
    json.dump(negs, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    open(os.path.join(REC, "negatives.json"), "a", encoding="utf-8", newline="\n").write("\n")
    print("negatives ->", len(negs), "N045 written (unstamped); N044 observation added")

if __name__ == "__main__":
    main()
