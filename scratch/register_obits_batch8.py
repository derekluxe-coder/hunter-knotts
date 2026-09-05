# -*- coding: utf-8 -*-
"""3 Sep, batch 8 (this session): THE NEWSPAPERS.COM OBITUARY SWEEP.
Six obituaries captured (trial subscription) and controlled-read through the
engine; every read passed its controls. Each obit is a SECOND INDEPENDENT
record beside an existing certificate (rule 11 - both routes worked):
- media/268 Samuel Walker obit (Lexington Herald 16 Aug 1944) - tier SINGLE
- media/269 Martha Ellen Walker Hunter obit (Noblesville Ledger 19 Oct 1917) - tier B (2 votes)
- media/270 Evaline Louise Brunton Knotts obit (Star Press 27 Feb 1989) - SINGLE
- media/271 Gilbert A. Brunton obit (Star Press 14 Sep 1921) - SINGLE
- media/272 May Philomena Mehling obit (Anderson Herald 10 Nov 1974) - SINGLE
- media/273 Harry N. Stephens obit (Herald-Times 7 Jul 1983) - SINGLE
New probable persons: Josephine Waits + Anna Eades (daughters of ahn 34x35,
named in Samuel's obit), Frank Stephens (son of ahn 22x23, named in BOTH May's
and Harry N.'s obits). Conflict C048: Martha's death day (cert 16 Oct vs
obit 'Thursday' 18 Oct). Negatives N024/N025: no indexed obits for William W.
Walker (1908) or Mary 'Polly' Walker (1928).
"""
import json, io, hashlib, os
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
MEDIA = [
    ("268_Walker_Samuel_obit_LexingtonHerald_16Aug1944.jpg", "samuel_walker_obit_1944.png"),
    ("269_Hunter_Martha_Ellen_obit_NoblesvilleLedger_19Oct1917.jpg", "martha_afterzoom3.png"),
    ("270_Knotts_Evaline_obit_StarPress_27Feb1989.jpg", "evaline_knotts_obit.png"),
    ("271_Brunton_Gilbert_obit_StarPress_14Sep1921.jpg", "gilbert_brunton_obit.png"),
    ("272_Mehling_May_obit_AndersonHerald_10Nov1974.jpg", "may_mehling_obit.png"),
    ("273_Stephens_Harry_N_obit_HeraldTimes_7Jul1983.jpg", "harryN_stephens_obit.png"),
]

def add_media(src_png, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(os.path.join(WS, "scratch", "browser_shots", src_png)).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]

SHA = {}
for name, src in MEDIA:
    SHA[name] = add_media(src, name)
    print("media written:", name)

M268, M269 = "media/" + MEDIA[0][0], "media/" + MEDIA[1][0]
M270, M271 = "media/" + MEDIA[2][0], "media/" + MEDIA[3][0]
M272, M273 = "media/" + MEDIA[4][0], "media/" + MEDIA[5][0]

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
def src(mid, cap, cite, attach, ver):
    S.append({"id": mid, "image": mid, "thumb": "mediacat/%s_t.jpg" % mid.split("/")[1].split("_")[0],
              "on_server": True, "caption": cap,
              "repository": "Newspapers.com (Publisher Extra trial) via Ancestry collection 61843 (U.S., Newspapers.com Obituary Index)",
              "citation": cite, "transcription": None, "attached_to": attach, "verified_against_image": ver})

src(M268, ("READ 3 Sep (controlled engine read, controls passed; one earlier sonnet run VOID on controls, "
     "concordant) &#183; SAMUEL WALKER&#8217;S OBITUARY, Lexington Herald 16 Aug 1944: died at his home on "
     "the Paint Lick road, 2:30 p.m., after a long illness; survived by wife Mrs. Bettie Short Walker; "
     "daughters Mrs. Meda Kever of KOKOMO IND., Mrs. Anna Hager of Fayette county, Mrs. Andrew Taylor, "
     "Mrs. Clifton House, Mrs. Carl Ward; sons Walter, Louis, Morris, Alexandria Walker; TWO SISTERS Mrs. "
     "Josephine Waits and Mrs. Anna Eades of KOKOMO; funeral at the grave in the REYNOLDS CEMETERY AT "
     "POLLARD, Rev. W. J. Arvin of the Nicholasville Christian church officiating."),
    "Obituary, Samuel Walker, The Lexington Herald (Lexington, Ky.), 16 Aug 1944, p.7; Newspapers.com image 681666764; captured (viewer zoom) and controlled-read, 3 Sep 2026.",
    ["P0174", "IC417633DF0", "I0515A2BB4A", "P0175", "P0176"],
    "Controlled engine read walker-samuel-1944-obit (opus, controls passed) + Ancestry obit-index record 900544480 (same dates/places/names).")
