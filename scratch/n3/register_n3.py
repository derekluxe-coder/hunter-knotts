# -*- coding: utf-8 -*-
"""6 Sep 2026, morning session (takeover after the night session stopped at 03:05 ET), batch N3 - lane B (free archives).

Routes RT0006-RT0010 were written at 04:15:35 ET (tools/route.py) BEFORE the captures (Archive.org page images fetched
04:16:57-04:23:50 ET, native JP2 -> JPG, pixel-identical on the laptop; the delivery adds a C2PA metadata block so the byte
md5 differs - the pixel md5 was compared instead).

  353  Fairview Cemetery burial register, SIGS transcription vol. 6 (1910-1919), printed p. 112: Wm. H. Stephens (bur 7 Oct 1910)
       and Ulysisis Grant Stephens (bur 22 Sep 1917)                                                   route RT0007
  354  the same, vol. III (1881-1890), printed p. 83: Felindia/Filindea Stephens (24 May 1888; ** died 16 Jan 1888)  RT0006
  355  the same, vol. III, printed p. 59: Harriet Moore (24 Jul 1889; born New York; 63)                RT0009
  356  the same, vol. 2 (1866-1880), printed p. 66: the Moore entries (first part)                    RT0010
  357  the same, vol. 2, printed p. 67: the Moore entries (second part) - NO James W. Moore (N043)     RT0010
  358  History of the Ohio Falls Cities and Their Counties, vol. II (1882), p. 557: the William H. Stephens sketch  RT0008
  359  the same, p. 159: New Albany city council, Sixth Ward, 'William H. Stephens, Sr ... 1878-81'   RT0008

THE SOURCES ARE DERIVATIVE: a typed transcription of the cemetery's burial register (SIGS, 1991-1998) and a published county
history (1882). Under CONFIDENCE_POLICY the facts they carry are PROBABLE; they corroborate, they do not confirm. Every new
event is PROBABLE. New conflicts: C057 (Felinda's birthplace: Ohio 1880 / Pennsylvania 1888 register and the 1900 census of
her son), C058 (her day of death: 15 Jan index / 16 Jan register note), C059 (William H. Stephens's birthplace: England on
the census and his certificate / Ireland in the 1882 sketch). N043 (James W. Moore is not among the Moore burials of 1866-1880
in the register) is written by register_n3_neg.py after the strong reads, not here. Record edits ONLY in record/ and the media copies."""
import json, os, sys, hashlib, shutil, re
from PIL import Image
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")
CAP = os.path.join(WS, "scratch", "n3", "captures")
Image.MAX_IMAGE_PIXELS = None

M353 = "media/353_Fairview_register_SIGS_vol6_p112_Stephens_WmH_1910_UGrant_1917.jpg"
M354 = "media/354_Fairview_register_SIGS_vol3_p83_Stephens_Felindia_1888.jpg"
M355 = "media/355_Fairview_register_SIGS_vol3_p59_Moore_Harriet_1889.jpg"
M356 = "media/356_Fairview_register_SIGS_vol2_p66_Moore_block.jpg"
M357 = "media/357_Fairview_register_SIGS_vol2_p67_Moore_block.jpg"
M358 = "media/358_Ohio_Falls_Cities_1882_vII_p557_Stephens_William_H_sketch.jpg"
M359 = "media/359_Ohio_Falls_Cities_1882_vII_p159_New_Albany_council_Stephens.jpg"
CAPTURED = {M353: "2026-09-06T04:16:57", M354: "2026-09-06T04:17:01", M355: "2026-09-06T04:17:02", M356: "2026-09-06T04:17:06",
            M357: "2026-09-06T04:17:07", M358: "2026-09-06T04:17:10", M359: "2026-09-06T04:23:50"}
ROUTE = {M353: "RT0007", M354: "RT0006", M355: "RT0009", M356: "RT0010", M357: "RT0010", M358: "RT0008", M359: "RT0008"}
IMG338 = "media/338_Stephens_William_H_1910_Indiana_death_certificate.jpg"
IMG296 = "media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg"
FS45 = "familysearch:ark:/61903/1:1:VZ7V-MCJ"

CAPTURE = ("captured 6 Sep 2026 (morning session, lane B) from the Internet Archive's page images (the JP2 derivative of the scanned "
           "volume, native resolution) after the route line was written")
KEY3 = ("The volume's INSTRUCTIONS FOR USE (read in the Archive.org OCR text of the front matter, not on a registered image): the entries are "
        "an alphabetical list of burials with, in order, Name; Burial Number (chronological); Birthplace, Deathplace or Residence (when given); "
        "Age (when given); Date of Burial (may include re-burials); Plat P, Range R, Lot L, Grave G; Lot Owner in parentheses ('not found in "
        "the burial register, but were researched and added by the editors'); Disease ('spelled as written in the register'); Physician; "
        "Editor's Notes after '**' ('information gleaned from local church records, newspapers, editor's personal files, etc.'). "
        "'Spelling has not been corrected.'")
KEY6 = ("The volume's INSTRUCTIONS FOR USE (read in the Archive.org OCR text of the front matter, not on a registered image): Name; Burial "
        "Number; Age; Birthplace, Death Place or Residence; Date of Burial; Plat p, Range r, lot, grave; Lot Owner ('not found in the burial "
        "register, but were researched and added by editors'); Disease ('spelled as written in the register'); Physician; Undertakers; "
        "Obituaries ('when found in the newspapers by the editors'); Editors' Notes after '**'. 'Spelling has not been corrected.'")
KEY2 = ("The volume's INSTRUCTIONS FOR USE (read in the Archive.org OCR text of the front matter, not on a registered image): Name; Burial "
        "Number ('1866 and early 1867 there is no register, thus these burials have no number'); Birthplace, Deathplace or Residence; Age; "
        "Date of Burial; Plat/Range/Lot/Grave or 'Public Ground, a vault, a City Row, Buried by County, etc.'; Lot Owner in parentheses "
        "(added by the editors); Disease; Physician; Editor's Notes after '**'. 'Spelling has not been corrected.'")
SIGS = ("Fairview Cemetery (New Albany, Indiana) burial register, as transcribed and published by the Southern Indiana Genealogical Society "
        "for the Indiana Southern Counties Collection ('Index created using the original cemetery records obtained from Fairview Cemetery'); "
        "digitized by the New Albany-Floyd County Public Library, Indiana History Room, on Archive.org")
READ_PRINT = "Orchestrator read at native resolution (printed, typed transcription; the OCR cross-check applies; no blind handwriting read is owed under check Q)."
DERIV = ("A TYPED TRANSCRIPTION of the cemetery's register (SIGS, published 1991-1998), not the register itself: derivative, so PROBABLE "
         "(CONFIDENCE_POLICY); it corroborates and it leads, it does not confirm. The register book at the Fairview Cemetery office (800 E. "
         "6th Street, New Albany) is the image owed.")

def add_media(name):
    src = os.path.join(CAP, name)
    dst = os.path.join(WS, "snap", "main", "media", name)
    assert os.path.exists(src), src
    shutil.copyfile(src, dst)
    im = Image.open(dst); w, h = im.size
    t = im.copy(); t.thumbnail((400, 400)); t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16], (w, h)

