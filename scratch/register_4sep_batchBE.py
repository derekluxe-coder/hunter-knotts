# -*- coding: utf-8 -*-
"""4 Sep PM registration, batch B (Walker register negative) + batch E (land grants negative)."""
import hashlib
import io
import json
import os

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)


def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(src).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]


M308 = "media/308_Jessamine_death_register_1908-10_sheet_994042-0598.jpg"
M309 = "media/309_Jessamine_death_register_1907_994042-0594.jpg"
M310 = "media/310_KY_LandOffice_CCO_Hunter_grants_32_results_none_Jessamine.jpg"

for name, src in ((M308, "scratch/ky994042_0598_full.jpg"),
                  (M309, "scratch/ky994042_0594_full.jpg"),
                  (M310, "scratch/browser_shots/kyland_cco_hunter_results.png")):
    if not os.path.exists(os.path.join(WS, "snap", "main", "media", os.path.basename(name))):
        print("media:", os.path.basename(name), add_media(src, os.path.basename(name)))

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
if not any(s["id"] == M308 for s in S):
    S.append({"id": M308, "image": M308, "thumb": "mediacat/308_t.jpg", "on_server": True,
     "caption": ("Jessamine County, Ky. death register sheet (Ancestry 1222 film 994042 image 598) — one of the "
       "four sheets the archivist's note covers ('1909-1910 ... year unidentifiable; some may be 1908'). Read in "
       "four quadrant crops, controls passed: no WALKER entry. Evidence document for N037."),
     "repository": "KY Dept. of Libraries and Archives via Ancestry 1222 (tile capture 4 Sep 2026, native resolution)",
     "citation": "Kentucky Death Records 1852-1910, film 994042 (Jefferson, Jessamine), image 598; captured 4 Sep 2026.",
     "transcription": None, "attached_to": [], "verified_against_image": "Engine reads wk-0598-LT/RT/LB/RB (controls passed each)."})
if not any(s["id"] == M309 for s in S):
    S.append({"id": M309, "image": M309, "thumb": "mediacat/309_t.jpg", "on_server": True,
     "caption": ("Jessamine County, Ky. death register 1907 page (film 994042 image 594, Jan-Jul 1907, 16 entries) "
       "— read in half-page crops, no WALKER. Evidence document for N037 (the 1907 baseline beside the mixed "
       "1908-10 sheets)."),
     "repository": "KY Dept. of Libraries and Archives via Ancestry 1222 (tile capture 4 Sep 2026, native resolution)",
     "citation": "Kentucky Death Records 1852-1910, film 994042, image 594 (1907); captured 4 Sep 2026.",
     "transcription": None, "attached_to": [], "verified_against_image": "Engine read wk-0594-LT (controls passed)."})
if not any(s["id"] == M310 for s in S):
    S.append({"id": M310, "image": M310, "thumb": "mediacat/310_t.jpg", "on_server": True,
     "caption": ("Kentucky Land Office, County Court Orders patent series, grantee search 'Hunter' — all 32 "
       "results shown: NONE in Jessamine or Madison County, NO Thomas Hunter. The series covers patents from "
       "1835. Evidence for N038."),
     "repository": "Kentucky Secretary of State, Land Office (web.sos.ky.gov/land/ccorders.aspx), read 4 Sep 2026",
     "citation": "KY Land Office CCO series, grantee contains 'Hunter', 32 results, read in full 4 Sep 2026.",
     "transcription": None, "attached_to": [], "verified_against_image": "Screenshot of the full results page read in-session."})
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
have = {n.get("negative_id") for n in N}