src(M269, ("READ 3 Sep (controlled engine read, TWO passing votes = TIER B) &#183; MARTHA [ELLEN/printed "
     "&#8216;Allen&#8217;] WALKER HUNTER&#8217;S OBITUARY, Noblesville Ledger 19 Oct 1917, under the "
     "headline MRS. L. L. HUNTER FOUND DEAD IN BED &#183; MOTHER OF TEN CHILDREN: found dead in bed "
     "Thursday morning about 4 o&#8217;clock at her home northwest of Boxleytown, death supposed from "
     "heart trouble (dropsical condition, leakage of the heart); fifty-seven years old (exact against "
     "birth 16 Aug 1860); born JESSAMINE COUNTY, KY; FATHER WILLIAM [WALKER], MOTHER POLLY WALKER; "
     "married L. L. Hunter in 1881 in Kentucky and moved to the Boxley area about 24 years earlier "
     "[&#8776;1893]. Children&#8217;s names and the funeral paragraph were beyond the readable crop "
     "&#8212; the headline, cause, age, parentage and marriage lines are the load-bearing content."),
    "Obituary, Mrs. L. L. (Martha) Hunter, The Noblesville Ledger (Noblesville, Ind.), 19 Oct 1917, p.1; Newspapers.com image 353623701; captured (viewer zoom) and controlled-read twice, 3 Sep 2026.",
    ["I2AA7435DC2", "IC417633DF0", "I0515A2BB4A"],
    "Controlled engine read hunter-martha-1917-obit (opus, 2 passing votes, tier B) + Ancestry obit-index record 563914286 (father William Walker; children Bessie Rayle, Ada, Elsie, Inez, Eldo...).")
src(M270, ("READ 3 Sep (controlled engine read, controls passed) &#183; EVALINE LOUISE BRUNTON KNOTTS&#8217; "
     "OBITUARY, The Star Press (Muncie) 27 Feb 1989: husband HENRY J. KNOTTS (ahn 12 — the record&#8217;s "
     "man, no conflict: Cecil Duane is their SON); son Duane Knotts of Alexandria; daughter Mrs. Wayne "
     "(Maxine) Morton of New Castle; brother Perry Brunton of Bradenton FL; seven great-grandchildren; "
     "services Richman Funeral Home; burial GARDENS OF MEMORY, GASTON; died age 81."),
    "Obituary, Evalene L. Knotts, The Star Press (Muncie, Ind.), 27 Feb 1989, p.6; Newspapers.com image 253213170; captured (viewer zoom) and controlled-read, 3 Sep 2026.",
    ["I0C6E658D1A", "IEC288AE724"],
    "Controlled engine read knotts-evaline-1989-obit (controls passed) + Ancestry obit-index record 586954129 (age 81, Gaston, Muncie).")
src(M271, ("READ 3 Sep (controlled engine read, controls passed) &#183; GILBERT A. BRUNTON&#8217;S OBITUARY, "
     "The Star Press (Muncie) 14 Sep 1921: farmer, age 51[?] (certificate arithmetic says 53; index said "
     "61 — digit honestly unresolved); widow LARMA; children incl. Lulu, Evaleen, Perry, Kay; brother "
     "JAMES BRUNTON; burial Pleasant [Hill? — left margin cropped; the certificate read Jones Cemetery]. "
     "A second independent record beside the 1921 death certificate (media/262)."),
    "Obituary, Gilbert A. Brunton, The Star Press (Muncie, Ind.), 14 Sep 1921; Newspapers.com image 251534828; captured (viewer zoom) and controlled-read, 3 Sep 2026.",
    ["I37EA66D626"],
    "Controlled engine read brunton-gilbert-1921-obit (controls passed) + Ancestry obit-index record 571045780 (spouse Larma; children Lulu, Evaleen, Kay, Perry; sibling James).")
