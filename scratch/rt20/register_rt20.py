# -*- coding: utf-8 -*-
"""9 Sep 2026 - RT0020 worked to its own kill condition.

  372  Jessamine Co. KY Will Book H pp. 574-575 (frame 330): the FIRST settlement of the estate
       of NATHAN HUNTER decd, made with MASTIN HUNTER admr, 13 January 1853 as the heading is
       written - debits, including interest charged on notes against Richd Hunter, Nathan Hunter,
       Mildred & Atha Hunters and Emily & Atha Hunters. Total debits $615.68.
  373  Will Book H pp. 576-577 (frame 331): the close of that settlement - total credits $274.83,
       leaving $340.85 in the administrator's hands - and the clerk's certificate, March Court 1854.
  374  Will Book I pp. 236-237 (frame 492): the FINAL settlement, 27 September 1855, and THE
       DISTRIBUTION - "Distributed to" R C Fain, Wm Gibney, John Burdine, Atha Hunter, Ma[r/s]tin
       Fain, R C Fain, Wm Hunter, John Burdine, Ma[r/s]tin Fain, John Cobb, Wm Gibney.
  375  Will Book I pp. 238-239 (frame 493): its close and the November Court 1855 certificate.
                                        route RT0020, written 8 Sep 2026 15:18:59 ET
Twenty-eight blind engine runs (7 targets x 2 strong readers x 2 rounds), 84 controls, 84 passed,
0 VOID. Round 1's crops clipped the right-hand end of every line; round 2 re-cut them from a
measured column ink profile and both rounds are on the ledger. Negative N046 computed from them.
"""
import json, os, sys, hashlib, shutil
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None
import look

M372 = "media/372_1853_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_H_p575_Mastin_Hunter_admr_debits.jpg"
M373 = "media/373_1854_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_H_p576_balance_and_certificate.jpg"
M374 = "media/374_1855_final_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_I_p237_distributees.jpg"
M375 = "media/375_1855_settlement_Nathan_Hunter_estate_Jessamine_KY_Will_Book_I_p238_close_certificate.jpg"

SRCFILE = {M372: r"scratch\jess_pr_HI_img330.jpg", M373: r"scratch\jess_pr_HI_img331.jpg",
           M374: r"scratch\jess_pr_HI_img492.jpg", M375: r"scratch\jess_pr_HI_img493.jpg"}
CAPTURED = {M372: "2026-09-08T15:23:12", M373: "2026-09-08T15:24:31",
            M374: "2026-09-08T15:25:40", M375: "2026-09-08T15:26:18"}
FRAME = {M372: 330, M373: 331, M374: 492, M375: 493}
VIEW = "https://www.ancestry.com/imageviewer/collections/9066/images/004818852_{:05d}"