if "N037" not in have:
    N.append({"negative_id": "N037", "date": "2026-09-04",
     "searched_for": ("A William W. Walker death entry (d. 23 Nov 1908) in the Jessamine County death register "
       "on Ancestry film 994042 (Kentucky Death Records 1852-1910, Jefferson/Jessamine)"),
     "where": ("The film's Jessamine register pages covering 1904-1910, located by bisect: 1876 at image 580; "
       "1904 at 591-592; 1907 at 594-595; cover cards 593/596 ('DEATH CO. JESSAMINE ... 1909-1910'); archivist's "
       "typewritten note at 597 ('four following sheets cover deaths where year is unidentifiable; some may be "
       "1908'); the four mixed sheets 598-601; blanks/control-sheets 602-603."),
     "result": ("NOT FOUND. Every page in the 1904-1910 window was read (engine reads, controls passed on every "
       "run; the single 0591 VOID was re-run with a fresh crop and passed). NO WALKER entry on any sheet. "
       "Decisive re-read of the one W-surname candidate on 598 (row ~5) resolved it to Ida UNDERWOOD. The "
       "county register route for E0121's second source is CLOSED: the death most likely went unrecorded "
       "(Kentucky's pre-1911 county registration was optional and the archivist's own note shows the 1908-10 "
       "recording was already year-confused)."),
     "next": ("The Jessamine Journal 11 Dec 1908 issue (N032's open route) and other Jessamine papers remain; "
       "the gravestone (E0121's current source) plus the FG/FS index corroboration stand."),
     "source_ids": [M308, M309],
     "coverage": {
       "0550": {"status": "read", "note": "Jefferson forms era", "evidence_file": "scratch/ky994042_0550_full.jpg"},
       "0560": {"status": "read", "note": "Jefferson forms era", "evidence_file": "scratch/ky994042_0560_full.jpg"},
       "0570": {"status": "read", "note": "overnight session: DEATHS form, no county/year line", "evidence_file": "scratch/ky994042_0570.jpg"},
       "0580": {"status": "read", "note": "Jessamine 1876 (Tabitha Carter Jan 1876)", "evidence_file": "scratch/ky994042_0580_full.jpg"},
       "0590": {"status": "read", "note": "overnight: top dark", "evidence_file": "scratch/ky994042_0590.jpg"},
       "0591": {"status": "read", "note": "1904 Jan-Nov, 17 entries, no Walker (first read VOID, re-read passed)", "evidence_file": "scratch/ky994042_0591_full.jpg"},
       "0592": {"status": "read", "note": "1904 both halves, no Walker", "evidence_file": "scratch/ky994042_0592_full.jpg"},
       "0593": {"status": "read", "note": "section cover card", "evidence_file": "scratch/ky994042_0593_full.jpg"},
       "0594": {"status": "read", "note": "1907 Jan-Jul, no Walker", "evidence_file": "scratch/ky994042_0594_full.jpg"},
       "0595": {"status": "read", "note": "1907 Apr-Oct, no Walker", "evidence_file": "scratch/ky994042_0595_full.jpg"},
       "0596": {"status": "read", "note": "cover label DEATH CO. JESSAMINE 1909-1910", "evidence_file": "scratch/ky994042_0596_full.jpg"},
       "0597": {"status": "read", "note": "archivist note 1909-1910/year-unidentifiable", "evidence_file": "scratch/ky994042_0597_full.jpg"},
       "0598": {"status": "read", "note": "mixed-year sheet, 4 quadrants, no Walker; W-row = Ida Underwood", "evidence_file": "scratch/ky994042_0598_full.jpg"},
       "0599": {"status": "read", "note": "mixed-year sheet, quadrants, no Walker", "evidence_file": "scratch/ky994042_0599_full.jpg"},
       "0600": {"status": "read", "note": "mixed-year sheet, quadrants, no Walker", "evidence_file": "scratch/ky994042_0600_full.jpg"},
       "0601": {"status": "read", "note": "mixed-year sheet, quadrants, no Walker", "evidence_file": "scratch/ky994042_0601_full.jpg"},
       "0602": {"status": "read", "note": "blank", "evidence_file": "scratch/ky994042_0602_full.jpg"},
       "0603": {"status": "read", "note": "micrographics control sheet (film end)", "evidence_file": "scratch/ky994042_0603_full.jpg"},
       "0581-0589": {"status": "not_applicable", "note": "1876-1903 by year progression; a 1908 death cannot sit there"}},
     "note": "Engine target ids for every unit: wk-head-*, wk-059*, wk-060* in scratch/vision_test/engine/runs.json."})
    print("negative: N037")

if "N038" not in have:
    N.append({"negative_id": "N038", "date": "2026-09-04",
     "searched_for": ("Thomas Hunter (ahn 64, b. ~1800, Jessamine Co. farmer by 1840/1850) or any Hunter kin as a "
       "land patent grantee in Jessamine or Madison County"),
     "where": "Kentucky Land Office, County Court Orders patent series (web.sos.ky.gov/land/ccorders.aspx), grantee contains 'Hunter' — all 32 results read",
     "result": ("NOT FOUND as relevant: all 32 Hunter grants in the CCO series (from 1835) are in OTHER counties "
       "(Cumberland, Clinton, Adair, Todd, Floyd, Caldwell, Breathitt, Morgan, Clay, Livingston, Perry, Elliott, "
       "Russell); NONE in Jessamine or Madison; NO Thomas Hunter at all. Thomas's $1500 farm (1850 census) was "
       "private-market land, not a state patent."),
     "next": ("Jessamine deeds (grantee/grantor indexes via FS catalog or the county) remain the land route for "
       "Thomas's acquisition chain; the Madison-Co. Hunter wills (John/Harmon) remain the kinship route."),
     "source_ids": [M310],
     "note": "The 32-result page screenshotted in full (media/310)."})
    print("negative: N038")
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))

# E0121 + Thomas Hunter notes
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
for e in E:
    if e["event_id"] == "E0121":
        e["note"] = (e.get("note") or "") + (" | 4 SEP 2026: the county-register second-source route is CLOSED "
            "(N037) — the Jessamine death register's 1904-1910 pages on film 994042 were read exhaustively, no "
            "Walker entry; pre-1911 registration was optional and this death most likely went unrecorded. The "
            "stone stands as the primary; JJ 11 Dec 1908 + other papers remain the open corroboration route.")
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [64]:
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — KY LAND OFFICE CCO SERIES NEGATIVE (N038): no Hunter took a county-court land patent in "
         "Jessamine or Madison County (all 32 Hunter CCO grants are in other counties; no Thomas at all). His "
         "land was private-market — the Jessamine deed indexes are the next land route."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events/persons notes updated")