src(M272, ("READ 3 Sep (controlled engine read, controls passed) &#183; MAY PHILOMENA MEHLING&#8217;S "
     "OBITUARY, The Anderson Herald 10 Nov 1974: age 77 (arithmetically exact against 30 May 1897); died "
     "Alexandria; sons George Jr. (Anderson), Maurice and William (Alexandria — William was the "
     "certificate&#8217;s informant); daughters Patricia Hinton, Margaret Ireland (Anderson), Mary Lou "
     "[?], Charlene [?], Kathleen Quarles (Fostoria OH); BROTHERS FRANK STEPHENS (Concord, Calif.) and "
     "HARRY STEPHENS (Alexandria); services Bright Funeral Home, Rev. Edw. McClure; burial Friends "
     "Cemetery. Husband and parents lines were above the readable crop."),
    "Obituary, May P. Mehling, The Anderson Herald (Anderson, Ind.), 10 Nov 1974, p.2; Newspapers.com image (Anderson Herald); captured (viewer zoom) and controlled-read, 3 Sep 2026.",
    ["I0C6E658D1A", "P0177"],
    "Controlled engine read mehling-may-1974-obit (controls passed) + Ancestry obit-index record 2044011764.")
src(M273, ("READ 3 Sep (controlled engine read, controls passed) &#183; HARRY N. STEPHENS&#8217;S OBITUARY, "
     "The Herald-Times (Bloomington) 7 Jul 1983: wife Ivey Opal (Briggs); son Bill Stephens of Muncie; a "
     "daughter of Indianapolis; BROTHER FRANK [STEPHENS] of [C]oncord[?] Calif. (matches May&#8217;s "
     "obit — cross-corroborated); HALF-brothers Bill and Harry &#8216;Bud&#8217; Stephens, half-sisters "
     "Nettie Luckett of New Albany and [?]antine of California (the elder Harry&#8217;s second family — "
     "a new structural lead); six grandchildren; Jenkins Funeral Home. Age/birth/death place/burial were "
     "off-crop (his certificate, media/266, carries them)."),
    "Obituary, Harry N. Stephens, The Herald-Times (Bloomington, Ind.), 7 Jul 1983, p.2; Newspapers.com image (Herald-Times); captured (viewer zoom) and controlled-read, 3 Sep 2026.",
    ["P0173", "P0177"],
    "Controlled engine read stephens-harryN-1983-obit (controls passed) + Ancestry obit-index record 583321829 (b. 10 Aug 1899; Harry, Ivey Opal, Bill).")
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
byid = {e.get("event_id"): e for e in E}
# second sources onto the certificates' events
for eid, mid, note in [
    ("E0224", M268, "Obituary (media/268) independently gives 15 Aug 1944, Paint Lick road, wife Bettie Short — the certificate and the obit now stand together."),
    ("E0018", M269, "Obituary (media/269): found dead in bed Thursday morning ~4 a.m., heart trouble — see C048 for the day discrepancy."),
    ("E0122", M269, "Obituary (media/269) names BOTH parents — father William [Walker], mother Polly [Walker] — corroborating the certificate's father line."),
    ("E0093", M270, "Obituary (media/270): age 81, Muncie, burial Gardens of Memory, Gaston."),
    ("E0214", M271, "Obituary (media/271): widow Larma, children, brother James — second record beside the certificate."),
    ("E0219", M272, "Obituary (media/272): age 77 exact, Alexandria, sons incl. William (the informant) — second record beside the certificate."),
    ("E0222", M273, "Obituary (media/273): wife Ivey Opal, son Bill, brother Frank — second record beside the certificate."),
]:
    byid[eid]["source_ids"] = (byid[eid].get("source_ids") or []) + [mid]
    byid[eid]["note"] = str(byid[eid].get("note") or "") + " || 3 SEP 2026: " + note