# target -> (media, native region [x,y,w,h], [run ids across BOTH rounds])
T = {
 "NH1853-H575-heading": (M372, [2370, 120, 2361, 290], [
   "nh1854-h575-heading__cowork-opus__20260909_204044", "nh1854-h575-heading__cowork-fable__20260909_204045",
   "nh1854-h575-heading__cowork-opus__20260909_205909", "nh1854-h575-heading__cowork-fable__20260909_205909"]),
 "NH1853-H575-hunter-debits": (M372, [2600, 880, 2131, 660], [
   "nh1854-h575-hunter-debits__cowork-opus__20260909_204045", "nh1854-h575-hunter-debits__cowork-fable__20260909_204046",
   "nh1854-h575-hunter-debits__cowork-opus__20260909_205910", "nh1854-h575-hunter-debits__cowork-fable__20260909_205911"]),
 "NH1854-H576-balance": (M373, [520, 630, 2010, 300], [
   "nh1854-h576-balance__cowork-opus__20260909_204047", "nh1854-h576-balance__cowork-fable__20260909_204048",
   "nh1854-h576-balance__cowork-opus__20260909_205911", "nh1854-h576-balance__cowork-fable__20260909_205912"]),
 "NH1854-H576-certificate": (M373, [500, 930, 2030, 590], [
   "nh1854-h576-certificate__cowork-opus__20260909_204048", "nh1854-h576-certificate__cowork-fable__20260909_204049",
   "nh1854-h576-certificate__cowork-opus__20260909_205913", "nh1854-h576-certificate__cowork-fable__20260909_205913"]),
 "NH1855-I237-heading": (M374, [2900, 830, 2312, 290], [
   "nh1855-i237-heading__cowork-opus__20260909_204050", "nh1855-i237-heading__cowork-fable__20260909_204051",
   "nh1855-i237-heading__cowork-opus__20260909_205914", "nh1855-i237-heading__cowork-fable__20260909_205915"]),
 "NH1855-I237-distribution": (M374, [2900, 2250, 2312, 1010], [
   "nh1855-i237-distribution__cowork-opus__20260909_204051", "nh1855-i237-distribution__cowork-fable__20260909_204052",
   "nh1855-i237-distribution__cowork-opus__20260909_205916", "nh1855-i237-distribution__cowork-fable__20260909_205916"]),
 "NH1855-I238-certificate": (M375, [620, 700, 2080, 610], [
   "nh1855-i238-certificate__cowork-opus__20260909_204053", "nh1855-i238-certificate__cowork-fable__20260909_204054",
   "nh1855-i238-certificate__cowork-opus__20260909_205917", "nh1855-i238-certificate__cowork-fable__20260909_205918"]),
}


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def add_media(mid):
    name = mid.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE[mid])
    dst = os.path.join(WS, "snap", "main", "media", name)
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
    n = 0
    for k, (_m, _r, ids) in T.items():
        for rid in ids:
            r = byid.get(rid)
            assert r and r.get("status") == "OK" and r.get("controls_ok"), (k, rid, r and r.get("status"))
            n += 1
    print("engine ledger: %d runs OK, every control passed" % n)

    idmap = json.load(open(os.path.join(REC, "idmap.json"), encoding="utf-8"))
    P64 = idmap["by_ahn"]["64"]
    print("ahn 64 ->", P64)

    src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    for m in (M372, M373, M374, M375):
        assert not any(s.get("id") == m for s in src), m
    sha, dims = {}, {}
    for m in (M372, M373, M374, M375):
        sha[m], dims[m] = add_media(m)
        print("media", m.split("/")[1][:34], sha[m], dims[m])

    # look.py: every unit claimed READ needs a line recording that it was opened at or
    # above native resolution. The engine showed each region at 2x its native width.
    for tid, (mid, reg, _ids) in T.items():
        e = look.note(os.path.join(WS, SRCFILE[mid]), tid,
                      "RT0020 blind-read region, shown to two strong readers at 2x native",
                      shown_px=reg[2] * 2)
        assert e["under_native"] is False, (tid, e)
    print("look.py: 7 units logged at or above native resolution")

    HOW = ("CAPTURED 8 Sep 2026 {t} ET at native resolution (research browser, tile capture, "
           "scratch/night2/rb_batch.py) from Ancestry collection 9066 browse, Jessamine County will "
           "books H-I (media 004818852), frame {f} - under route RT0020, written 8 Sep 2026 15:18:59 "
           "ET, BEFORE the capture (check P). The page numbers were read off the frames. Every quoted "
           "region below was read BLIND by cowork-opus AND cowork-fable in TWO rounds with three "
           "same-hand word controls each; 28 runs, 84 controls, 84 passed, none void. Round 1's crops "
           "clipped the right-hand end of the lines and six readers said so unprompted; round 2 re-cut "
           "them from a measured column ink profile and both rounds are on the engine ledger. ")

    NAMEDIS = ("The administrator's given name does not settle on the ink: three of the eight readers of "
               "the two headings read Mastin, three read Martin, and two bracket the letter. It is "
               "carried Ma[r/s]tin where it is quoted and neither form is adopted. ")

    src.append({
        "id": M372, "image": M372, "thumb": "mediacat/372_t.jpg", "on_server": True,
        "route_id": "RT0020", "captured": CAPTURED[M372],
        "caption": (HOW.format(t="15:23", f=330) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK H, pages 574-575: "
            "on page 575 the FIRST SETTLEMENT of the estate of NATHAN HUNTER decd - 'A settlement this day "
            "made with Ma[r/s]tin Hunter adm[r] of Nathan Hunter as per notice herewith filed'. All four "
            "readers of the heading read the date line as JANUARY 13 1853; the clerk's certificate on the "
            "next page (image 373) confirms the same settlement at MARCH COURT 1854 - the two are recorded "
            "as they stand and the tension is carried as a conflict, not resolved here. Debits: cash on "
            "hand, the sale bill, receipts of Danl Bogey, corn, a hemp brake, the hire of a negro girl for "
            "5 1/2 months, and then interest charged on notes - 'Rich[d] Hunter', 'on W[m] Gibneys note to "
            "this date', 'on Chris[man] & [C/H]rosbys', 'on Ma[r]tin & Pollard [Fain?]s', 'on NATHAN HUNTER "
            "& [S/L] Lands', 'on MILDRED & ATHA HUNTERS', 'EMILY & ATHA HUNTERS'. Total Debits $615.68. "
            + NAMEDIS +
            "RESEARCH CONTEXT on ahn 64 (Thomas Hunter): NO THOMAS HUNTER is named anywhere in the read "
            "regions (negative N046 carries the coverage). The Hunters this page does name - Richard, "
            "Nathan, Mildred, Atha and Emily - are new to the project and none is on the chart. The credits "
            "column of page 575 (vouchers 1-28: fee bills and creditors' receipts) was NOT read blind and "
            "is not claimed; nor is page 574."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 330; viewer " + VIEW.format(330) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book H, p. 575, settlement of Ma[r/s]tin Hunter, "
            "administrator of Nathan Hunter deceased, dated 13 January 1853 on the entry and confirmed March "
            "Court 1854 (p. 576); Ancestry collection 9066, Jessamine County will books H-I, image 330 "
            "(frame 330 = pp. 574-575); captured 8 Sep 2026 after the route line was written."),
        "transcription": ("[575] January 13 1853 / A settlement this day made with Ma[r/s]tin Hunter adm[r] / "
            "of Nathan Hunter as per notice herewith filed / Debits / ... / \" \" hire negro Girl 5 1/2 months | "
            "22 | 50 / \" \" Rich[d] Hunter | 1 | 00 / \" Interest on money used by him | 2 | 40 / \" Do on W[m] "
            "Gibneys note to this date | | 22 / \" \" on Chris[man] & [C/H]rosbys Do Do | 3 | 66 / \" \" on "
            "Ma[r]tin & Pollard [Fain/Tann?]s \" | | 53 / \" \" on Nathan Hunter & [S/L] Lands \" | 4 | 27 / \" \" "
            "on Mildred & Atha Hunters \" | | 19 / \" \" Emily & Atha Hunters \" | | 69 / Total Debits | 615 | 68   "
            "[Only the heading and the lower debit block above lie inside regions read blind by two strong "
            "readers in two rounds; brackets carry the readers' forms where they differ. The first six debit "
            "lines and the whole credits column are the orchestrator's screen read and are NOT quoted here.]"),
        "people": [{"id": P64, "basis": "context"}],
    })

    src.append({
        "id": M373, "image": M373, "thumb": "mediacat/373_t.jpg", "on_server": True,
        "route_id": "RT0020", "captured": CAPTURED[M373],
        "caption": (HOW.format(t="15:24", f=331) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK H, pages 576-577: the "
            "top of page 576 closes the Nathan Hunter settlement begun on page 575 (image 372). 'Total Credits "
            "$274.83'; 'Taken Debits $615.68, leaves in the hands of the administrator the sum of $340.85'; "
            "signed A. Wake P.J.J.C.C. Both readers of the block checked the arithmetic on the page itself - "
            "615.68 minus 274.83 is 340.85 exactly - so the three figures corroborate one another. Then the "
            "clerk's certificate: 'State of Kentucky, Jessamine County Court Sct MARCH COURT 1854. I certify "
            "that the foregoing settlement with the adm[r] of NATHAN HUNTER dec[d] having been returned & laid "
            "over one Court for exceptions & none being taken, was at the present Term, approved confirmed & "
            "ordered to record & is with this certificate duly recorded in my office. M. T. Lowry C.J.C.C.' "
            "The year's last digit was cut off by the round-1 crop and both round-2 readers give 4. NO HEIR "
            "AND NO DISTRIBUTION is named on this page: the whole $340.85 stayed in the administrator's hands "
            "until the final settlement of 1855 (image 374). RESEARCH CONTEXT on ahn 64: nobody on the chart "
            "is named. The Horine settlement lower on the page and page 577 are not read blind and not claimed."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 331; viewer " + VIEW.format(331) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book H, p. 576, conclusion and clerk's certificate of the "
            "settlement of the administrator of Nathan Hunter deceased, March Court 1854; Ancestry collection "
            "9066, Jessamine County will books H-I, image 331 (frame 331 = pp. 576-577); captured 8 Sep 2026 "
            "after the route line was written."),
        "transcription": ("at 5 per cent | 13 | 09 / Total Credits | $274 | 83 / Taken Debits $615.68, leaves in "
            "the hands / of the administrator the sum of | $340 | 85 / A. Wake P.J.J.C.C. / State of Kentucky / "
            "Jessamine County Court Sct March Court 1854 / I certify that the foregoing settlement with the "
            "adm[r] / of Nathan Hunter dec[d] having been returned & laid over / one Court for exceptions & none "
            "being taken, was at the / present Term, approved confirmed & ordered to record / & is with this "
            "certificate duly recorded in my office / M. T. Lowry C.J.C.C.   [Both blocks lie inside regions read "
            "blind by two strong readers in two rounds. The signature line 'A. Wake P.J.J.C.C.' is clipped at the "
            "foot of the balance crop and is read whole only by the certificate readers of the facing entries; "
            "'administrator' is read singular by three readers and possibly plural by one.]"),
        "people": [{"id": P64, "basis": "context"}],
    })

    src.append({
        "id": M374, "image": M374, "thumb": "mediacat/374_t.jpg", "on_server": True,
        "route_id": "RT0020", "captured": CAPTURED[M374],
        "caption": (HOW.format(t="15:25", f=492) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK I, pages 236-237: on "
            "page 237 the FINAL SETTLEMENT of the estate of NATHAN HUNTER decd - THE RECORD RT0020 WAS WRITTEN "
            "FOR. 'September 27th 1855. A Settlement this day made with Ma[r/s]tin Hunter Adm[r] of Nathan "
            "Hunters Dec[d] Estate, agreeably to a notice herewith filed.' The single debit is the balance of "
            "the previous settlement. The credits run as numbered vouchers, and from voucher 15 the clerk "
            "heads them 'DISTRIBUTED TO': R C Fain 15 $8.50; Wm Gibney 16 $7.50; John Burdine 17 $40.00; ATHA "
            "HUNTER 18 $113.00; Ma[r/s]tin Fain 19 $30.00; R C Fain 20 $3.00; WM HUNTER 21 $3.00; John Burdine "
            "22 $3.00; Ma[r/s]tin Fain 23 $3.00; John Cobb 24 $13.25; Wm Gibney 25 $3.00; 'Amount of Credits "
            "carried over $196.33 1/2'. All four blind readers of the block give the same names in the same "
            "order. NO THOMAS HUNTER IS AMONG THE DISTRIBUTEES - this is what negative N046 rests on. "
            + NAMEDIS +
            "The two Hunters who take a share, ATHA HUNTER and WM HUNTER, are new to the project and neither "
            "is on the chart; Fain, Gibney, Burdine and Cobb are not Hunters and are, by the ordinary reading "
            "of such a list, sons-in-law or assignees - the page does not say which. One reader flagged an "
            "arithmetic tension it could not settle: the twelve amounts as read sum to more than the "
            "$196.33 1/2 carried over, so either the $113.00 or the total's first digit is misread; both are "
            "carried as written and neither is corrected. RESEARCH CONTEXT on ahn 64: nobody on the chart is "
            "named. Vouchers 1-14 (fee bills, sheriff's receipts, witness attendance) and vouchers 26-30 below "
            "the read block were NOT read blind and are not claimed; nor is page 236."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 492; viewer " + VIEW.format(492) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book I, p. 237, final settlement of Ma[r/s]tin Hunter, "
            "administrator of Nathan Hunter deceased, 27 September 1855, with the distribution among the "
            "heirs, continued on p. 238 and confirmed November Court 1855; Ancestry collection 9066, Jessamine "
            "County will books H-I, image 492 (frame 492 = pp. 236-237); captured 8 Sep 2026 after the route "
            "line was written."),
        "transcription": ("September 27th 1855 / A Settlement this day made with Ma[r/s]tin Hunter Adm[r] of / "
            "Nath[a/e]n Hunters Dec[d] Estate, agreeably to a notice herewith filed / ... / Cl[k]s Do | 14 | 1 | 90 / "
            "Distributed to R C Fain | 15 | 8 | 50 / W[m] Gibney | 16 | 7 | 50 / John Burdine | 17 | 40 | 00 / "
            "Atha Hunter | 18 | 113 | 00 / Ma[r/s]tin Fain | 19 | 30 | 00 / R C Fain | 20 | 3 | 00 / W[m] Hunter "
            "| 21 | 3 | 00 / John Burdine | 22 | 3 | 00 / Ma[r/s]tin Fain | 23 | 3 | 00 / John Cobb | 24 | 13 | 25 / "
            "W[m] Gibney | 25 | 3 | 00 / Amount of Credits carried over | $196 | 33 1/2 / Amount credits brought "
            "forward | [clipped]   [Every line above lies inside a region read blind by two strong readers in two "
            "rounds; brackets carry the readers' forms where they differ. The vowel in Nath[a/e]n is read a by "
            "two readers and e by two. The given name at voucher 18 is read Atha by three readers and A[l]tha by "
            "one.]"),
        "people": [{"id": P64, "basis": "context"}],
    })

    src.append({
        "id": M375, "image": M375, "thumb": "mediacat/375_t.jpg", "on_server": True,
        "route_id": "RT0020", "captured": CAPTURED[M375],
        "caption": (HOW.format(t="15:26", f=493) + "JESSAMINE COUNTY, KENTUCKY, WILL BOOK I, pages 238-239: the "
            "top of page 238 closes the final settlement begun on page 237 (image 374) - 'my fee for this "
            "settlement 1.50; Commission on this Sum $321.96 at 5 per cent 16.09; $338.05; Taken from Debits "
            "above leaves in the hands of the Adm[r] the sum of $2.80. A. Wake P.J.J.C.C.' - and carries the "
            "clerk's certificate: 'State of Kentucky, Jessamine County Court Sct NOVEMBER COURT 1855. I certify "
            "that the foregoing Settlement with NATHAN HUNTER Adm[r] having been returned noted & laid over one "
            "Court for Exceptions & none being taken was at this Term approved and Confirmed by the Court and "
            "ordered to record and is with this Certificate duly recorded in my Office. M. T. Lowry C.J.C.C.' "
            "Both blind readers give 'Settlement with Nathan Hunter Admr' - the clerk has written the "
            "DECEDENT'S name where the administrator's belongs; it is recorded as written and not corrected. "
            "The page closes the estate: the balance is down to $2.80. RESEARCH CONTEXT on ahn 64: nobody on "
            "the chart is named. The Samuel E. Carrol and John Ogle settlements lower on the page, and page "
            "239, are not read blind and not claimed."),
        "repository": "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' (collection 9066), browse Jessamine > will books H-I, media 004818852, frame 493; viewer " + VIEW.format(493) + "; original microfilm by the Genealogical Society of Utah from the county clerk's volume",
        "citation": ("Jessamine County, Kentucky, Will Book I, p. 238, conclusion and clerk's certificate of the "
            "final settlement of the estate of Nathan Hunter deceased, November Court 1855; Ancestry collection "
            "9066, Jessamine County will books H-I, image 493 (frame 493 = pp. 238-239); captured 8 Sep 2026 "
            "after the route line was written."),
        "transcription": ("State of Kentucky / Jessamine County Court Sct November Court 1855~ / I certify that "
            "the foregoing Settlement with Nathan Hunter Adm[r] / having been returned noted & laid over one "
            "Court for Exceptions & none being / taken was at this Term approved and Confirmed by the Court and "
            "ordered / to record and is with this Certificate duly recorded in my Office / M. [T] Lowry C.J.C.C.   "
            "[Read blind by two strong readers in two rounds. The month and year are unambiguous to every reader. "
            "The clerk's middle initial is read T by three readers and left open between T and J or F by one. The "
            "fee, commission and $2.80 balance above the certificate are the orchestrator's screen read and are "
            "NOT quoted as a blind reading.]"),
        "people": [{"id": P64, "basis": "context"}],
    })

    json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("sources ->", len(src))

    pers = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
    hit = 0
    for p in pers:
        if p.get("ahn") and p["ahn"][0] == 64:
            p["source_ids"] = sorted(set((p.get("source_ids") or []) + [M372, M373, M374, M375]))
            hit += 1
    assert hit == 1, hit
    json.dump(pers, open(os.path.join(REC, "persons.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("persons -> ahn 64 carries 372-375 as context")

    rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
    TWO = ("Read blind in two rounds by cowork-opus and cowork-fable, three same-hand word controls each; "
           "four runs, twelve controls, all passed. ")

    def R(rid, text, note):
        mid, (x, y, ww, hh), ids = T[rid][0], (T[rid][1][0], T[rid][1][1], T[rid][1][2], T[rid][1][3]), T[rid][2]
        w, h = dims[mid]
        rd.append({
            "reading_id": rid, "image": mid, "image_sha256": sha[mid],
            "box_fractional": [round(x / w, 4), round(y / h, 4), round((x + ww) / w, 4), round((y + hh) / h, 4)],
            "scale": 2, "text_read": text, "note": note,
            "hand": "handwritten", "engine_targets": ids,
        })

    R("NH1853-H575-heading",
      "January 13 1853 / A settlement this day made with Ma[r/s]tin Hunter adm[r] / of Nathan Hunter as per notice herewith filed   [left margin: 575]",
      TWO + "All four readers read the date line as January 13 1853 and the year's final digit as a 3 "
            "(two of them saying explicitly it is not a 2 and not a 5). The clerk's certificate on page 576 "
            "(reading NH1854-H576-certificate) puts the same settlement at March Court 1854. Both are recorded "
            "as written; the tension is a conflict on the record, not a reading dispute - no reader was "
            "uncertain. The administrator's given name is DISPUTED on the ink and is carried Ma[r/s]tin.",
      )
    R("NH1853-H575-hunter-debits",
      "\" \" hire negro Girl 5 1/2 months | 22 | 50 / \" \" Rich[d] Hunter | 1 | 00 / \" Interest on money used by him | 2 | 40 / "
      "\" Do on W[m] Gibneys note to this date | | 22 / \" \" on Chris[man/imon] & [C/H]rosbys Do Do | 3 | 66 / "
      "\" \" on Ma[r]tin & Pollard [Fain/Tann?]s \" | | 53 / \" \" on Nathan Hunter & [S/L] Lands \" | 4 | 27 / "
      "\" \" on Mildred & Atha Hunters \" | | 19 / \" \" Emily & Atha Hunters \" | | 69 / Total Debits | 615 | 68",
      TWO + "The Hunters named in the interest lines are Rich[ar]d, Nathan, Mildred, Atha and Emily. No Thomas. "
            "Four readers, four spellings of the two doubtful surnames; each is carried in brackets and none is "
            "adopted. All four give Total Debits 615.68, which the page 576 balance block confirms arithmetically.")
    R("NH1854-H576-balance",
      "at 5 per cent | 13 | 09 / Total Credits | $274 | 83 / Taken Debits $615.68, leaves in the hands / "
      "of the administrator the sum of | $340 | 85 / [signature, clipped at the foot of the crop] A. Wa[k]e P. [...]",
      TWO + "Round 1's crop cut the cents off both money figures and both readers said so; round 2's crop "
            "carries the whole ruled column and both readers give 274.83 and 340.85. Two readers checked the "
            "page's own arithmetic unprompted - 615.68 minus 274.83 is 340.85 exactly - so the three figures "
            "corroborate each other on the document rather than on a reader's confidence.")
    R("NH1854-H576-certificate",
      "State of Kentucky / Jessamine County Court Sct March Court 1854 / I certify that the foregoing settlement with the adm[r] / "
      "of Nathan Hunter dec[d] having been returned & laid over / one Court for exceptions & none being taken, was at the / "
      "present Term, approved confirmed & ordered to record / & is with this certificate duly recorded in my office / M. T. Lowry C.J.C.C.",
      TWO + "The year's final digit fell outside the round-1 crop and both round-1 readers bracketed it as a 2; "
            "with the full width in front of them both round-2 readers give 4, one at high confidence. MARCH "
            "COURT 1854 is the reading adopted. Every reader reads the decedent as Nathan Hunter and states "
            "there is no -iel termination.",
      )
    R("NH1855-I237-heading",
      "September 27th 1855 / A Settlement this day made with Ma[r/s]tin Hunter Adm[r] of / Nath[a/e]n Hunters Dec[d] Estate, agreeably to a notice herewith filed",
      TWO + "The date is unambiguous to all four readers. The administrator's given name splits two and two "
            "between Mastin and Martin and is carried Ma[r/s]tin. The decedent's vowel splits two and two "
            "between Nathan and Nathen; the surrounding records (the H 575 heading and both certificates) all "
            "read Nathan, so Nathan is used in prose and the variant is kept here.")
    R("NH1855-I237-distribution",
      "Cl[k]s Do | 14 | 1 | 90 / Distributed to R C Fain | 15 | 8 | 50 / W[m] Gibney | 16 | 7 | 50 / John Burdine | 17 | 40 | 00 / "
      "Atha Hunter | 18 | 113 | 00 / Ma[r/s]tin Fain | 19 | 30 | 00 / R C Fain | 20 | 3 | 00 / W[m] Hunter | 21 | 3 | 00 / "
      "John Burdine | 22 | 3 | 00 / Ma[r/s]tin Fain | 23 | 3 | 00 / John Cobb | 24 | 13 | 25 / W[m] Gibney | 25 | 3 | 00 / "
      "Amount of Credits carried over | $196 | 33 1/2 / Amount credits brought forward | [clipped]",
      TWO + "THE DECISIVE READING OF ROUTE RT0020. All four readers give the same eleven distributee lines in "
            "the same order, with the same voucher numbers. Two Hunters take a share - Atha Hunter ($113.00) "
            "and Wm Hunter ($3.00) - and there is NO THOMAS HUNTER. One reader flagged, without resolving it, "
            "that the amounts as read sum to more than the stated carry-over, so either the $113.00 or the "
            "$196.33 1/2 carries a misread digit; both are recorded as written and neither is corrected. The "
            "given name at voucher 18 is read Atha by three readers and A[l]tha by one.")
    R("NH1855-I238-certificate",
      "State of Kentucky / Jessamine County Court Sct November Court 1855~ / I certify that the foregoing Settlement with Nathan Hunter Adm[r] / "
      "having been returned noted & laid over one Court for Exceptions & none being / taken was at this Term approved and Confirmed by the Court and ordered / "
      "to record and is with this Certificate duly recorded in my Office / M. [T] Lowry C.J.C.C.",
      TWO + "The month and year are unambiguous to every reader. Both round-2 readers give 'Settlement with "
            "NATHAN HUNTER Admr' - the clerk wrote the decedent's name where the administrator's belongs. It is "
            "recorded as written; it is not evidence that the administrator was called Nathan, because the same "
            "clerk's certificate on page 576 says 'with the adm[r] of Nathan Hunter dec[d]'.")

    json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("readings ->", len(rd))
    print("DONE")


main()