def main():
    idmap = json.load(open(os.path.join(REC, "idmap.json")))
    P = {a: idmap["by_ahn"][str(a)] for a in (42, 43, 44, 45)}
    # conflict ids are allocated FIRST so the captions and bases can name them; the prose below was drafted with the
    # placeholders C057 / C058 / C059 and fix() maps them to the ids actually allocated
    cf0 = json.load(open(os.path.join(REC, "conflicts.json"), encoding="utf-8"))
    nc0 = max(int(c["conflict_id"][1:]) for c in cf0 if str(c.get("conflict_id", "")).startswith("C")) + 1
    C45B, C45D, C44B = f"C{nc0:03d}", f"C{nc0+1:03d}", f"C{nc0+2:03d}"
    _map = {"C057": C45B, "C058": C45D, "C059": C44B}
    def fix(o):
        if isinstance(o, str): return re.sub(r"C05[789]", lambda m: _map[m.group(0)], o)
        if isinstance(o, list): return [fix(x) for x in o]
        if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
        return o
    # ---- media + sources
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    for m in (M353, M354, M355, M356, M357, M358, M359):
        assert not any(s["id"] == m for s in src), m
    dims = {}
    for m in (M353, M354, M355, M356, M357, M358, M359):
        sha, wh = add_media(m.split("/", 1)[1]); dims[m] = wh; print("media", m[:60], sha, wh)
    def S(mid, caption, citation, transcription, attached, extra=None, tnote=None):
        d = {"id": mid, "image": mid, "thumb": "mediacat/" + mid.split("/")[1].split("_")[0] + "_t.jpg", "on_server": True,
             "caption": caption, "repository": "Archive.org (Internet Archive), free; " + CAPTURE, "citation": citation,
             "transcription": transcription, "attached_to": attached, "verified_against_image": READ_PRINT,
             "route_id": ROUTE[mid], "captured": CAPTURED[mid], "hand": "printed"}
        if tnote: d["transcription_note"] = tnote
        if extra: d.update(extra)
        src.append(fix(d))
    S(M353,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 999x1352) - FAIRVIEW CEMETERY BURIAL REGISTER, SIGS "
      "transcription, Volume 6 (1910-1919), printed page 112, the STEPHENS entries: 'STEPHENS, Wm. H.; 14917; 81 yrs; bur 7 Oct 1910; p 7 r 6 lot 6 "
      "grave 1; William H. Stephens trans. to Wm. H. Stephens, Jr. N 12' 20 Jun 1907; Catarrhal pneumonia; Dr. Wm. Moore; Lottich Bros.' - "
      "WILLIAM H. STEPHENS (ahn 44), the burial his own death certificate (image 338) records: the same date (7 Oct 1910), the same age (81), the "
      "cause the certificate's clerk wrote as [C/K]atarrhal pneumonia, the physician 'Dr. Wm. Moore' and the undertaker 'Lottich Bros.' - the "
      "two names on the certificate that were read wrongly at first ('[?]ilgore', '[S]ellick'): re-read with these names as the key, the "
      "certificate's strokes fit Moore and Lottich and not the earlier readings (E0293, E0288). Lot P7 R6 L6 (transferred to Wm. H. Stephens Jr. "
      "in 1907), the family lot: his wife's 1888 entry names the same lot (image 354). On the same page: 'STEPHENS, Ulysisis Grant; 16760; 53 yrs; "
      "bur 22 Sep 1917; p 7 r 6 lot 6 grave 5 - 7ft.; Wm. H. Stephens to Wm H. Stephens, Jr. N 12' 20 Jun 1907, priveledge to Grant Stephens and "
      "wife 16 Aug 1917; Pulm. TB; Dr. W. C. Winstandley; Lottich Bros.' - Grant Stephens, the informant on his father's certificate, buried in the "
      "same lot seven years later. " + DERIV,
      "Fairview Cemetery, New Albany, Indiana, burial register, Southern Indiana Genealogical Society transcription, Fairview Cemetery Volume 6, "
      "1910/01/01-1919/12/31 (SIGS, 1998), p. 112, entries STEPHENS, Wm. H. (burial no. 14917) and STEPHENS, Ulysisis Grant (burial no. 16760); "
      "Archive.org item fairview-cemetery-volume-6-1910-01-01-1919-12-31, leaf 0117 of the JP2 set; " + CAPTURE + ".",
      "FAIRVIEW CEMETERY VOLUME 6 · SOUTHERN INDIANA GENEALOGICAL SOCIETY · 112 · STEPHENS, Frank (Inft.); 17175; bur 7 Jan 1919; p 6 r 27 lot 11 "
      "single grave; Stillborn; Dr. J. H. Ashabranner; Geo. B. Shrader (BIRTHS 7 JAN 1919 CH 13 29 Elwood and Cath. Arnold, b 7 Jan 1919) · STEPHENS, "
      "George; 16010; 78 yrs; bur 14 Jan 1915; p 5 r 3 lot N 9 ft. of 13 grave 2; Lucinda Weaver; Cerebro hemorrhage; Dr. E. P. Easley; Geo. B. "
      "Shrader · STEPHENS, Joseph; 16600; 8 days; bur 14 Mar 1917; p 6 r betweem 1 & 2 lot Gore grave __; William Stephens; Premature birth; Dr. P. H. "
      "Schoen; Lottich Bros. · STEPHENS, Mildred V.; 16817; 42 yrs; bur 12 Dec 1917; p 6 r 16 lot 8 grave 5; Pulm. TB; Dr. P. H. Schoen; Geo. B. "
      "Shrader (NADL 10 Dec p 1 c 7 and 13 Dec p 4 c 3 Wife of William Stephens died at home, 214 W. 8th Street. Four sons and 2 daughters by a former "
      "marriage.; PP 19 Dec 1917) · STEPHENS, Ollie; 15151; 24 or 27 yrs; res. Louisville, Kentucky; bur 1 Aug 1911; p12 r 23 lot 4 single grave; Purpura "
      "hemorrdagica; Dr. C. C. Howard; C. Schildt & Sons (PP 1 AUG 1911 p 5 c 3 Parents Mr. and Mrs. John Stephens, a sister, Mrs. Frank Lechner.) · "
      "STEPHENS, Ulysisis Grant; 16760; 53 yrs; bur 22 Sep 1917; p 7 r 6 lot 6 grave 5 - 7ft.; Wm. H. Stephens to Wm H. Stephens, Jr. N 12' 20 Jun "
      "1907, priveledge to Grant Stephens and wife 16 Aug 1917; Pulm. TB; Dr. W. C. Winstandley; Lottich Bros. · STEPHENS, Willard; 15258; 12 days; bur "
      "21 Jan 1912; p 10 r 9 lot 22 grave 3; Sarilda Bridges; Inflamation of Stomach; Dr. J. H. Ashabranner; Frank A. Kraft · STEPHENS, Wm. H.; 14917; "
      "81 yrs; bur 7 Oct 1910; p 7 r 6 lot 6 grave 1; William H. Stephens trans. to Wm. H. Stephens, Jr. N 12' 20 Jun 1907; Catarrhal pneumonia; Dr. "
      "Wm. Moore; Lottich Bros. · STEPHENSON, Charles; 15480; 43 yrs; bur 3 Dec 1912; p 11 r 15 lot 43 county grave; Pulm. TB; Dr. F. W. Hazelwood; "
      "Newland Gwin (NAWL 11 DEC 1912 p 6 c 1 Died at home of his brother, Wm. Stevenson, 3 December, 518 Bank St.) · [the page continues with "
      "STEPROE, STEVENS, STEVENSON, STEWARD and STEWART entries, transcribed on the image]",
      [P[44]], tnote=KEY6 + " The transcription above carries the page header and every STEPHENS/STEPHENSON entry verbatim; the entries below them on the page are on the image and are not about this family.")
    S(M354,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 1057x1293) - FAIRVIEW CEMETERY BURIAL REGISTER, SIGS "
      "transcription, Volume III (1881-1890), printed page 83: 'Stephens, Felindia/Filindea; 9457; born Penn.; 55; 24 May 1888; P7 R6 L6 (William "
      "H. Stephens); Consumption; Dr. Cook ** died 16 Jan 1888' - FELINDA (JOHNSON) STEPHENS (ahn 45): her burial in her husband's lot P7 R6 L6 "
      "(the lot owner 'William H. Stephens' is the editors' addition), aged 55 as in the Indiana Death Index (E0296), with THREE things the record did "
      "not have: a birthplace, 'Penn.' (against 'Ohio' in the 1880 census, C057; her son Harry's 1900 census gives his mother's birthplace as "
      "Pennsylvania on the image); the editors' note '** died 16 Jan 1888' (against the index's 15 Jan 1888, C058); and the date-of-burial field "
      "'24 May 1888', four months after the death - the register says nothing of a vault for her, though this volume marks vault holdings in other "
      "entries ('put in vault'). The name is transcribed 'Felindia/Filindea' - the two spellings the transcribers read in the register. " + DERIV,
      "Fairview Cemetery, New Albany, Indiana, burial register, Southern Indiana Genealogical Society transcription, Fairview Cemetery Volume III, "
      "1881/01/01-1890/12/31 (SIGS, 1994), p. 83, entry Stephens, Felindia/Filindea (burial no. 9457); Archive.org item "
      "fairview-cemetery-volume-3-1881-01-01-1890-12-31, leaf 0086 of the JP2 set; " + CAPTURE + ".",
      "Stamper, Mariah; 7880; born Kentucky; 65; 5 Aug 1881; P8 R16 L14 (Richard McGill); Abcess of Foot; Dr. Sloan · Stamper, Roy; 9019; 5m; 23 Jul "
      "1886; P7 R3 L8 (Margaret Walker); chola Infantum; E. P. Easley ** son of Harvey & P. Welker Stamper · [Stanford, Stanger, Stanley, Stanly, "
      "Stanton, Stape, Stark, Starr, Stauber, Steele, Stein entries on the image] · Stephens, Chas.; 9627; 9; 2 Jan 1889; by the county P11 R11 L58 · "
      "Stephens, Felindia/Filindea; 9457; born Penn.; 55; 24 May 1888; P7 R6 L6 (William H. Stephens); Consumption; Dr. Cook ** died 16 Jan 1888 · "
      "Stephens, James; 7764; 19; 2 Feb 1881; County P11 R12 G8; Consumption; Dr. Birney · Stephens, Jos. i/o; 9198; still born; 30 Apr 1887; grave "
      "between 1 & 2 P6 (Wm. Stephens); Geo. Cannon ** dau. of Joseph W. & Maggie Adams Stephens · Stephens, Joseph E.; 8498; 19m; 20 May 1884; P6 "
      "Between R1 & 2; Hooping Cough; Dr. Cannon ** son of Joseph W. & Maggie Adams Stephens · Fairview Cemetery, Volume III · 83",
      [P[45], P[44]], tnote=KEY3 + " Every Stephens entry on the page is transcribed verbatim; the other surnames are on the image.")
    S(M355,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 1068x1314) - FAIRVIEW CEMETERY BURIAL REGISTER, SIGS "
      "transcription, Volume III (1881-1890), printed page 59, first entry: 'Moore, Harriet; 9770; born New York; 63; 24 Jul 1889; P10 R2 N1/2 of L15 "
      "G2 (Henry O. Moore); Typhoid Fever; Needham' - HARRIET (BARNABY) MOORE (ahn 43): the first record of her own on this card (it carried only her "
      "daughter Mattie's 1922 certificate, image 321, which names the mother 'Hen[?]t B[a/o]rn[e/a][?]y, born N.Y.'). Born New York as her daughter's "
      "certificate says; aged 63 in July 1889, so born about 1826, the year the card carried; buried 24 Jul 1889, in the lot of Henry O. Moore (the "
      "editors' addition - a lead: Henry O. Moore, 55 in 1907, is buried in the same lot per volume 5, not captured); typhoid fever; the physician's "
      "name 'Needham'. No maiden name in the entry. " + DERIV,
      "Fairview Cemetery, New Albany, Indiana, burial register, Southern Indiana Genealogical Society transcription, Fairview Cemetery Volume III, "
      "1881/01/01-1890/12/31 (SIGS, 1994), p. 59, entry Moore, Harriet (burial no. 9770); Archive.org item fairview-cemetery-volume-3-1881-01-01-1890-12-31, "
      "leaf 0062 of the JP2 set; " + CAPTURE + ".",
      "Moore, Harriet; 9770; born New York; 63; 24 Jul 1889; P10 R2 N1/2 of L15 G2 (Henry O. Moore); Typhoid Fever; Needham · Moore, Kate; 10141; 27; "
      "18 Dec 1890; P10 R8 L28; Consumption; Stewart · Moore, Jessy & Emely c/o (Eva); 9005; still born; 23 Jun 1886; P5 R14 L11; R. C. Knoefel ** dau. "
      "of Jesse Walter & Emily Skiltz Moore · Moore, Mary Ann; 8075; died Kentucky; 63; 7 May 1882; P8 R17 L1 (Mary A. Moore); Brights Kidneys; Dr. R. "
      "B. Pusey · Moore, Mary F. (Mrs.); 8461; 39; 27 Mar 1884; By County P11 R15 L21; Small pox; Dr. Cannon · Moore, S.S., Sr., S.S., Jr., Jennie E. & "
      "Harvey C.; May 1883; moved from P4 R1 to P8 R17 L1 & 2 (Mary A. Moore) · Moore, Thos. J.; 9685; 8m; 12 Apr 1889; P3 R16 L2 G1 (Nat Moore); "
      "consumption of bowels; G. Cannon · Moore, Thos. J.; 9721; 31; 20 May 1889; P8 R7 L6 (Mary B. Fiske); consumption; C. P. Cook · [Morecroft, Morga, "
      "Morgan, Morris, Morrison, Morsch, Morton, Mosier entries on the image] · Fairview Cemetery, Volume III · 59",
      [P[43]], tnote=KEY3 + " Every Moore entry on the page is transcribed verbatim; the other surnames are on the image.")
    S(M356,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 1024x1344) - FAIRVIEW CEMETERY BURIAL REGISTER, SIGS "
      "transcription, Volume 2 (7 Jan 1866 to 31 Dec 1880), printed page 66: the alphabetical run from Milligan to Moore, M. T. - the first part of "
      "the MOORE burials of the volume (Amelia, C., Harvey C., Henry F., James R., Jennie E., John W., M. T.). Opened for JAMES W. MOORE (ahn 42, d. "
      "1875): the only 1875 Moore burial is 'Moore, Henry F.; 6482; Jul 12, 1875; City Row next to R.R.' and there is no 'Moore, James W.' on this "
      "page or the next (image 357) - negative N043. " + DERIV,
      "Fairview Cemetery, New Albany, Indiana, burial register, Southern Indiana Genealogical Society transcription, Fairview Cemetery Volume 2, "
      "1866/01/07-1880/12/31 (SIGS, 1991), p. 66; Archive.org item fairview-cemetery-volume-2-1866-01-07-1880-12-31, leaf 0068 of the JP2 set; " + CAPTURE + ".",
      "[Milligan, Mills, Milton, Miner, Mitchell, Mix, Money, Monroe, Monroes, Montgomery, Moody entries on the image] · Moore, Amelia; 7570; 39; Apr "
      "29, 1880; By County P1 R17 L9; Consumption; Dr. Neat · Moore, C.; 6315; 2; Jul 27, 1874; P1 R17 L17; Summer Complaint; Dr. Johnson · Moore, "
      "Harvey C.; 5920 1/2; May 1872; P8 R17 L2 (Mary A. Moore) · Moore, Henry F.; 6482; Jul 12, 1875; City Row next to R.R. · Moore, James R.; 7655 & "
      "7675; died Elizabethtown Town, KY; 31; Aug 9, 1880; in city vault; Sep 4, 1880 buried P8 R17 L2 (Mary A. Moore); Typhoid fever; Dr. R. B. Pusey "
      "· Moore, Jennie E.; 5428; May 23, 1869; P8 R17 L2 (Mary A. Moore); Brain fever; Dr. Gibbs · Moore, John W.; 5691; born Scott Co., KY; 3; Jan 12, "
      "1871; P4 R21 N 6ft L26 (Harry Pennington); Imfamation; Dr. Taylor · Moore, M. T.; 7601; 20 months; Jun 2, 1880; P4 R19 L2 (Thomas [continued on "
      "p. 67] · 66",
      [P[42]], tnote=KEY2 + " Every Moore entry on the page is transcribed verbatim; the other surnames are on the image.")
    S(M357,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 1085x1344) - FAIRVIEW CEMETERY BURIAL REGISTER, SIGS "
      "transcription, Volume 2 (7 Jan 1866 to 31 Dec 1880), printed page 67: the end of the MOORE burials (M. T. continued, Minnie M., Robert, Sallie L., "
      "Scott S., Smith S.) and the run to Mound. No 'Moore, James W.' (N043, with image 356). " + DERIV,
      "Fairview Cemetery, New Albany, Indiana, burial register, Southern Indiana Genealogical Society transcription, Fairview Cemetery Volume 2, "
      "1866/01/07-1880/12/31 (SIGS, 1991), p. 67; Archive.org item fairview-cemetery-volume-2-1866-01-07-1880-12-31, leaf 0069 of the JP2 set; " + CAPTURE + ".",
      "Gwin); Flux; Dr. Murer · Moore, Minnie M.; 5965; 2; Aug 10, 1872; Summer Complaint; Dr. Johnson · Moore, Robert; 6326; 37; Aug 12, 1874; in a Roh; "
      "Dillarioms; Dr. Johnson · Moore, Sallie L.; 6644; born Willmington, DE, res. Pitsburg, PA; 39; Apr 5, 1876; P3 R7 L4; Child bed fever · Moore, "
      "Scott S.; 5366; 21; Dec 10, 1868; P4 R1 L8; killed by a ucrisis? ** Scott S. Moore, Jr. shot by Mrs. Melissa Morton · Moore, Smith S.; 6862; Jan "
      "27, 1877; Briggs Vault; May 1883 moved to P8 R17 L4 (Mary A. Moore) · Moorecraft, Richard Patton; 5078; born Cinn., OH; 1; Jul 29, 1867; removed "
      "from Ohio to P2 R10 L8 (Maria P. Morecroft); smallpox; Dr. Burke · [Morga, Morgan, Morrill, Morris, Morse, Morton, Mosier, Mound entries on the "
      "image] · 67",
      [P[42]], tnote=KEY2 + " Every Moore entry on the page is transcribed verbatim; the other surnames are on the image.")
    S(M358,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 2075x2968) - HISTORY OF THE OHIO FALLS CITIES AND THEIR "
      "COUNTIES, vol. II (Cleveland: L. A. Williams & Co., 1882), p. 557, among the New Albany biographical paragraphs: 'William H. Stephens was born in "
      "Ireland January 11, 1829, and located in New Albany, Floyd county, Indiana, January 2, 1865. He is an enterprising citizen and a member of the "
      "city council, and looks well to the interests of his ward and city. He is general superintendent of the New Albany Rail-mill. He was raised to "
      "the iron business and has been employed in some of the largest rolling-mills in this country.' - WILLIAM H. STEPHENS (ahn 44): the birth date is "
      "the one on his own 1910 certificate (11 Jan 1829), the trade is the 1880 census's 'Supt Roll Mill', the city council seat is on p. 159 of the same "
      "volume (image 359); the BIRTHPLACE is IRELAND, against ENGLAND on the 1880 census and on his certificate (with both parents 'England') - conflict "
      "C059. A PUBLISHED ACCOUNT (a subscription county history, written in the subject's lifetime, its informant unnamed): under rule NN-1 it proves "
      "nothing; it is a lead and a conflict, PROBABLE at best, and it gives the date he came to New Albany (2 Jan 1865), which no record on the card had.",
      "History of the Ohio Falls Cities and Their Counties, with Illustrations and Biographical Sketches, vol. II (Cleveland, O.: L. A. Williams & Co., "
      "1882), p. 557 (Floyd County, New Albany biographical paragraphs); Internet Archive item historyofohiofal02will, leaf 0652 of the JP2 set; " + CAPTURE + ".",
      "HISTORY OF THE OHIO FALLS COUNTIES. 557 · [left column] ... William H. Keach was born in Kentucky September 7, 1823, and located in New Albany, Floyd "
      "county, Indiana. Mr. Keach is an old and honored citizen. He is a trader and farmer by occupation. He started in life for himself at the age of "
      "nineteen, and has had many vicissitudes, but has pulled through all right, and stands high in the community. · Simon Stroebel was born in Germany "
      "October 27, 1835, and located in New Albany, Floyd county, Indiana, in 1854. He is the leading merchant in this city in leather, hides, shoe "
      "findings, etc.; has occupied the same business house for twenty-four years; carries a very extensive stock, and does a very large business. · "
      "William H. Stephens was born in Ireland January 11, 1829, and located in New Albany, Floyd county, Indiana, January 2, 1865. He is an "
      "enterprising citizen and a member of the city council, and looks well to the interests of his ward and city. He is general superintendent of the "
      "New Albany Rail-mill. He was raised to the iron business and has been employed in some of the largest rolling-mills in this country. · George "
      "Reisinger was born in Pennsylvania, February 2, 1814; located in New Albany, Floyd county, Indiana, in 1844. He is an old citizen and was at one "
      "time connected with the old express company of this city. He was also connected with the Louisville, New Albany & Chicago railroad for a period "
      "of twenty-three years and has always filled his positions with honor and fidelity. · [the other paragraphs of the page - John W. Saunders, Nicholas "
      "Ruppert, William H. Lansford, Edward Gardner, D. S. Maxwell, John B. Hatfield, Henry Erdman, Ernest Hoffman - are on the image]",
      [P[44]], tnote="The page header, the Stephens paragraph and its neighbours are transcribed verbatim; the rest of the page is on the image.")
    S(M359,
      "CAPTURED 6 Sep 2026 (morning session, lane B; Archive.org page image, native JP2, 2075x2968) - HISTORY OF THE OHIO FALLS CITIES AND THEIR "
      "COUNTIES, vol. II (1882), p. 159: the lists of New Albany city officers; under SIXTH WARD, 'William H. Stephens, Sr ............ 1878-81' - the "
      "council seat the biographical sketch on p. 557 (image 358) mentions; the suffix 'Sr' is as printed (the 1880 census wrote 'W. H. Sr', image 296).",
      "History of the Ohio Falls Cities and Their Counties, with Illustrations and Biographical Sketches, vol. II (Cleveland, O.: L. A. Williams & Co., "
      "1882), p. 159 (New Albany city council by ward; Sixth Ward); Internet Archive item historyofohiofal02will, leaf 0213 of the JP2 set; " + CAPTURE + ".",
      "HISTORY OF THE OHIO FALLS COUNTIES. 159 · [left column, continuing the Fourth Ward list] Charles Sackett 1863-67 · John H. Dorst 1862-69 · John "
      "Shrader 1867-69 · John B. Winstandley 1869-71, 1875-77 · John Endris 1869-70 · M. McDonald 1871-73 · Lewis Vernia 1872-74 · Frederick Wunderlich "
      "1872-73 · Michael Doherty 1873-75 · Thomas J. Fullenlove 1874-76 · Israel P. Parks 1876-78 · John J. Richards 1878-79 · Reuben P. Main 1877-80 · "
      "Robert C. Knoefel 1879-81 · FIFTH WARD. James Pierce 1853-55, 1863-68 · John Bushnell 1853-55 · John W. Roberts 1855-57 · Wesley G. Pierce 1855-61 · "
      "D. M. Hooper 1857-59 · W. P. Swift 1859-63 · Thomas F. Jackson 1861-71 · Alexander Webster 1868-69 · Peter R. Stoy 1869-79 · George H. Devol "
      "1871-73 · Frank E. Dishman 1873-76 · James Slider 1876 · Charles E. Jones 1876-80 · George P. Huckely 1876-77 · Charles E. Wible 1879-81 · John "
      "Newhouse 1881 · SIXTH WARD. Jonathan D. Kelso 1853-54 · Thomas Humphreys 1853-54 · George M. C. Townsend 1854-59, 1869-71 · Joseph St. John "
      "1854-55, 1857-61, 1867-73 · Aaron Lyons 1856-57 · Dewitt C. Hill 1856-57 · William Jones 1858-65 · Charles Wible 1861-67 · John Busby 1867-69 · "
      "Epaminondas Williams 1872-74, 1875-77 · Joel Cogswell 1873-74 · William Terry 1874-75 · Jacob Alford 1874-76, 1877-79 · Henry Koetter 1876-78 · "
      "William H. Stephens, Sr 1878-81 · Charles C. Jones 1879-81 · [RECORDER, CITY JUDGE, CITY CLERK and the right column - TREASURER, COLLECTOR, CITY "
      "MARSHAL, ASSESSOR, CITY ATTORNEY - on the image]",
      [P[44]], tnote="The Fourth (end), Fifth and Sixth Ward lists are transcribed verbatim (the dotted leaders omitted); the other offices are on the image.")
    # the corroborated events gain the register as a source
    S338 = next(s for s in src if s["id"] == IMG338)
    S338["verified_against_image"] += (" RE-READ 6 Sep 2026 (morning session) with the cemetery register's names as the key (image 353): the physician's "
                                       "signature is 'Wm. Moore M.D.' - a large flourished capital M then 'oore' (the first reading '[?]ilgore' is withdrawn); "
                                       "the undertaker's line is '[L]ottich Bros' - a faint capital, o, two tall letters, i, c, h, and 'Bros' (the first "
                                       "reading '[S]ellick Bros[?]' is withdrawn: the word ends in -ch, not -ck). Both readings were made AFTER the register "
                                       "named the men and are recorded as keyed readings, not independent ones.")
    S338["caption"] = S338["caption"].replace("signed Wm. [?]ilgore M.D., New Albany Ind.", "signed Wm. Moore M.D., New Albany Ind. (read with the cemetery register's 'Dr. Wm. Moore' as the key, image 353; first read '[?]ilgore')")
    S338["caption"] = S338["caption"].replace("undertaker [S]ellick Bros[?] (not letter-legible)", "undertaker [L]ottich Bros (read with the register's 'Lottich Bros.' as the key, image 353; first read '[S]ellick')")
    S338["transcription"] = S338["transcription"].replace("(Signed) Wm. [?]ilgore M.D.", "(Signed) Wm. Moore M.D.").replace("UNDERTAKER [S]ellick Bros[?]", "UNDERTAKER [L]ottich Bros")
    assert "Wm. Moore M.D." in S338["transcription"] and "[L]ottich Bros" in S338["transcription"] and "Wm. Moore M.D., New Albany Ind. (read" in S338["caption"] and "[L]ottich Bros (read" in S338["caption"]
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: 7 registered; 338 re-read fields")

    # ---- events
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    E = {e["event_id"]: e for e in ev}
    nxt = max(int(e["event_id"][1:]) for e in ev) + 1
    ids = {}
    def nid(k):
        nonlocal nxt
        ids[k] = f"E{nxt:04d}"; nxt += 1; return ids[k]
    W44 = E["E0293"]["person_name"]; F45 = E["E0296"]["person_name"]
    per = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
    H43 = next(x for x in per if x.get("ahn") == [43])["name"]
    new = []
    new.append({"event_id": nid("bur44reg"), "type": "burial_index", "person_ahn": 44, "person_name": W44,
      "date": "1910-10-07", "date_precision": "day", "place": "Fairview Cemetery, New Albany, Floyd County, Indiana (plat 7, range 6, lot 6, grave 1)",
      "source_ids": [M353, IMG338], "confidence": "PROBABLE",
      "quote": "STEPHENS, Wm. H.; 14917; 81 yrs; bur 7 Oct 1910; p 7 r 6 lot 6 grave 1; William H. Stephens trans. to Wm. H. Stephens, Jr. N 12' 20 Jun 1907; Catarrhal pneumonia; Dr. Wm. Moore; Lottich Bros.",
      "basis": ("The Fairview Cemetery burial register, in the Southern Indiana Genealogical Society's typed transcription (image 353): William H. "
                "Stephens, burial number 14917, aged 81, buried 7 October 1910 in plat 7 range 6 lot 6 grave 1, cause 'Catarrhal pneumonia', physician "
                "Dr. Wm. Moore, undertaker Lottich Bros.; the lot 'William H. Stephens trans. to Wm. H. Stephens, Jr. N 12' 20 Jun 1907'. IT AGREES WITH "
                "HIS CERTIFICATE (image 338; E0293, E0288) on the date of burial (Oct 7 1910), the age (81), the cemetery (Fairview) and the cause "
                "([C/K]atarrhal Pneumonia), and it supplied the two names the certificate's hand had defeated: re-read with 'Moore' and 'Lottich' as "
                "the key, the signature is 'Wm. Moore M.D.' (first read '[?]ilgore') and the undertaker '[L]ottich Bros' (first read '[S]ellick'). "
                "A transcription, so PROBABLE: the register itself is at the cemetery office. IDENTITY: the same lot holds 'Stephens, Felindia/Filindea' "
                "(1888, image 354, lot owner William H. Stephens) and 'Ulysisis Grant' Stephens (1917, same page) - the wife and the son-informant of "
                "the certificate."),
      "read_by": READ_PRINT, "route_id": "RT0007",
      "note": "Second record of his burial; the family lot P7 R6 L6 ties the three Stephens entries of the register together."})
    new.append({"event_id": nid("bur45reg"), "type": "burial_index", "person_ahn": 45, "person_name": F45,
      "date": "1888-05-24", "date_precision": "day", "place": "Fairview Cemetery, New Albany, Floyd County, Indiana (plat 7, range 6, lot 6)",
      "source_ids": [M354, FS45], "confidence": "PROBABLE",
      "quote": "Stephens, Felindia/Filindea; 9457; born Penn.; 55; 24 May 1888; P7 R6 L6 (William H. Stephens); Consumption; Dr. Cook ** died 16 Jan 1888",
      "basis": ("The Fairview Cemetery burial register, SIGS transcription vol. III (image 354): 'Felindia/Filindea' Stephens, burial number 9457, born "
                "Penn., aged 55, the date-of-burial field 24 May 1888, in plat 7 range 6 lot 6 (lot owner, added by the editors: William H. Stephens), "
                "consumption, Dr. Cook, and the editors' note '** died 16 Jan 1888'. IDENTITY: the lot is her husband's (image 353: his own 1910 burial in "
                "P7 R6 L6 G1), the age 55 is the Indiana Death Index's 55 (E0296), the year is 1888, and the given name is the Filinda/Felinda/Phelinda "
                "of the 1880 census, the SS-5 and her husband's certificate. WHAT IS NEW AND CONFLICTS: birthplace 'Penn.' against 'Ohio' on the 1880 "
                "census (E0295) - C057 (her son Harry's 1900 census gives his mother's birthplace as Pennsylvania on the image, Indiana in the index); "
                "'died 16 Jan 1888' against the index's 15 Jan 1888 (E0296) - C058; the burial date, 24 May 1888, four months after the death - "
                "recorded as the register gives it, with no explanation supplied (the volume names vault holdings in other entries and not in hers). "
                "A transcription, so PROBABLE; the register book and the city health office's 1888 death register are the images owed."),
      "read_by": READ_PRINT, "route_id": "RT0006",
      "note": "Her second record; it opens C057 (birthplace) and C058 (day of death) and gives the burial date."})
    new.append({"event_id": nid("bur43reg"), "type": "burial_index", "person_ahn": 43, "person_name": H43,
      "date": "1889-07-24", "date_precision": "day", "place": "Fairview Cemetery, New Albany, Floyd County, Indiana (plat 10, range 2, north half of lot 15, grave 2)",
      "source_ids": [M355], "confidence": "PROBABLE",
      "quote": "Moore, Harriet; 9770; born New York; 63; 24 Jul 1889; P10 R2 N1/2 of L15 G2 (Henry O. Moore); Typhoid Fever; Needham",
      "basis": ("The Fairview Cemetery burial register, SIGS transcription vol. III (image 355): Harriet Moore, burial number 9770, born New York, aged "
                "63, buried 24 July 1889 in plat 10 range 2, the north half of lot 15, grave 2, lot owner (the editors' addition) Henry O. Moore, typhoid "
                "fever, 'Needham' in the physician's field. IDENTITY with the chart's ahn 43: the card carried Harriet (Barnaby) Moore as born 1826 and "
                "died 1889 in New Albany (legacy prose) and her daughter Mattie's own 1922 certificate names the mother 'Hen[?]t B[a/o]rn[e/a][?]y', born "
                "N.Y. (image 321, E0254); this entry has a Harriet Moore of New York, 63 in July 1889 (born about 1826), buried at New Albany in July 1889. "
                "Name, birthplace, year of death and age all agree; the entry names no husband and no maiden name, and the register holds two other Moore "
                "widows' lots (Mary A. Moore, Nat Moore) - the match rests on the four agreements. Her first document of her own. A transcription, so "
                "PROBABLE. LEAD: the lot owner Henry O. Moore (buried in the same lot 26 Apr 1907, aged 55, per the OCR text of volume 5, not captured) - "
                "a son born about 1852? not assumed."),
      "read_by": READ_PRINT, "route_id": "RT0009",
      "note": "First record of her own; the family lot's owner Henry O. Moore is a route for the Moore line (84-87)."})
    new.append({"event_id": nid("pub44"), "type": "published_account", "person_ahn": 44, "person_name": W44,
      "date": "1882", "date_precision": "year", "place": "New Albany, Floyd County, Indiana",
      "source_ids": [M358, M359], "confidence": "PROBABLE",
      "quote": ("William H. Stephens was born in Ireland January 11, 1829, and located in New Albany, Floyd county, Indiana, January 2, 1865. He is an "
                "enterprising citizen and a member of the city council, and looks well to the interests of his ward and city. He is general superintendent "
                "of the New Albany Rail-mill. He was raised to the iron business and has been employed in some of the largest rolling-mills in this "
                "country.  ||  SIXTH WARD. ... William H. Stephens, Sr 1878-81"),
      "basis": ("History of the Ohio Falls Cities and Their Counties, vol. II (L. A. Williams & Co., 1882), p. 557 (image 358) and p. 159 (image 359). "
                "IDENTITY: the birth date is exactly his certificate's (11 Jan 1829, E0289); the trade is the 1880 census's 'Supt Roll Mill' (E0294) and "
                "the certificate's 'Iron [...]' (E0292); the council seat 1878-81 is listed under the Sixth Ward with the suffix 'Sr', as the 1880 census "
                "wrote him ('W. H. Sr'). One man. WHAT IT SAYS THAT THE RECORD DID NOT HAVE: he 'located in New Albany ... January 2, 1865' (no record on "
                "the card places him before 1880); he sat on the city council 1878-81. WHAT IT CONTRADICTS: born in IRELAND, where the 1880 census "
                "(E0294) and his own 1910 certificate (E0289, with both parents 'England') say England - C059, OPEN. A published subscription history "
                "written in his lifetime, informant unnamed: under rule NN-1 a narrative proves nothing; PROBABLE as an account, a lead for the origin "
                "route (slot 176/177) and a conflict on the record."),
      "read_by": READ_PRINT + " Printed book page; two page images.", "route_id": "RT0008",
      "note": "The first account of his origin; it splits England/Ireland (C059) and dates his arrival in New Albany to 2 Jan 1865."})
    ev.extend(fix(new))
    # corroboration on the existing events
    E["E0293"]["source_ids"] = E["E0293"]["source_ids"] + [M353]
    E["E0293"]["basis"] += (" CORROBORATED 6 Sep 2026 by the cemetery register's own entry (image 353, " + ids["bur44reg"] + "): 'bur 7 Oct 1910 ... "
                            "Lottich Bros.' - the register named the undertaker and the physician the certificate's hand had defeated; the certificate's "
                            "undertaker line re-read as '[L]ottich Bros' and the signature as 'Wm. Moore M.D.' (keyed readings; the first readings "
                            "'[S]ellick', '[?]ilgore' withdrawn).")
    E["E0293"]["quote"] = E["E0293"]["quote"].replace("UNDERTAKER [S]ellick Bros[?]", "UNDERTAKER [L]ottich Bros")
    assert "[L]ottich Bros" in E["E0293"]["quote"]
    E["E0293"]["note"] = (E["E0293"].get("note") or "") + " Undertaker re-read as [L]ottich Bros with the cemetery register as the key (6 Sep 2026); re-verified on the image."
    E["E0288"]["basis"] += (" The physician's signature, first read 'Wm. [?]ilgore M.D.', is 'Wm. Moore M.D.' - re-read 6 Sep 2026 with the cemetery "
                            "register's 'Dr. Wm. Moore' as the key (image 353).")
    E["E0296"]["source_ids"] = E["E0296"]["source_ids"] + [M354]
    E["E0296"]["basis"] += fix((" SECOND RECORD 6 Sep 2026: the Fairview Cemetery register (SIGS transcription, image 354, " + ids["bur45reg"] + ") has her "
                            "aged 55, born Penn., buried 24 May 1888 in her husband's lot, with the editors' note 'died 16 Jan 1888' - a day later than "
                            "this index (C058); her birthplace is in conflict too (C057). The date here stays the index's 15 Jan 1888."))
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events written:", ids)

    # ---- persons
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    def person(a): return next(x for x in ps if x.get("ahn") == [a])
    p44 = person(44); p44["source_ids"] += [M353, M358, M359]
    p44["notes"].append(fix("6 SEP 2026 (morning session, lane B): TWO FREE RECORDS. (1) The Fairview Cemetery burial register (SIGS transcription, image 353): "
                        "bur 7 Oct 1910, 81 yrs, P7 R6 L6 G1, Catarrhal pneumonia, Dr. Wm. Moore, Lottich Bros. - it named the physician and the undertaker the "
                        "certificate's hand had defeated (re-read: 'Wm. Moore M.D.', '[L]ottich Bros'; the earlier '[?]ilgore' and '[S]ellick' withdrawn); his "
                        "son Ulysses Grant Stephens (1864-1917) lies in the same lot. (2) History of the Ohio Falls Cities (1882), p. 557 (image 358): born "
                        "'in Ireland January 11, 1829', came to New Albany 2 Jan 1865, general superintendent of the New Albany Rail-mill, city council "
                        "(Sixth Ward, 1878-81, p. 159, image 359). IRELAND against ENGLAND (1880 census; his certificate, parents England) is C059, open: "
                        "the origin route (176-179) now has two countries to search."))
    p45 = person(45); p45["source_ids"] += [M354]
    p45["notes"].append(fix("6 SEP 2026 (morning session, lane B): the Fairview Cemetery burial register (SIGS transcription, image 354): 'Stephens, "
                        "Felindia/Filindea; 9457; born Penn.; 55; 24 May 1888; P7 R6 L6 (William H. Stephens); Consumption; Dr. Cook ** died 16 Jan 1888'. "
                        "Born PENNSYLVANIA here and on her son Harry's 1900 census image, OHIO on the 1880 census - C057 open; died 16 Jan (editors' note) "
                        "against 15 Jan (the index) - C058 open; buried 24 May 1888 in her husband's lot."))
    p43 = person(43); p43["source_ids"] += [M355]
    p43["notes"].append("6 SEP 2026 (morning session, lane B): FIRST RECORD OF HER OWN - the Fairview Cemetery burial register (SIGS transcription, image "
                        "355): 'Moore, Harriet; 9770; born New York; 63; 24 Jul 1889; P10 R2 N1/2 of L15 G2 (Henry O. Moore); Typhoid Fever; Needham'. "
                        "Born New York (as her daughter's 1922 certificate says), aged 63 in 1889 (born about 1826), buried 24 Jul 1889. No maiden name, no "
                        "husband named. The lot owner Henry O. Moore (buried in the same lot 1907, aged 55, volume 5 - not captured) is the lead for the "
                        "Moore family; James W. Moore (ahn 42) is NOT among the Moore burials of the register for 1866 through 1880 (N043).")
    p42 = person(42); p42["source_ids"] += [M356, M357]
    p42["notes"].append("6 SEP 2026 (morning session, lane B): the Fairview Cemetery burial register (SIGS transcription, vol. 2, images 356 and 357) "
                        "holds thirteen Moore burials for 1866 through 1880 and no James W. Moore; the only 1875 Moore is 'Henry F.; 6482; Jul 12, 1875; City "
                        "Row next to R.R.' (N043). His 1875 burial is elsewhere or under another form of the name; New Albany's other burial grounds and "
                        "the Floyd County probate index are the routes.")
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 42/43/44/45 notes and sources")

    # ---- readings (printed; crop coordinates for the quoted lines)
    R = lambda mid, box, txt, rid, note: crop.record(mid, box, 1.0, txt, rid, note=note, hand="printed")
    R(M353, [0.05, 0.355, 0.97, 0.395], "STEPHENS, Wm. H.; 14917; 81 yrs; bur 7 Oct 1910; p 7 r 6 lot 6 grave 1; William H. Stephens trans. to Wm. H. Stephens, Jr. N 12' 20 Jun 1907; Catarrhal pneumonia; Dr. Wm. Moore; Lottich Bros.", ids["bur44reg"] + "-entry", "The Wm. H. Stephens entry, printed page 112, vol. 6.")
    R(M353, [0.05, 0.275, 0.97, 0.320], "STEPHENS, Ulysisis Grant; 16760; 53 yrs; bur 22 Sep 1917; p 7 r 6 lot 6 grave 5 - 7ft.; Wm. H. Stephens to Wm H. Stephens, Jr. N 12' 20 Jun 1907, priveledge to Grant Stephens and wife 16 Aug 1917; Pulm. TB; Dr. W. C. Winstandley; Lottich Bros.", ids["bur44reg"] + "-grant", "The Ulysses Grant Stephens entry on the same page (the son-informant of the certificate).")
    R(M354, [0.08, 0.805, 0.92, 0.845], "Stephens, Felindia/Filindea; 9457; born Penn.; 55; 24 May 1888; P7 R6 L6 (William H. Stephens); Consumption; Dr. Cook ** died 16 Jan 1888", ids["bur45reg"] + "-entry", "The Felindia/Filindea Stephens entry, printed page 83, vol. III.")
    R(M355, [0.08, 0.085, 0.92, 0.130], "Moore, Harriet; 9770; born New York; 63; 24 Jul 1889; P10 R2 N1/2 of L15 G2 (Henry O. Moore); Typhoid Fever; Needham", ids["bur43reg"] + "-entry", "The Harriet Moore entry, first on printed page 59, vol. III.")
    R(M358, [0.07, 0.680, 0.50, 0.840], "William H. Stephens was born in Ireland January 11, 1829, and located in New Albany, Floyd county, Indiana, January 2, 1865. He is an enterprising citizen and a member of the city council, and looks well to the interests of his ward and city. He is general superintendent of the New Albany Rail-mill. He was raised to the iron business and has been employed in some of the largest rolling-mills in this country.", ids["pub44"] + "-sketch", "The Stephens paragraph, p. 557, left column.")
    R(M359, [0.06, 0.685, 0.48, 0.705], "William H. Stephens, Sr ............ 1878-81", ids["pub44"] + "-council", "Sixth Ward list, p. 159, left column.")
    # the certificate's two re-read fields, keyed by the register
    # the certificate's burial block re-recorded with the corrected undertaker (same crop as before), and the signature keyed by the register
    crop.record(IMG338, [0.5547, 0.8127, 0.883, 0.999], 1.5, "Fairview / Oct 7 [19]10 / [L]ottich Bros / 118[?] / New Albany / Yes", "E0293-burial", note="Burial block, faint; the last numeral of the licence illegible (verifier). UNDERTAKER re-read 6 Sep 2026 with the cemetery register's 'Lottich Bros.' as the key (image 353): a faint capital, o, two tall letters, i, c, h; 'Bros'. First reading '[S]ellick Bros[?]' withdrawn. A keyed reading, not an independent one.", hand="handwritten")
    crop.record(IMG338, [0.5547, 0.60, 0.95, 0.80], 2, "Wm. Moore M.D. / New Albany Ind.", "E0288-physician-keyed", note="The physician's signature re-read 6 Sep 2026 with the register's 'Dr. Wm. Moore' as the key (image 353): 'Wm', a large flourished capital M, 'oore', 'M.D.'. First reading 'Wm. [?]ilgore M.D.' withdrawn. A keyed reading, not an independent one.", hand="handwritten")
    print("readings: 8 recorded")

    # ---- conflicts
    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    assert max(int(c["conflict_id"][1:]) for c in cf if str(c.get("conflict_id", "")).startswith("C")) + 1 == nc0
    cids = {"c45born": C45B, "c45day": C45D, "c44born": C44B}
    cf.append({"conflict_id": C45B, "status": "OPEN", "severity": "low", "subject_ahn": 45, "subject_name": F45,
      "question": "Was Felinda (Johnson) Stephens born in Ohio or in Pennsylvania?",
      "positions": [
        {"claim": "Ohio", "support": "The 1880 census of New Albany (image 296, E0295): 'Filinda Wife F 47 Keeping House', birthplace Ohio (the household's own statement, informant unknown).", "type": "census"},
        {"claim": "Pennsylvania", "support": "The Fairview Cemetery burial register, SIGS transcription (image 354, " + ids["bur45reg"] + "): 'born Penn.'; and her son Harry Stephens's 1900 census entry gives his mother's birthplace as Pennsylvania on the image (Indiana in Ancestry's index) - noted on his card, the page not registered for this question.", "type": "cemetery register (transcription) and a later census"}],
      "evidence": [IMG296, M354],
      "note": "Two statements each way, none from her own mouth; the register is a transcription. Not weighed.",
      "resolves_if": "Her own 1888 death entry in the New Albany city health office register (Floyd Co.; FamilySearch index only, image at the health department / Indiana Archives), her marriage record (c. 1855-60, place unknown), or an 1860/1870 census entry of the household naming her birthplace.",
      "opened": "2026-09-06"})
    cf.append({"conflict_id": C45D, "status": "OPEN", "severity": "low", "subject_ahn": 45, "subject_name": F45,
      "question": "Did Felinda Stephens die on 15 or on 16 January 1888?",
      "positions": [
        {"claim": "15 Jan 1888", "support": "FamilySearch's Indiana Death Index 1882-1920 (" + FS45 + ", E0296): Felinda Stephens, 55, died 15 Jan 1888, New Albany (City Health Office book CH-15 p. 90).", "type": "index of the city register"},
        {"claim": "16 Jan 1888", "support": "The Fairview Cemetery burial register, SIGS transcription (image 354, " + ids["bur45reg"] + "): the editors' note '** died 16 Jan 1888' (information 'gleaned from local church records, newspapers, editor's personal files, etc.', source not named).", "type": "editors' note in a transcription"}],
      "evidence": [M354],
      "note": "A one-day difference between an index and an editors' note; neither is the register page. Not weighed.",
      "resolves_if": "The city health office's 1888 register page (book CH-15 p. 90) or a New Albany newspaper death notice of January 1888.",
      "opened": "2026-09-06"})
    cf.append({"conflict_id": C44B, "status": "OPEN", "severity": "medium", "subject_ahn": 44, "subject_name": W44,
      "question": "Was William H. Stephens born in England or in Ireland?",
      "positions": [
        {"claim": "England", "support": "The 1880 census of New Albany (image 296, E0294): 'W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng' - himself and both parents born England; his own 1910 death certificate (image 338, E0289, E0290): BIRTHPLACE OF DECEASED England, BIRTHPLACE OF FATHER England, BIRTHPLACE OF MOTHER England (informant his son Grant).", "type": "census and death certificate"},
        {"claim": "Ireland", "support": "History of the Ohio Falls Cities and Their Counties, vol. II (1882), p. 557 (image 358, " + ids["pub44"] + "): 'William H. Stephens was born in Ireland January 11, 1829' - a subscription county history written in his lifetime, informant unnamed; its birth date is exactly the certificate's.", "type": "published account"}],
      "evidence": [IMG296, IMG338, M358],
      "note": "Two records say England (one of them his family's statement at his death), one published sketch says Ireland with the right day and year. An English family could have been living in Ireland in 1829, or the compiler erred; nothing on the record decides it. Not weighed.",
      "resolves_if": "His baptism (England or Ireland, 1829), a naturalization record or passenger list naming his birthplace, his marriage record (c. 1855-60), or a New Albany obituary of October 1910 (the Fairview register's editors note none for him).",
      "opened": "2026-09-06"})
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts:", cids)
    json.dump({"events": ids, "conflicts": cids}, open(os.path.join(WS, "scratch", "n3", "ids_n3.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