# new events
E.append({"event_id": "E0226", "type": "burial", "person_id": "P0174", "person_name": "Samuel Walker",
 "person_ahn": None, "date": "1944-08-16", "date_precision": "day",
 "place": "Reynolds Cemetery, Pollard, Jessamine County, Kentucky", "source_ids": [M268],
 "confidence": "PROBABLE", "reading_id": "E0226-samuel-1944-obit",
 "single_source_reason": "The obituary is the only resolved source for the burial (the certificate's burial field was honestly unresolvable); Find a Grave independently places the family's burials at Pollard.",
 "basis": "His obituary: 'Funeral services will be held at the grave in the Reynolds cemetery at Pollard at 2:30 p. m. Wednesday' — the Wednesday after death 15 Aug 1944 (Tuesday) is 16 Aug.",
 "quote": "funeral ... at the grave in the Reynolds cemetery at Pollard ... Rev. W. J. Arvin, pastor of the Nicholasville Christian church",
 "note": "This also fixes the cemetery name behind the Find a Grave 'Pollard, Jessamine' burial reference for his father William W. Walker (ahn 34).",
 "read_by": "controlled engine read walker-samuel-1944-obit, controls passed, 3 Sep 2026"})
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
byid = {p.get("id"): p for p in P}
idmap = json.load(open(WS + r"\record\idmap.json", encoding="utf-8"))
p22 = idmap["by_ahn"].get("22"); p23 = idmap["by_ahn"].get("23")
P.append({"id": "P0175", "ahn": [], "name": "Josephine Waits (née Walker)", "living": False,
 "life_string": "living 1944 (Nicholasville/Kokomo, Ky.-Ind.)", "life_parsed": None,
 "father_id": "P0034", "mother_id": "P0035", "confidence": "PROBABLE", "source_ids": [M268],
 "notes": ["3 SEP 2026 — PROBABLE DAUGHTER of William W. Walker (ahn 34) x Mary 'Polly' Murphy (ahn 35): named as a surviving SISTER of Samuel Walker (P0174, whose parents are sealed by his certificate) in his obituary, Lexington Herald 16 Aug 1944. The obit names the sibling link; her own dates and married name spelling await her own records."],
 "kin_raw": None, "page": {"id": "jwaits", "t": "p", "yr": "living 1944", "src": "Samuel's obit (media/268)"}})
P.append({"id": "P0176", "ahn": [], "name": "Anna Eades (née Walker)", "living": False,
 "life_string": "living 1944 · Kokomo, Indiana", "life_parsed": None,
 "father_id": "P0034", "mother_id": "P0035", "confidence": "PROBABLE", "source_ids": [M268],
 "notes": ["3 SEP 2026 — PROBABLE DAUGHTER of William W. Walker (ahn 34) x Mary 'Polly' Murphy (ahn 35), named as Samuel Walker's surviving sister, 'of Kokomo' (media/268). THE KOKOMO LINK: Martha Ellen Walker's family (Samuel's sister, ahn 17) settled in the Kokomo/Tipton country of Indiana by the 1880s-90s; her aunt's household there is standing context for why Levi L. Hunter's family stood in that corner of Indiana."],
 "kin_raw": None, "page": {"id": "aeades", "t": "p", "yr": "living 1944", "src": "Samuel's obit (media/268)"}})
P.append({"id": "P0177", "ahn": [], "name": "Frank Stephens", "living": False,
 "life_string": "living 1974 · Concord, California", "life_parsed": None,
 "father_id": p22, "mother_id": p23, "confidence": "PROBABLE", "source_ids": [M272, M273],
 "notes": ["3 SEP 2026 — PROBABLE SON of Harry Stephens x Rebecca Birkinbine, named as brother in TWO obituaries: May Philomena's (Anderson Herald 10 Nov 1974, 'Frank Stephens of Concord CA') and Harry N.'s (Herald-Times 7 Jul 1983, 'brother Frank of [C]oncord, Calif.'). Two independent newspapers naming the same brother in the same state — recorded PROBABLE pending his own records."],
 "kin_raw": None, "page": {"id": "fstephens", "t": "p", "yr": "living 1974", "src": "May's + Harry N.'s obits (media/272, 273)"}})
# person source/notes updates
for pid, mid, note in [
    ("P0174", M268, "Obit captured: sisters Josephine Waits + Anna Eades (P0175/76) and the full child list — Walter, Louis, Morris, Alexandria; Meda Kever (Kokomo), Anna Hager, Mrs. Andrew Taylor, Mrs. Clifton House, Mrs. Carl Ward. Burial Reynolds Cemetery at Pollard (E0226)."),
    ("I2AA7435DC2", M269, "HER OBITUARY (media/269, tier B): 'Mrs. L. L. Hunter found dead in bed' — headline; MOTHER OF TEN CHILDREN (the record carries three; seven more to find); born Jessamine Co. KY, father William, mother Polly; married 1881; to the Boxley area ~1893; printed 'Martha Allen' where the chart carries Ellen (variant recorded, not resolved); death-day discrepancy on C048."),
    ("I0C6E658D1A", M270, "Her obituary (media/270): husband Henry J. Knotts, son Duane of Alexandria, daughter Maxine (Mrs. Wayne Morton), brother Perry Brunton of Bradenton FL, burial Gardens of Memory, Gaston. (Cecil Duane Knotts ahn 6 is her son — the earlier same-name worry resolved cleanly: no conflict.)"),
    ("I37EA66D626", M271, "His obituary (media/271): farmer; widow Larma; children Lulu, Evaleen, Perry, Kay; BROTHER JAMES BRUNTON (a new lead for the Brunton line above ahn 52); burial line partially cropped — certificate says Jones Cemetery (media/262)."),
    ("I9048B14860", M272, "Her obituary (media/272): age 77 exact; sons George Jr (Anderson), Maurice, William (Alexandria, the certificate informant); daughters Patricia Hinton, Margaret Ireland, Mary Lou [?], Charlene [?], Kathleen Quarles; BROTHERS Frank (Concord CA) and Harry (Alexandria) — see P0177."),
    ("P0173", M273, "His obituary (media/273): half-brothers Bill and Harry 'Bud' Stephens, half-sisters Nettie Luckett (New Albany) and [?]antine (California) — the elder Harry Stephens's SECOND family; a standing lead for the 1871-1957 New-Albany questions."),
    ("IC417633DF0", M268, "Samuel's obit names two more daughters (Josephine Waits, Anna Eades) beside Martha Ellen and Samuel — four children of the union now on record, two sealed by certificates."),
]:
    if pid in byid:
        byid[pid]["source_ids"] = (byid[pid].get("source_ids") or []) + [mid]
        byid[pid]["notes"] = (byid[pid].get("notes") or []) + ["3 SEP 2026 — " + note]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
for rid, mid, shaid, text, note in [
    ("E0226-samuel-1944-obit", M268, SHA[MEDIA[0][0]],
     "NICHOLASVILLE, Ky., Aug. 15 (Special)—Samuel Walker, 76, died at his home on the Paint Lick road at 2:30 p.m. today after a long illness. Survived by wife Mrs. Bettie Short Walker; daughters Mrs. Meda Kever (Kokomo Ind.), Mrs. Anna Hager (Fayette county), Mrs. Andrew Taylor, Mrs. Clifton House, Mrs. Carl Ward (Jessamine county); sons Walter, Louis, Morris, Alexandria Walker; two sisters Mrs. Josephine Waits and Mrs. Anna Eades (Kokomo). Funeral at the grave in the Reynolds cemetery at Pollard 2:30 p.m. Wednesday, Rev. W. J. Arvin, Nicholasville Christian church.",
     "Controlled read (opus, controls passed, tier SINGLE; a first sonnet run VOID on controls gave a concordant text). Right column edge clipped in the viewer capture; the clipped letters were resolved against the index row."),
    ("E0227-martha-1917-obit", M269, SHA[MEDIA[1][0]],
     "MRS. L. L. HUNTER FOUND DEAD IN BED — Death Result of Heart Trouble — Mother of Ten Children. Thursday morning about 4 o'clock Mrs. Martha [Allen/Ellen] Hunter, wife of L. L. Hunter, was found dead in bed at her home northwest of Boxleytown ... fifty-seven years ... born Jessamine county, Ky.; father William [Walker], mother Polly [Walker]; married L. L. Hunter 1881 in Kentucky; to this community about 24 years [≈1893].",
     "TWO passing votes (tier B): first at article zoom, second at 3x zoom. Children list and funeral paragraph beyond crop. Death-day discrepancy with the certificate on C048; middle name printed Allen vs chart Ellen."),
    ("E0228-evaline-1989-obit", M270, SHA[MEDIA[2][0]],
     "Evalene L. Knotts ... wife of Henry J. Knotts; died [Feb] 1989 Muncie, age 81; son Duane Knotts of Alexandria; daughter Mrs. Wayne Morton (New Castle); brother Perry Brunton (Bradenton FL); seven great-grandchildren; services Richman Funeral Home; burial Gardens of Memory, Gaston.",
     "Controlled read (opus, controls passed, tier SINGLE)."),
    ("E0229-gilbert-1921-obit", M271, SHA[MEDIA[3][0]],
     "Gilbert A. Brunton, farmer, age 51[?] ... widow Larma ... children Lulu, Evaleen, Perry [and Kay per index] ... brother James Brun[ton] ... funeral [church unresolved] ... burial Pleasant [Hill?] (left margin cropped).",
     "Controlled read (opus, controls passed, tier SINGLE). Age digit: obit read 51[?], certificate arithmetic 53, index AI 61 — honestly unresolved; certificate stands."),
    ("E0230-may-1974-obit", M272, SHA[MEDIA[4][0]],
     "May P. Mehling, 77, died Alexandria; sons George Jr. (Anderson), Maurice and William (Alexandria); daughters Patricia Hinton, Margaret Ireland (Anderson), Mary Lou [?], Charlene [?], Kathleen Quarles (Fostoria OH); brothers Frank Stephens (Concord CA) and Harry Stephens (Alexandria); services Bright Funeral Home, Rev. Edw. McClure; burial Friends Cemetery.",
     "Controlled read (opus, controls passed, tier SINGLE). Age 77 exact against 30 May 1897. Top of column (husband/parents) beyond crop."),
    ("E0231-harryN-1983-obit", M273, SHA[MEDIA[5][0]],
     "Harry N. Stephens ... wife Ivey Opal (Briggs); son Bill Stephens (Muncie); daughter [?] (Indianapolis); brother Frank ([C]oncord, Calif.); half-brothers Bill and Harry 'Bud' Stephens; half-sisters Nettie Luckett (New Albany), [?]antine (California); six grandchildren; Jenkins Funeral Home (Bloomington).",
     "Controlled read (opus, controls passed, tier SINGLE). Age/birth/parents/burial off-crop — carried by his certificate (media/266)."),
]:
    R.append({"reading_id": rid, "image": mid, "image_sha256": shaid,
              "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1,
              "text_read": text, "note": note})
json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
C.append({"conflict_id": "C048", "status": "OPEN", "severity": "low",
 "subject_name": "Martha Ellen Walker Hunter (ahn 17) — day of death",
 "question": "Did she die on Tuesday 16 Oct 1917 (the certificate) or Thursday 18 Oct 1917 (the obituary's 'Thursday morning')?",
 "observation": "Her Indiana death certificate (Registered No. 81) carries October 16 (E0018). Her obituary, published Friday 19 Oct 1917, says she was found dead 'Thursday morning about 4 o'clock' — Thursday was 18 Oct. Both dates are in the same week; the certificate is the registrar's record, the obit the family's.",
 "evidence": ["media/157_1917_Martha_E_Hunter_death_certificate.jpg", M269],
 "positions": [
   {"claim": "16 Oct 1917 (Tuesday)", "support": "Indiana death certificate Registered No. 81 (media/157)", "type": "record"},
   {"claim": "18 Oct 1917 (Thursday)", "support": "obituary 'found dead in bed Thursday morning about 4 o'clock', Noblesville Ledger 19 Oct 1917 (media/269)", "type": "record"}],
 "note": "Not resolved — both dates stand. The chart publishes the certificate date (registrar's record); the obit's Thursday may reflect when she was FOUND rather than the registered date of death."})
json.dump(C, io.open(WS + r"\record\conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("C048 opened")

N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
items = N if isinstance(N, list) else N
items.append({"negative_id": "N024", "date": "2026-09-03",
 "searched_for": "An obituary for William W. Walker (ahn 34, d. 23 Nov 1908, Jessamine Co. Ky.) in the Newspapers.com obituary index",
 "where": "Ancestry collection 61843 (U.S., Newspapers.com Obituary Index), search william+walker+death 1908; top rows all read (Martinsburg WV; Lansdale PA — b.~1832 d. 26 Nov 1908 but published Lansdale Pa. and middle initial L; Birmingham AL; others non-KY)",
 "result": "NOT FOUND in the index. Caveat stated plainly: the index covers the papers it covers — the Jessamine Journal (Nicholasville weekly) and Lexington Herald coverage of a farmer's death in 1908 is not guaranteed. The register-film route for his own death record remains open (see ahn 34 notes)."})
items.append({"negative_id": "N025", "date": "2026-09-03",
 "searched_for": "An obituary for Mary 'Polly' (Murphy) Walker (ahn 35, d. Dec 1928/1929, Jessamine Co. Ky.) in the Newspapers.com obituary index",
 "where": "Ancestry collection 61843, searches mary+walker+1928 and mary+walker+1929; top rows read (Covington Ky. 'Melisea'; Bismarck N.D.; Mary C. abt 1884; none Jessamine)",
 "result": "NOT FOUND in the index. Same caveat as N024 — absence from the index is not absence from the newspapers."})
if isinstance(N, dict):
    N["negatives"] = items
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("N024/N025 logged")
print("DONE batch 8")
